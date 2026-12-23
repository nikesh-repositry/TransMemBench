import csv, hashlib, math, pathlib, random, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")

FROZEN_CSV = pathlib.Path("results_backup/paper1_frozen/all_scores.csv")
EXPECTED_SHA = "D7540ED390BC15D8A0197463E141EF815A3411D8E30A3C0F556FA9B17228ED31"
actual_sha = hashlib.sha256(FROZEN_CSV.read_bytes()).hexdigest().upper()
assert actual_sha == EXPECTED_SHA, f"SHA mismatch! Got {actual_sha}"

OUT = pathlib.Path("paper1_artifacts")
OUT.mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader(FROZEN_CSV.open(encoding="utf-8", newline="")))
assert len(rows) == 1416, f"Expected 1416 rows, got {len(rows)}"
leaks = sum(1 for r in rows if "groq" in r["llm"].lower() and "langmem" in r["run"].lower())
assert leaks == 0, f"Found {leaks} leaked Groq-LangMem rows!"

def to_bool(v):
    return str(v).strip().lower() == "true"

def wilson_ci(k, n, z=1.959963984540054):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return max(0.0, center - half) * 100.0, min(1.0, center + half) * 100.0

def cell(rs, col):
    n = len(rs)
    k = sum(to_bool(r[col]) for r in rs)
    pct = 100.0 * k / n if n else 0.0
    lo, hi = wilson_ci(k, n)
    return f"{k}/{n} ({pct:.1f}%, [{lo:.1f}, {hi:.1f}])"

def short_cell(rs, col):
    n = len(rs)
    k = sum(to_bool(r[col]) for r in rs)
    return f"{k}/{n} ({100.0 * k / n:.1f}%)" if n else "n/a"

def boot_ci(diffs, rng, B=10000):
    n = len(diffs)
    mean = sum(diffs) / n
    samples = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return mean * 100.0, samples[int(0.025 * B)] * 100.0, samples[int(0.975 * B)] * 100.0

RUN_MINI = "after__mem0__gemini-gemini-3.5-flash-lite__plain__n6__minilm_multi__v1__P-memory_admission"
RUN_BGE  = "after__mem0__gemini-gemini-3.5-flash-lite__plain__n6__bge_m3__v1__P-memory_admission"

variants = [("english", "EN"), ("hindi", "HI"), ("hinglish", "HN"), ("code_mixed", "CM")]
mini_rows = [r for r in rows if r["run"] == RUN_MINI]
bge_rows  = [r for r in rows if r["run"] == RUN_BGE]

# --- 1. Main Table (Gemini V1 confirmatory, after integrating Mem0) ---
md1 = [
    "# Table 1: Confirmatory V1 (test), Gemini (gemini-3.5-flash-lite) - After Integrating Mem0 (threshold = 0.1)",
    "",
    "Format: `k/n (%, [Wilson 95% CI])`. Frozen automated scores (`all_scores.csv` SHA-256: `D7540ED3...ED31`).",
    "",
    "| Variant | n | RETR_HIT: minilm_multi | RETR_HIT: bge_m3 | ANS_OK: minilm_multi | ANS_OK: bge_m3 | STORE_OK: minilm_multi | STORE_OK: bge_m3 | RETR_OK: minilm_multi | RETR_OK: bge_m3 |",
    "|---|---:|---|---|---|---|---|---|---|---|",
]
for vkey, vlbl in variants + [("ALL", "ALL")]:
    rm = mini_rows if vkey == "ALL" else [r for r in mini_rows if r["variant"] == vkey]
    rb = bge_rows  if vkey == "ALL" else [r for r in bge_rows  if r["variant"] == vkey]
    md1.append(
        f"| {vlbl} | {len(rm)} | {cell(rm,'RETR_HIT')} | {cell(rb,'RETR_HIT')} | "
        f"{cell(rm,'ANS_OK')} | {cell(rb,'ANS_OK')} | {cell(rm,'STORE_OK')} | {cell(rb,'STORE_OK')} | "
        f"{cell(rm,'RETR_OK')} | {cell(rb,'RETR_OK')} |"
    )

by_run = {
    RUN_MINI: {(r["scenario_id"], r["variant"]): r for r in mini_rows},
    RUN_BGE:  {(r["scenario_id"], r["variant"]): r for r in bge_rows},
}
scenarios = sorted({sid for (sid, _) in by_run[RUN_BGE]})
assert len(scenarios) == 30

