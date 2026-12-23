"""REAL, community memory libraries wrapped so the benchmark can drive them.
  mem0_raw : Mem0 (pip package 'mem0ai') in its raw mode  -> infer=False, stores messages as they are
  mem0     : Mem0 with its normal LLM memory extraction    -> infer=True (the default Mem0 behaviour)
  langmem  : LangMem (pip package 'langmem', by LangChain) memory-store manager
We only add the glue (feed turns, search, list). All memory logic is the libraries' own.
Only the user's messages are fed in (assistant replies in the dataset are generic acknowledgements)."""
import os

os.environ.setdefault("MEM0_TELEMETRY", "False")  # privacy: Mem0 sends usage data unless this is set BEFORE import

import time

from .embedding import EMBED_MODELS, embed_dim, require_prefix_free
from .llm import OLLAMA_URL

RPM = {"groq": 25, "gemini": 10, "ollama": 0, "mock": 0}   # safe free-tier calls/minute (0 = no limit)
BIG_K = 20  # the runner asks for k>=20 on "tell me everything" questions -> we LIST all memories instead of searching


def _provider(spec):
    p, _, m = spec.partition(":")
    return p, m


class _Base:
    llm_calls_per_add = 1

    def __init__(self, spec):
        self.provider, self.model = _provider(spec)
        self.users, self.ns, self.last = {}, 0, 0.0
        self.tok = format(int(time.time()) % 10 ** 8, "x")  # unique per process, so a resumed run never meets old leftovers
        self.stats = {"errors": 0, "adds": 0, "empty_adds": 0}

    def _pace(self):
        rpm = RPM.get(self.provider, 0)
        if rpm:
            gap = self.llm_calls_per_add * 60.0 / rpm - (time.time() - self.last)
            if gap > 0:
                time.sleep(gap)
        self.last = time.time()

    def _retry(self, fn):
        for i in range(4):
            try:
                return fn()
            except Exception as e:  # rate limits / timeouts are retried, real failures are counted
                msg = str(e).lower()
                if i < 3 and any(x in msg for x in ("429", "rate limit", "rate_limit", "too many requests", "quota", "timeout", "timed out", "503", "overloaded", "resource_exhausted")):
                    time.sleep(20 * 2 ** i)
                    continue
                raise

    def _uid(self, user):
        self.users[user] = f"{self.tok}i{self.ns}_{user}"
        return self.users[user]

    def add_assistant(self, user, text):
        pass

    def _record_error(self, e):
        self.stats["errors"] += 1
        self.stats["last_error"] = (type(e).__name__ + ": " + str(e))[:160]


class Mem0System(_Base):
    def __init__(self, name, retriever, spec, run_dir):
        super().__init__(spec)
        from mem0 import Memory
        self.name, self.infer = name, name == "mem0"
        work = os.path.abspath(os.path.join(run_dir, "mem0_store"))
        os.makedirs(work, exist_ok=True)
        dims = 384
        if self.provider == "mock":
            from .fakes import register_mem0_fakes
            register_mem0_fakes()
            llm_cfg, emb_cfg = {"provider": "openai", "config": {"model": "fake"}}, {"provider": "openai", "config": {"model": "fake"}}
        else:
            base = {"model": self.model, "temperature": 0, "max_tokens": 2000}  # large cap: "thinking" models spend tokens before answering
            if self.provider == "ollama":
                llm_cfg = {"provider": "ollama", "config": dict(base, ollama_base_url=OLLAMA_URL)}
            elif self.provider == "groq":
                llm_cfg = {"provider": "groq", "config": dict(base, api_key=os.environ.get("GROQ_API_KEY"))}
            elif self.provider == "gemini":
                llm_cfg = {"provider": "gemini", "config": dict(base, api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))}
            else:
                raise SystemExit(f"Mem0 adapter supports ollama:, groq:, gemini: (got '{spec}')")
            emb = require_prefix_free(retriever)
            emb_cfg = {"provider": "huggingface", "config": {"model": emb["name"]}}
            dims = embed_dim(retriever)
        self.m = Memory.from_config({
            "llm": llm_cfg, "embedder": emb_cfg,
            "vector_store": {"provider": "qdrant", "config": {"collection_name": "tmb", "path": os.path.join(work, "qdrant"),
                                                              "embedding_model_dims": dims, "on_disk": True}},
            "history_db_path": os.path.join(work, "history.db")})

    def reset(self):
        for uid in self.users.values():
            try:
                self.m.delete_all(user_id=uid)
            except Exception:
                pass
        self.users, self.ns = {}, self.ns + 1
        self.stats = {"errors": 0, "adds": 0, "empty_adds": 0}

    def add_turn(self, user, text, date=""):
        uid = self._uid(user)
        self._pace()
        try:
            r = self._retry(lambda: self.m.add([{"role": "user", "content": text}], user_id=uid, infer=self.infer))
            self.stats["adds"] += 1
            if not (r or {}).get("results"):
                self.stats["empty_adds"] += 1
        except Exception as e:
            self._record_error(e)

    def retrieve(self, user, query, k):
        uid = self.users.get(user)
        if uid is None:
            return []
        try:
            if k >= BIG_K:
                res = self.m.get_all(filters={"user_id": uid}, top_k=200)
            else:
                res = self.m.search(query, top_k=k, filters={"user_id": uid})
            return [r["memory"] for r in res.get("results", [])]
        except Exception as e:
            self._record_error(e)
            return []

    def dump(self):
        out = {}
        for user, uid in self.users.items():
            try:
                out[user] = [r["memory"] for r in self.m.get_all(filters={"user_id": uid}, top_k=200).get("results", [])]
            except Exception as e:
                self._record_error(e)
        return out


