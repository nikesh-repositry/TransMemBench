# -*- coding: utf-8 -*-
"""Real-world messiness for TransMemBench v2: spelling drift, SMS-style abbreviations, typos, filler words."""
import re

HN_MAP = {
    "mera": ["mera", "mra"], "meri": ["meri", "mri"], "mere": ["mere", "mre"], "hai": ["hai", "h", "hai"], "hain": ["hain", "hn", "hai"],
    "mein": ["mein", "me"], "nahi": ["nahi", "nhi", "nai"], "bahut": ["bahut", "bohot", "bhot"], "mujhe": ["mujhe", "muje", "mjhe"],
    "kya": ["kya", "kia", "kyaa"], "aur": ["aur", "or"], "ke": ["ke", "k"], "ka": ["ka", "k"], "liye": ["liye", "lie"],
    "abhi": ["abhi", "abi"], "toh": ["toh", "to", "tho"], "pasand": ["pasand", "psnd"], "kaafi": ["kaafi", "kafi", "kaphi"],
    "kab": ["kab", "kb"], "kahan": ["kahan", "kaha", "kahaan"], "hoon": ["hoon", "hun", "hu"], "ghar": ["ghar", "ghr"],
    "naam": ["naam", "nam"], "bhi": ["bhi", "bi"], "yeh": ["yeh", "ye"], "woh": ["woh", "wo"], "tha": ["tha", "th"],
    "hua": ["hua", "hwa"], "bata": ["bata", "bta"], "dijiye": ["dijiye", "dijie"], "kitne": ["kitne", "ktne"],
    "rehte": ["rehte", "rahte", "rhte"], "rahe": ["rahe", "rhe"], "kuch": ["kuch", "kch"], "sab": ["sab", "sb"], "pehle": ["pehle", "phle", "pahle"],
}
EN_MAP = {
    "you": ["u"], "your": ["ur"], "please": ["pls", "plz"], "because": ["bcoz", "cuz"], "tomorrow": ["tmrw"], "i'm": ["im"],
    "about": ["abt"], "and": ["n"], "really": ["rly"], "thanks": ["thx"], "okay": ["ok"], "birthday": ["bday"], "favorite": ["fav"],
    "number": ["num"], "right": ["rite"], "tonight": ["2nite"], "everything": ["everythin"], "with": ["wid"],
}
HI_MAP = {
    "में": ["में", "मे"], "है": ["है", "हे"], "हैं": ["हैं", "है"], "मुझे": ["मुझे", "मुजे"], "बहुत": ["बहुत", "बहोत"],
    "नहीं": ["नहीं", "नही"], "कभी": ["कभी", "कबी"], "अभी": ["अभी", "अबी"], "पसंद": ["पसंद", "पसन्द"], "काफ़ी": ["काफ़ी", "काफी"],
    "ज़रूर": ["ज़रूर", "जरूर"], "फ़ोन": ["फ़ोन", "फोन"], "ईमेल": ["ईमेल", "इमेल"], "नंबर": ["नंबर", "नम्बर"], "जन्मदिन": ["जन्मदिन", "जनमदिन"],
    "कहाँ": ["कहाँ", "कहां"], "यह": ["यह", "ये"], "वे": ["वे", "वो"], "उनका": ["उनका", "उसका"], "बताइए": ["बताइए", "बताईये"],
    "दीजिए": ["दीजिए", "दीजिये"], "कीजिए": ["कीजिए", "कीजिये"], "सब": ["सब", "सभी"], "पहले": ["पहले", "पेहले"],
}
PRE = {"english": ["btw ", "tbh ", "ok so ", "also, ", "hey, "],
       "hindi": ["यार, ", "वैसे ", "अच्छा सुनो, ", "अरे, "],
       "hinglish": ["yaar ", "btw ", "waise ", "matlab ", "acha suno, ", "arre "],
       "code_mixed": ["yaar ", "btw ", "वैसे ", "अरे, ", "ok so "]}
SUF = {"english": [" lol", " haha", " :)"], "hindi": [" यार", " ना", " हाहा"],
       "hinglish": [" yaar", " na", " haha"], "code_mixed": [" yaar", " na", " lol"]}

_TOK = re.compile(r"[A-Za-z']+|[\u0900-\u0963\u0965-\u097F]+|[^A-Za-z'\u0900-\u0963\u0965-\u097F]+")
_PH = re.compile(r"(\{[^}]*\})")


def _case(src, new):
    return new.capitalize() if src[:1].isupper() else new


def noise_literal(s, lang, rng, level):
    if level not in ("mid", "full"):
        return s
    p_map, p_typo, p_i = (0.55, 0.07, 0.5) if level == "full" else (0.30, 0.0, 0.3)
    out = []
    for t in _TOK.findall(s):
        if re.match(r"[A-Za-z']", t):
            low, rep = t.lower(), None
            if low == "i" and lang in ("english", "code_mixed") and rng.random() < p_i:
                t = "i"
            elif lang in ("hinglish", "code_mixed") and low in HN_MAP and rng.random() < p_map:
                rep = rng.choice(HN_MAP[low])
            elif lang in ("english", "code_mixed") and low in EN_MAP and rng.random() < p_map:
                rep = rng.choice(EN_MAP[low])
            if rep is not None:
                t = _case(t, rep)
            elif len(t) >= 5 and p_typo and rng.random() < p_typo and lang != "hindi":
                i = rng.randrange(1, len(t) - 2)
                t = t[:i] + t[i + 1] + t[i] + t[i + 2:]
        elif lang in ("hindi", "code_mixed") and t in HI_MAP and rng.random() < p_map:
            t = rng.choice(HI_MAP[t])
        out.append(t)
    return "".join(out)


def noisify(tpl, lang, rng, level="full"):
    """Noise only the literal words of a template; {placeholders} (names, cities, numbers) stay untouched."""
    return "".join(p if (p.startswith("{") and p.endswith("}")) else noise_literal(p, lang, rng, level) for p in _PH.split(tpl))


def finish(text, lang, rng, level="full"):
    """Message-level messiness. none = untouched; light = case/punctuation only; mid = a little filler; full = lots."""
    if level == "none":
        return text
    p_pre, p_suf, p_low, p_drop = {"full": (0.35, 0.2, 0.5, 0.5), "mid": (0.15, 0.1, 0.3, 0.3), "light": (0.0, 0.0, 0.5, 0.5)}[level]
    t = text
    first = re.match(r"[A-Za-z]+", t)
    already = bool(first) and first.group(0).lower() in ("btw", "actually", "fyi", "honestly", "by")
    if level in ("full", "mid"):
        if rng.random() < p_pre and not already:
            t = rng.choice(PRE[lang]) + t
        if rng.random() < p_suf and not t.rstrip().endswith("?"):
            t = t.rstrip().rstrip(".।!") + rng.choice(SUF[lang])
    if rng.random() < p_low and t[:1].isascii() and t[:1].isupper():
        t = t[0].lower() + t[1:]
    if rng.random() < p_drop:
        t = t.rstrip().rstrip(".।")
    return t