rng = random.Random(42)
md1 += [
    "",
    "## Paired Bootstrap 95% CIs (n = 30 scenarios, 10,000 resamples, seed = 42)",
    "",
    "| Metric | Contrast | Delta (pp) | 95% CI (pp) |",
    "|---|---|---:|---|",
]
for metric in ("RETR_HIT", "ANS_OK", "STORE_OK", "RETR_OK"):
    contrasts = [
        ("minilm_multi: HN - EN", lambda s, m=metric: int(to_bool(by_run[RUN_MINI][(s,"hinglish")][m])) - int(to_bool(by_run[RUN_MINI][(s,"english")][m]))),
        ("bge_m3: HN - EN",       lambda s, m=metric: int(to_bool(by_run[RUN_BGE][(s,"hinglish")][m]))  - int(to_bool(by_run[RUN_BGE][(s,"english")][m]))),
        ("HN: bge_m3 - minilm",   lambda s, m=metric: int(to_bool(by_run[RUN_BGE][(s,"hinglish")][m]))  - int(to_bool(by_run[RUN_MINI][(s,"hinglish")][m]))),
        ("EN: bge_m3 - minilm",   lambda s, m=metric: int(to_bool(by_run[RUN_BGE][(s,"english")][m]))   - int(to_bool(by_run[RUN_MINI][(s,"english")][m]))),
        ("DiD: (HN bge-mini) - (EN bge-mini)", lambda s, m=metric: (
            (int(to_bool(by_run[RUN_BGE][(s,"hinglish")][m])) - int(to_bool(by_run[RUN_MINI][(s,"hinglish")][m]))) -
            (int(to_bool(by_run[RUN_BGE][(s,"english")][m]))  - int(to_bool(by_run[RUN_MINI][(s,"english")][m])))
        )),
        ("HI: bge_m3 - minilm",   lambda s, m=metric: int(to_bool(by_run[RUN_BGE][(s,"hindi")][m]))      - int(to_bool(by_run[RUN_MINI][(s,"hindi")][m]))),
        ("CM: bge_m3 - minilm",   lambda s, m=metric: int(to_bool(by_run[RUN_BGE][(s,"code_mixed")][m])) - int(to_bool(by_run[RUN_MINI][(s,"code_mixed")][m]))),
    ]
    for label, fn in contrasts:
        mean, lo, hi = boot_ci([fn(s) for s in scenarios], rng)
        md1.append(f"| {metric} | {label} | {mean:+.1f} | [{lo:+.1f}, {hi:+.1f}] |")

(OUT / "table_main_v1_mem0.md").write_text("\n".join(md1) + "\n", encoding="utf-8")

# --- 2. Hinglish Subtype Table (ADM1-ADM5) ---
md2 = [
    "# Table 2: Confirmatory V1 (test) Hinglish Subtypes - After Integrating Mem0 (Gemini)",
    "",
    "| Subtype | n | RETR_HIT: minilm_multi | RETR_HIT: bge_m3 | ANS_OK: minilm_multi | ANS_OK: bge_m3 | STORE_OK: minilm_multi | STORE_OK: bge_m3 |",
    "|---|---:|---|---|---|---|---|---|",
]
subtypes = sorted({r["subtype"] for r in bge_rows})
for st in subtypes:
    sm = [r for r in mini_rows if r["variant"] == "hinglish" and r["subtype"] == st]
    sb = [r for r in bge_rows  if r["variant"] == "hinglish" and r["subtype"] == st]
    md2.append(
        f"| {st} | {len(sb)} | {short_cell(sm,'RETR_HIT')} | {short_cell(sb,'RETR_HIT')} | "
        f"{short_cell(sm,'ANS_OK')} | {short_cell(sb,'ANS_OK')} | {short_cell(sm,'STORE_OK')} | {short_cell(sb,'STORE_OK')} |"
    )
(OUT / "table_v1_hn_subtypes.md").write_text("\n".join(md2) + "\n", encoding="utf-8")

# --- 3. V1 Baselines Split (Gemini separate from Groq) ---
def v1_panel(title, run_list):
    out = [
        f"## {title}",
        "",
        "| System (V1 test, memory_admission) | n | STORE_OK | RETR_HIT | RETR_OK | ANS_OK |",
        "|---|---:|---|---|---|---|",
    ]
    for label, rn in run_list:
        rs = [r for r in rows if r["run"] == rn and r["data"] == "v1" and r["pillar"] == "memory_admission"]
        out.append(f"| {label} | {len(rs)} | {cell(rs,'STORE_OK')} | {cell(rs,'RETR_HIT')} | {cell(rs,'RETR_OK')} | {cell(rs,'ANS_OK')} |")
    return out

