"""Paired before/after statistics. Instances of the same scenario (4 language variants) are resampled together."""
import numpy as np
import pandas as pd


def metric_matrix(df, metric):
    """instance x system table of 0/1 (NaN where not applicable)."""
    d = df[["instance_id", "system", metric]].copy()
    d[metric] = pd.to_numeric(d[metric].map(lambda v: np.nan if v is None or (isinstance(v, float) and np.isnan(v)) else float(v)), errors="coerce")
    return d.groupby(["instance_id", "system"])[metric].last().unstack("system")


def cluster_bootstrap(delta, clusters, n_boot=2000, seed=7):
    """mean(delta) with a 95% bootstrap CI, resampling whole scenarios."""
    d = delta.dropna()
    if d.empty:
        return np.nan, np.nan, np.nan, 0
    g = clusters.reindex(d.index)
    agg = d.groupby(g).agg(["sum", "count"])
    s, c = agg["sum"].to_numpy(), agg["count"].to_numpy()
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(s), (n_boot, len(s)))
    boots = s[idx].sum(1) / c[idx].sum(1)
    return d.mean(), np.percentile(boots, 2.5), np.percentile(boots, 97.5), len(d)


def paired_change(df, metric, before, after):
    """after - before on the instances both systems completed. Returns (delta, lo, hi, n) in percentage points."""
    m = metric_matrix(df, metric)
    if before not in m or after not in m:
        return None
    clusters = df.drop_duplicates("instance_id").set_index("instance_id")["scenario_id"]
    delta, lo, hi, n = cluster_bootstrap(m[after] - m[before], clusters)
    return None if n == 0 else (100 * delta, 100 * lo, 100 * hi, n)


def fmt(t):
    return "-" if t is None else f"{t[0]:+.1f} [{t[1]:+.1f}, {t[2]:+.1f}]"
