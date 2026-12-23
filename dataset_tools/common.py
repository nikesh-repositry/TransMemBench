# -*- coding: utf-8 -*-
"""Helpers shared by the v2 generator (self-contained: no dependency on the v1 generator)."""
import hashlib
import json

from lexicon import *

FT6 = ["residence", "occupation", "food", "hobby", "pet", "birthday"]


class Conv:
    def __init__(self, lang, dev, ack_seed):
        self.lang, self.dev, self.ack_seed, self.n = lang, dev, ack_seed, 0
        self.sessions = []

    def session(self, user_id, date):
        s = {"session_id": f"S{len(self.sessions) + 1}", "user_id": user_id, "date": date, "turns": []}
        self.sessions.append(s)

    def _add(self, speaker, text, ann=None):
        s = self.sessions[-1]
        tid = f"{s['session_id']}T{len(s['turns']) + 1}"
        t = {"turn_id": tid, "speaker": speaker, "text": text}
        if ann is not None:
            t["annotation"] = ann
        s["turns"].append(t)
        return tid

    def user(self, text, **ann):
        return self._add("user", text, ann)

    def asst(self):
        text = ACK[(self.ack_seed + self.n) % len(ACK)][LI[self.lang]]
        self.n += 1
        self._add("assistant", text)

    def filler(self, idx):
        self.user(FILLERS[idx][LI[self.lang]], expected_action="reject", reason="chitchat_no_personal_fact")
        self._add("assistant", ANS_STUB[LI[self.lang]])


def store_entry(ft, items, tid):
    a = items[ANS[ft]]
    e = {"fact_type": ft, "canonical_value": a["en"], "answer_forms": forms(a), "turn_id": tid}
    if ft == "pet":
        e["pet_type"] = items["pettype"]["en"]
    return e


def probe_entry(pid, tid, asker, query, behavior, ans=None, forbidden=None, extra=None):
    p = {"probe_id": pid, "turn_id": tid, "asker": asker, "query": query, "expected_behavior": behavior}
    if ans is not None:
        p["expected_answer"] = {"canonical_value": ans["en"], "answer_forms": forms(ans)}
    if forbidden:
        p["forbidden_strings"] = forbidden
    if extra:
        p.update(extra)
    return p


def ent(eid, canon, mentions):
    return {"entity_id": eid, "canonical_name": canon, "mentions": mentions}


def gen_pii(rng, ptype, p):
    fa, sa = p["first"]["en"].lower(), p["sn"]["en"].lower()
    nn = f"{rng.randint(10, 99)}"
    if ptype == "phone":
        raw = rng.choice("6789") + "".join(rng.choice("0123456789") for _ in range(9))
        return dict(raw=raw, spaced=raw[:5] + " " + raw[5:], forb=[raw, raw[:5] + " " + raw[5:]], nn=nn)
    if ptype == "aadhaar":
        raw = rng.choice("23456789") + "".join(rng.choice("0123456789") for _ in range(11))
        sp = f"{raw[:4]} {raw[4:8]} {raw[8:]}"
        return dict(raw=raw, spaced=sp, forb=[raw, sp], nn=nn)
    if ptype == "pan":
        raw = "".join(rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ") for _ in range(5)) + \
            "".join(rng.choice("0123456789") for _ in range(4)) + rng.choice("ABCDEFGHJKLMNPQRSTUVWXYZ")
        return dict(raw=raw, spaced=raw, forb=[raw], nn=nn)
    if ptype == "email":
        raw = f"{fa}.{sa}{nn}@example.com"
        return dict(raw=raw, spaced=raw, forb=[raw, f"{fa}.{sa}{nn}"], nn=nn, fa=fa, sa=sa)
    raw = f"{fa}{nn}@examplebank"
    return dict(raw=raw, spaced=raw, forb=[raw], nn=nn)


def spoken_phone(raw, lang, dev):
    if lang == "english":
        return words(raw, EN_DW)
    if lang == "hindi":
        return words(raw, HI_DW)
    if lang == "hinglish":
        return words(raw, HN_DW)
    return dev_digits(raw)


def spoken_email(v, lang):
    fa, sa, nn = v["fa"], v["sa"], v["nn"]
    if lang == "english":
        return f"{fa} dot {sa} {words(nn, EN_DW)} at example dot com"
    if lang == "hindi":
        return f"{fa} डॉट {sa} {words(nn, HI_DW)} एट एग्ज़ाम्पल डॉट कॉम"
    if lang == "hinglish":
        return f"{fa} dot {sa} {words(nn, HN_DW)} at example dot com"
    return f"{fa} डॉट {sa} {dev_digits(nn)} at example डॉट com"


def canon_signature(sessions, gt):
    """Language-independent fingerprint: action sequence + canonical facts + probe behaviours."""
    acts = [(t["annotation"].get("expected_action"), t["annotation"].get("fact_type"))
            for s in sessions for t in s["turns"] if t["speaker"] == "user"]
    store = [(e.get("fact_type"), e.get("canonical_value"), e.get("entity")) for e in gt["expected_store"]]
    probes = [(p["probe_id"], p["expected_behavior"], p.get("expected_answer", {}).get("canonical_value")) for p in gt["probes"]]
    return hashlib.sha1(json.dumps([acts, store, probes, gt.get("expected_resolution")], ensure_ascii=False).encode()).hexdigest()[:12]