md3 = ["# Table 3: Confirmatory V1 (test) memory_admission - Strictly Separated by LLM", ""]
md3 += v1_panel("Panel A: Gemini (gemini-3.5-flash-lite)", [
    ("no_memory", "before__no_memory__gemini-gemini-3.5-flash-lite__plain__n6__v1__P-memory_admission"),
    ("full_context", "before__full_context__gemini-gemini-3.5-flash-lite__plain__n6__v1__P-memory_admission"),
    ("after integrating mem0_raw [minilm_multi]", "after__mem0_raw__gemini-gemini-3.5-flash-lite__plain__n6__minilm_multi__v1__P-memory_admission"),
    ("after integrating Mem0 [minilm_multi]", RUN_MINI),
    ("after integrating Mem0 [bge_m3]", RUN_BGE),
])
md3 += [""]
md3 += v1_panel("Panel B: Groq (openai/gpt-oss-120b) - no_memory unscheduled on V1", [
    ("full_context", "before__full_context__groq-openai_gpt-oss-120b__plain__n6__v1__P-memory_admission"),
    ("after integrating mem0_raw [minilm_multi]", "after__mem0_raw__groq-openai_gpt-oss-120b__plain__n6__minilm_multi__v1__P-memory_admission"),
])
(OUT / "table_v1_baselines_split.md").write_text("\n".join(md3) + "\n", encoding="utf-8")

# --- 4. V2 Exploratory (dev, memory_admission slice ONLY, n=36/run) ---
def v2_panel(title, run_list):
    out = [
        f"## {title}",
        "",
        "| System (V2 dev, memory_admission slice) | n | STORE_OK | RETR_HIT | RETR_OK | ANS_OK |",
        "|---|---:|---|---|---|---|",
    ]
    for label, rn in run_list:
        rs = [r for r in rows if r["run"] == rn and r["data"] == "v2" and r["pillar"] == "memory_admission"]
        out.append(f"| {label} | {len(rs)} | {cell(rs,'STORE_OK')} | {cell(rs,'RETR_HIT')} | {cell(rs,'RETR_OK')} | {cell(rs,'ANS_OK')} |")
    return out

md4 = ["# Table 4: Exploratory V2 (dev) memory_admission Slice Only (n=36/run; separate from V1 test)", ""]
md4 += v2_panel("Panel A: Gemini (gemini-3.5-flash-lite)", [
    ("no_memory", "before__no_memory__gemini-gemini-3.5-flash-lite__plain__n3__v2__S-f1d9fe"),
    ("full_context", "before__full_context__gemini-gemini-3.5-flash-lite__plain__n3__v2__S-f1d9fe"),
    ("after integrating mem0_raw [minilm_multi]", "after__mem0_raw__gemini-gemini-3.5-flash-lite__plain__n3__minilm_multi__v2__S-f1d9fe"),
    ("after integrating Mem0 [minilm_multi]", "after__mem0__gemini-gemini-3.5-flash-lite__plain__n3__minilm_multi__v2__S-f1d9fe"),
    ("after integrating LangMem [minilm_multi]", "after__langmem__gemini-gemini-3.5-flash-lite__plain__n3__minilm_multi__v2__S-f1d9fe"),
])
md4 += [""]
md4 += v2_panel("Panel B: Groq (openai/gpt-oss-120b) - Q1 LangMem archived; Mem0 HTTP 413", [
    ("no_memory", "before__no_memory__groq-openai_gpt-oss-120b__plain__n3__v2__S-f1d9fe"),
    ("full_context", "before__full_context__groq-openai_gpt-oss-120b__plain__n3__v2__S-f1d9fe"),
    ("after integrating mem0_raw [minilm_multi]", "after__mem0_raw__groq-openai_gpt-oss-120b__plain__n3__minilm_multi__v2__S-f1d9fe"),
])
(OUT / "table_v2_exploratory_adm.md").write_text("\n".join(md4) + "\n", encoding="utf-8")

# --- 5. Headline Chart: Fig 1 (Hinglish RETR_HIT 53.3% -> 100.0%, gap -40.0 -> 0.0 pp) ---
labels = ["English\n(EN)", "Hindi\n(HI)", "Hinglish\n(HN)", "Code-Mixed\n(CM)"]
xs = list(range(len(labels)))
w = 0.36

