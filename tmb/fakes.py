"""TEST DOUBLES - used ONLY by check_setup.py to prove the wiring works offline (no model, no internet).
They are never used for any result in your thesis."""
import hashlib
import json
import re

import numpy as np

DIMS = 384


def bow_vec(text, dims=DIMS):
    """Tiny bag-of-words hashing embedding (shared words -> similar vectors)."""
    v = np.zeros(dims)
    for w in re.findall(r"[\w\u0900-\u097F]+", text.lower()):
        v[int(hashlib.md5(w.encode()).hexdigest()[:8], 16) % dims] += 1.0
    n = np.linalg.norm(v)
    return (v / n if n else v).tolist()


# ---------- Mem0 doubles (they take over the provider slot named "openai" for this process only) ----------
def register_mem0_fakes():
    from mem0.configs.llms.base import BaseLlmConfig
    from mem0.utils.factory import EmbedderFactory, LlmFactory
    LlmFactory.provider_to_class["openai"] = ("tmb.fakes.FakeMem0LLM", BaseLlmConfig)
    EmbedderFactory.provider_to_class["openai"] = "tmb.fakes.FakeMem0Embedder"


try:
    from mem0.embeddings.base import EmbeddingBase
    from mem0.llms.base import LLMBase

    class FakeMem0LLM(LLMBase):
        def generate_response(self, messages, response_format=None, tools=None, tool_choice="auto", **kw):
            prompt = messages[-1]["content"]
            m = re.search(r"## New Messages\n(.*?)\n\s*\n## Observation", prompt, re.S)
            text = ""
            if m and m.group(1).strip():
                text = m.group(1).strip().splitlines()[-1]
                text = text[len("user:"):].strip() if text.lower().startswith("user:") else text
            return json.dumps({"memory": [{"text": text}] if text and "?" not in text else []})

    class FakeMem0Embedder(EmbeddingBase):
        def embed(self, text, memory_action=None):
            return bow_vec(text)
except ImportError:  # mem0 not installed
    pass


# ---------- LangMem doubles ----------
def fake_embed(texts):
    return [bow_vec(t) for t in texts]


def make_fake_chat():
    from langchain_core.language_models.chat_models import BaseChatModel
    from langchain_core.messages import AIMessage
    from langchain_core.outputs import ChatGeneration, ChatResult

    class FakeToolChat(BaseChatModel):
        @property
        def _llm_type(self):
            return "tmb-fake"

        def bind_tools(self, tools, **kw):
            return self

        def _generate(self, messages, stop=None, run_manager=None, **kw):
            humans = [m for m in messages if getattr(m, "type", "") == "human"]
            raw = str(humans[-1].content) if humans else ""
            found = re.findall(r"Human Message =+\n\n(.*?)\n</session", raw, re.S)
            text = (found[-1] if found else "").strip()[:300]
            calls = [] if (not text or "?" in text) else [
                {"name": "Memory", "args": {"content": text}, "id": "call_" + hashlib.md5(text.encode()).hexdigest()[:8]}]
            return ChatResult(generations=[ChatGeneration(message=AIMessage(content="", tool_calls=calls))])

    return FakeToolChat()
