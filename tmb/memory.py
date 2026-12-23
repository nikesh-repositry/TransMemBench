"""Agent configurations under test.
STAGE 'before' (no memory library):
  no_memory    : the agent sees only the current question
  full_context : the agent is given the user's whole chat history (the usual no-memory-layer approach)
STAGE 'after' (real memory libraries integrated, see real_systems.py):
  mem0_raw : Mem0 (mem0ai) in raw mode  - stores messages as they are
  mem0     : Mem0 with its normal LLM memory extraction
  langmem  : LangMem (by LangChain) memory-store manager
"""
SYSTEMS = ["no_memory", "full_context", "mem0_raw", "mem0", "langmem"]
STAGE = {"no_memory": "before", "full_context": "before", "mem0_raw": "after", "mem0": "after", "langmem": "after"}


class Control:
    def __init__(self, name):
        self.name, self.history, self.stats = name, {}, {"errors": 0}

    def reset(self):
        self.history, self.stats = {}, {"errors": 0}

    def add_assistant(self, user, text):
        if self.name == "full_context":
            self.history.setdefault(user, []).append("Assistant: " + text)

    def add_turn(self, user, text, date=""):
        if self.name == "full_context":
            self.history.setdefault(user, []).append("User: " + text)

    def retrieve(self, user, query, k):
        if self.name == "no_memory":
            return []
        lines, total = [], 0
        for l in reversed(self.history.get(user, [])):
            total += len(l)
            if total > 3500:
                break
            lines.append(l)
        return lines[::-1]

    def dump(self):
        if self.name == "no_memory":
            return {}
        return {u: [l[6:] for l in ls if l.startswith("User: ")] for u, ls in self.history.items()}


def make_system(name, retriever, llm_spec, run_dir):
    if name in ("no_memory", "full_context"):
        return Control(name)
    if llm_spec in (None, "", "none"):
        raise SystemExit(f"{name} needs a model: add --llm groq:... or gemini:... or ollama:...")
    from .real_systems import LangMemSystem, Mem0System
    return LangMemSystem(name, retriever, llm_spec, run_dir) if name == "langmem" else Mem0System(name, retriever, llm_spec, run_dir)