mini_vals, mini_lo, mini_hi, mini_kn = [], [], [], []
bge_vals, bge_lo, bge_hi, bge_kn = [], [], [], []
for vkey, _ in variants:
    rm = [r for r in mini_rows if r["variant"] == vkey]
    rb = [r for r in bge_rows  if r["variant"] == vkey]
    km, nm = sum(to_bool(r["RETR_HIT"]) for r in rm), len(rm)
    kb, nb = sum(to_bool(r["RETR_HIT"]) for r in rb), len(rb)
    pm, pb = 100.0 * km / nm, 100.0 * kb / nb
    lm, hm = wilson_ci(km, nm)
    lb, hb = wilson_ci(kb, nb)
    mini_vals.append(pm); mini_lo.append(max(0.0, pm - lm)); mini_hi.append(max(0.0, hm - pm)); mini_kn.append(f"{km}/{nm}")
    bge_vals.append(pb);  bge_lo.append(max(0.0, pb - lb));  bge_hi.append(max(0.0, hb - pb));  bge_kn.append(f"{kb}/{nb}")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8,
})

fig, ax = plt.subplots(figsize=(7.0, 3.85))
ax.axvspan(2 - 0.46, 2 + 0.46, color="#FFF2E2", alpha=0.85, zorder=0)

ax.bar([x - w/2 for x in xs], mini_vals, width=w, color="#8C9BA5", edgecolor="#52606D", linewidth=0.7,
       yerr=[mini_lo, mini_hi], capsize=3.5, error_kw=dict(ecolor="#222222", lw=1.0),
       label="After integrating Mem0 (minilm_multi)", zorder=3)
ax.bar([x + w/2 for x in xs], bge_vals, width=w, color="#1F6F8B", edgecolor="#124559", linewidth=0.7,
       yerr=[bge_lo, bge_hi], capsize=3.5, error_kw=dict(ecolor="#222222", lw=1.0),
       label="After integrating Mem0 (bge_m3)", zorder=3)

for i in xs:
    top_m = mini_vals[i] + mini_hi[i]
    top_b = bge_vals[i] + bge_hi[i]
    ax.text(i - w/2, top_m + 2.4, f"{mini_vals[i]:.1f}%", ha="center", va="bottom", fontsize=7.3, color="#333333", fontweight="bold")
    ax.text(i + w/2, top_b + 2.4, f"{bge_vals[i]:.1f}%",  ha="center", va="bottom", fontsize=7.3, color="#124559", fontweight="bold")
    ax.text(i - w/2, 6, mini_kn[i], ha="center", va="bottom", fontsize=7.2, color="white", fontweight="bold", zorder=4)
    ax.text(i + w/2, 6, bge_kn[i],  ha="center", va="bottom", fontsize=7.2, color="white", fontweight="bold", zorder=4)

ax.text(
    2, 120.0,
    "HN gain: +46.7 pp [95% CI: +30.0, +63.3]\nHN\u2212EN gap: \u221240.0 pp \u2192 0.0 pp",
    ha="center", va="center", fontsize=7.5, fontweight="bold", color="#7A3E00",
    bbox=dict(boxstyle="round,pad=0.38", facecolor="#FFF8EE", edgecolor="#D9822B", linewidth=0.9),
    zorder=5,
)

ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=9)
ax.set_ylabel("Retrieval Hit Rate \u2014 RETR_HIT (%)", fontsize=9, fontweight="bold")
ax.set_ylim(0, 136)
ax.set_yticks([0, 20, 40, 60, 80, 100])
ax.grid(axis="y", linestyle="--", linewidth=0.6, color="#CCCCCC", zorder=1)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.11), ncol=2, frameon=False, fontsize=8.3)
fig.suptitle("V1 (test): Retrieval Recovery After Swapping Embedder (threshold = 0.1)", y=1.02, fontsize=10, fontweight="bold")
fig.text(0.5, -0.02, "Gemini (gemini-3.5-flash-lite) | memory_admission pillar | n = 30 scenarios/variant | Frozen automated scores (error bars: Wilson 95% CI)",
         ha="center", fontsize=7.2, color="#555555")

fig.tight_layout()
fig.savefig(OUT / "fig1_hinglish_retrieval.png", dpi=300, bbox_inches="tight")
fig.savefig(OUT / "fig1_hinglish_retrieval.pdf", bbox_inches="tight")
plt.close(fig)

print("=== SAVED ARTIFACTS ===")
for f in sorted(OUT.iterdir()):
    print(f"  - {f} ({f.stat().st_size} bytes)")

print("\n" + "\n".join(md1))
print("\n" + "\n".join(md2))
print("\n" + "\n".join(md3))
print("\n" + "\n".join(md4))