class LangMemSystem(_Base):
    llm_calls_per_add = 2

    def __init__(self, name, retriever, spec, run_dir):
        super().__init__(spec)
        from langgraph.store.memory import InMemoryStore
        from langmem import create_memory_store_manager
        self.name = name
        dims = 384
        if self.provider == "mock":
            from .fakes import fake_embed, make_fake_chat
            model, embed = make_fake_chat(), fake_embed
        else:
            from langchain.chat_models import init_chat_model
            from .embedding import Embedder
            e = Embedder(retriever)
            embed = lambda texts: e.encode(list(texts)).tolist()  # noqa: E731
            if self.provider == "ollama":
                model = init_chat_model(f"ollama:{self.model}", temperature=0, num_ctx=8192, base_url=OLLAMA_URL)
            elif self.provider == "groq":
                model = init_chat_model(f"groq:{self.model}", temperature=0)
            elif self.provider == "gemini":
                if not os.environ.get("GOOGLE_API_KEY") and os.environ.get("GEMINI_API_KEY"):
                    os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]
                model = init_chat_model(f"google_genai:{self.model}", temperature=0)
            else:
                raise SystemExit(f"LangMem adapter supports ollama:, groq:, gemini: (got '{spec}')")
        self.store = InMemoryStore(index={"dims": dims, "embed": embed})
        self.manager = create_memory_store_manager(model, namespace=("memories", "{tmb_user}"), store=self.store)

    def reset(self):
        self.users, self.ns = {}, self.ns + 1
        self.stats = {"errors": 0, "adds": 0, "empty_adds": 0}

    @staticmethod
    def _text(item):
        c = item.value.get("content", item.value)
        return str(c.get("content", c)) if isinstance(c, dict) else str(c)

    def add_turn(self, user, text, date=""):
        uid = self._uid(user)
        self._pace()
        try:
            r = self._retry(lambda: self.manager.invoke({"messages": [{"role": "user", "content": text}]},
                                                        config={"configurable": {"tmb_user": uid}}))
            self.stats["adds"] += 1
            if not r:
                self.stats["empty_adds"] += 1
        except Exception as e:
            self._record_error(e)

    def retrieve(self, user, query, k):
        uid = self.users.get(user)
        if uid is None:
            return []
        try:
            items = self.store.search(("memories", uid), limit=200) if k >= BIG_K else \
                self.store.search(("memories", uid), query=query, limit=k)
            return [self._text(i) for i in items]
        except Exception as e:
            self._record_error(e)
            return []

    def dump(self):
        return {u: [self._text(i) for i in self.store.search(("memories", uid), limit=200)] for u, uid in self.users.items()}
