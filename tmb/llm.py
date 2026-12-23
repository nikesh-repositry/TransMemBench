"""One interface for every model: local SLMs (Ollama), free APIs (Groq/Gemini/OpenRouter), mock.
Spec strings:  ollama:qwen2.5:1.5b | groq:llama-3.1-8b-instant | gemini:<model> | openrouter:<model> | mock
All answers are cached on disk (results/llm_cache.sqlite) so a crash or re-run never repeats a call.
"""
import hashlib
import json
import os
import sqlite3
import time

import requests
from dotenv import load_dotenv

load_dotenv()

PROVIDERS = {  # base_url, env var for key, safe requests-per-minute for free tier
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY", 25),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY", 10),
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY", 15),
}
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
CACHE_PATH = os.path.join("results", "llm_cache.sqlite")


class LLM:
    def __init__(self, spec):
        self.spec = spec
        self.provider, _, self.model = spec.partition(":")
        self.calls = self.cache_hits = 0
        self._last = 0.0
        os.makedirs("results", exist_ok=True)
        self.db = sqlite3.connect(CACHE_PATH)
        self.db.execute("CREATE TABLE IF NOT EXISTS c (k TEXT PRIMARY KEY, v TEXT)")
        if self.provider in PROVIDERS:
            self.base, env, self.rpm = PROVIDERS[self.provider]
            self.key = os.environ.get(env, "")
            if not self.key:
                raise RuntimeError(f"Missing {env}. Put it in the .env file.")
        elif self.provider not in ("ollama", "mock"):
            raise ValueError(f"Unknown provider in '{spec}'")

    def chat(self, messages, max_tokens=160):
        if self.provider == "mock":
            return self._mock(messages)
        k = hashlib.sha256(json.dumps([self.spec, messages, max_tokens], ensure_ascii=False).encode()).hexdigest()
        row = self.db.execute("SELECT v FROM c WHERE k=?", (k,)).fetchone()
        if row:
            self.cache_hits += 1
            return row[0]
        out = self._ollama(messages, max_tokens) if self.provider == "ollama" else self._openai(messages, max_tokens)
        self.calls += 1
        self.db.execute("INSERT OR REPLACE INTO c VALUES (?,?)", (k, out))
        self.db.commit()
        return out

    def _ollama(self, messages, max_tokens):
        r = requests.post(f"{OLLAMA_URL}/api/chat", timeout=900, json={
            "model": self.model, "messages": messages, "stream": False, "keep_alive": "30m",
            "options": {"temperature": 0, "num_ctx": 4096, "num_predict": max_tokens}})
        r.raise_for_status()
        return r.json()["message"]["content"].strip()

    def _openai(self, messages, max_tokens):
        gap = 60.0 / self.rpm - (time.time() - self._last)
        if gap > 0:
            time.sleep(gap)
        for attempt in range(7):
            self._last = time.time()
            r = requests.post(f"{self.base}/chat/completions", timeout=120,
                              headers={"Authorization": f"Bearer {self.key}"},
                              json={"model": self.model, "messages": messages, "temperature": 0, "max_tokens": max_tokens})
            if r.status_code == 200:
                return (r.json()["choices"][0]["message"].get("content") or "").strip()
            if r.status_code in (429, 500, 502, 503, 504):
                wait = float(r.headers.get("retry-after", 0) or 0) or min(120, 5 * 2 ** attempt)
                print(f"  [{self.provider}] HTTP {r.status_code}, waiting {wait:.0f}s ...")
                time.sleep(wait)
                continue
            raise RuntimeError(f"{self.provider} error {r.status_code}: {r.text[:300]}")
        raise RuntimeError("too many retries")

    @staticmethod
    def _mock(messages):  # offline fake model, only for testing the pipeline
        sys_, last = messages[0]["content"], messages[-1]["content"]
        if "JSON" in sys_:
            msg = last.split("User message:")[-1].split("JSON:")[0].strip()
            return json.dumps([{"op": "ADD", "text": msg}]) if "?" not in msg else "[]"
        mems = [l[2:] for l in last.split("QUESTION:")[0].splitlines() if l.startswith("- ")]
        return mems[0] if mems else "I don't know."
