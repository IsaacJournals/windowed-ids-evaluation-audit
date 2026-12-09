# P17 REMEDIAL C1 + C2 + C3 (CPU only, analysis of SAVED FULL predictions; no raw dataset, no training, no GPU).
# EXPLORATORY and post-look: written after the FULL results (p17-v2.4, job_123) were seen. No pre-declared gate, threshold, hypothesis or verdict is changed.
# Reads  (read-only) MI10_P17/project_outputs/predictions/{ds}_{rung}_{model}_{smote}_{rule}_s{seed}_FULL_PAPER_RUN_p17-v2.4.{parquet,json}
# Writes ONLY to      MI10_P17/project_outputs/remedial/   (tables/, figures/, checkpoints/, REMEDIAL_AUDIT.md, GATE_CHANGELOG_ENTRY_remedial.md). FULL outputs are never written.
# Runner contract: the runner exports the job mode as P17_MODE (e.g. REMEDIAL_C123) and P17_IN_COLAB=1. This script only RECORDS P17_MODE; it never uses it, or any
# other inherited variable (P17_DUMMY_MODE, P17_PROFILE, ...), to select a profile (lesson R26). It has no profiles.
import os, sys, time, json, re, zlib, itertools, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

MODEL_VERSION = "p17-remedial-v1.0"           # in every checkpoint name
SRC_TAG = "FULL_PAPER_RUN_p17-v2.4"           # the FULL run whose predictions are read
RUN_MODE = os.environ.get("P17_MODE", "REMEDIAL_C123")          # recorded only
LOCAL = os.environ.get("P17_REMEDIAL_LOCAL_DUMMY") == "1"
T0 = time.time()
def say(m): print(f"[{time.time() - T0:6.0f}s] {m}", flush=True)

if LOCAL:
    ROOT = Path(os.environ["P17_REMEDIAL_ROOT"])                       # dummy tree with the same layout as MI10_P17
else:
    if not os.path.exists("/content/drive/MyDrive"):
        from google.colab import drive; drive.mount("/content/drive")
    ROOT = Path("/content/drive/MyDrive/MI10_P17")
PRED = ROOT / "project_outputs" / "predictions"
OUT = ROOT / "project_outputs" / "remedial"
assert OUT.name == "remedial" and OUT.parent.name == "project_outputs"          # guard: never write anywhere else
TABLES, FIGS, CK = OUT / "tables", OUT / "figures", OUT / "checkpoints"
for d in (TABLES, FIGS, CK): d.mkdir(parents=True, exist_ok=True)
NB = int(os.environ.get("P17_REM_NBOOT", "200" if LOCAL else "1000"))          # time-block bootstrap resamples
NB_SEED = int(os.environ.get("P17_REM_NBOOT_SEED", "500" if LOCAL else "2000"))  # seed bootstrap resamples (C3)
BLOCK_S = 3600                                                                   # bootstrap block = one hour of test time
ALPHA = 0.05
say(f"P17 remedial {MODEL_VERSION} | recorded P17_MODE={RUN_MODE} | local={LOCAL} | root={ROOT} | NB={NB}")

# ------------------------------------------------------------------ expected grid (exactly the FULL_PAPER_RUN profile of p17-v2.4)
DS = ["cic17", "cic17c", "unsw"]; SEEDS = range(5)
RUNGS = ["R0g", "R0", "R1_k1", "R1_k5", "R1_k20", "R1_k100", "R1_k1000", "R2", "R3"]
def expected_grid():
    e = set()
    for ds in DS:
        for r in RUNGS:
            for a in ("cnn_lstm", "lgbm_flow"):
                for s in SEEDS: e.add((ds, r, a, "off", "last", s))
        for r in ("R0", "R1_k1", "R2"):
            for a in ("tcn", "transformer", "xgb_window"):
                for s in SEEDS: e.add((ds, r, a, "off", "last", s))
        for r in ("R0", "R1_k1", "R1_k100", "R2"):
            for a in ("cnn_lstm", "lgbm_flow"):
                for s in SEEDS:
                    for rule in ("last", "any"): e.add((ds, r, a, "off", rule, s))
    for ds in ("cic17", "unsw"):
        for r in ("R0", "R2"):
            for a in ("cnn_lstm", "lgbm_flow"):
                for s in SEEDS:
                    for sm in ("off", "flow", "window"):
                        if sm == "window" and a != "cnn_lstm": continue
                        e.add((ds, r, a, sm, "last", s))
        for b in (60, 300, 900, 1800, 3600):
            for a in ("cnn_lstm", "lgbm_flow"):
                for s in SEEDS: e.add((ds, f"R2FSb{b}", a, "off", "last", s))
    return e
EXPECTED = expected_grid()
NAME = re.compile(r"^(cic17c|cic17|unsw)_(R0g|R0|R1_k\d+|R2FSb\d+|R2|R3)_(cnn_lstm|lgbm_flow|tcn|transformer|xgb_window)_(off|flow|window)_(last|any)_s(\d+)_" + re.escape(SRC_TAG) + r"\.parquet$")
def tag_of(k): return f"{k[0]}_{k[1]}_{k[2]}_{k[3]}_{k[4]}_s{k[5]}_{SRC_TAG}"

# ------------------------------------------------------------------ T7: inputs cached on Drive as per-file count summaries, with a completion marker
CACHE_MARK = CK / f"CACHE_{MODEL_VERSION}.DONE"
def atomic_write(path, writer):
    tmp = path.with_name(path.name + ".tmp"); writer(tmp); os.replace(tmp, path)
BENIGN_NAMES = None
def summarize(path):
    """One prediction file -> (meta, agg). agg rows: (block, key, n, npred); key = attack family | '__benign__' | '__tail__' (attack window whose last flow is benign, rule 'any')."""
    q = pd.read_parquet(path, columns=["win_end", "y", "p1", "fam", "t"])
    p = q.p1.to_numpy(float); fin = np.isfinite(p); n_nonfin = int((~fin).sum())
    n_dup = int(q.win_end.duplicated().sum()); q = q[fin].copy(); p = p[fin]
    q["pred"] = (p >= 0.5).astype(int); y = q.y.to_numpy(int)
    benign_fams = set(q.fam[y == 0].unique())
    key = np.where(y == 0, "__benign__", np.where(q.fam.isin(benign_fams), "__tail__", q.fam.astype(str)))
    blk = np.floor(q.t.to_numpy(float) / BLOCK_S).astype(np.int64)
    agg = pd.DataFrame({"block": blk, "key": key, "pred": q.pred.to_numpy(), "one": 1}).groupby(["block", "key"]).agg(n=("one", "sum"), npred=("pred", "sum")).reset_index()
    meta = dict(n=int(len(q)), n_nonfinite=n_nonfin, n_dup_win_end=n_dup, p1_mean=float(p.mean()), p1_sd=float(p.std()), p1_hi=float((p > 0.99).mean()), p1_lo=float((p < 0.01).mean()),
                benign_names=sorted(map(str, benign_fams)))
    return meta, agg
def load_or_make(k, f):
    stem = CK / f"sum_{tag_of(k)}_{MODEL_VERSION}"
    pq, js = stem.with_suffix(".parquet"), stem.with_suffix(".json")
    if pq.exists() and js.exists():
        try: return json.loads(js.read_text()), pd.read_parquet(pq)
        except Exception: pass
    meta, agg = summarize(f)
    atomic_write(pq, lambda t: agg.to_parquet(t, index=False)); atomic_write(js, lambda t: t.write_text(json.dumps(meta)))
    return meta, agg

# ------------------------------------------------------------------ inventory (every file in the predictions folder) + integrity
say("listing predictions")
files = {}; dup_tags = []; unparsed = []
for f in sorted(PRED.glob("*.parquet")):
    m = NAME.match(f.name)
    if not m:
        if SRC_TAG in f.name: unparsed.append(f.name)
        continue
    k = (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5), int(m.group(6)))
    if k in files: dup_tags.append(f.name)
    files[k] = f
have = set(files); missing_pred = sorted(EXPECTED - have); extra_pred = sorted(have - EXPECTED)
say(f"FULL prediction files {len(have)} / expected {len(EXPECTED)} | missing {len(missing_pred)} | extra {len(extra_pred)} | duplicates {len(dup_tags)} | unparsed {len(unparsed)}")
sidecar_missing = [tag_of(k) for k in have if not (PRED / (tag_of(k) + ".json")).exists()]

COUNTS = {}; META = {}
done = 0
for k in sorted(have):
    META[k], agg = load_or_make(k, files[k]); COUNTS[k] = agg; done += 1
    if done % 100 == 0: say(f"summarised {done}/{len(have)}")
atomic_write(CACHE_MARK, lambda t: t.write_text(f"{MODEL_VERSION} {time.ctime()} files={len(have)}\n"))
say("input cache complete (marker written)")

class Cnt:
    """block x key count matrices for one prediction file (for time-block bootstrap by multinomial block weights)."""
    def __init__(s, agg):
        s.blocks = np.sort(agg.block.unique()); s.keys = sorted(agg.key.unique()); bi = {b: i for i, b in enumerate(s.blocks)}; ki = {k: i for i, k in enumerate(s.keys)}
        s.N = np.zeros((len(s.blocks), len(s.keys))); s.P = np.zeros_like(s.N)
        for b, kk, n, p in zip(agg.block, agg.key, agg.n, agg.npred): s.N[bi[b], ki[kk]] = n; s.P[bi[b], ki[kk]] = p
    def draw(s, rng, B): return rng.multinomial(len(s.blocks), np.full(len(s.blocks), 1 / len(s.blocks)), size=B).astype(float) @ np.hstack([s.N, s.P])
    def tot(s): return np.hstack([s.N, s.P]).sum(0, keepdims=True)
CC = {k: Cnt(a) for k, a in COUNTS.items()}
def f1(tp, fp, fn): d = 2 * tp + fp + fn; return np.where(d > 0, 2 * tp / np.where(d > 0, d, 1), 0.0)
def metrics_of(c, T):
    """T: (R, 2K) resampled totals [N | P]; returns {name: (R,)} with per-attack-key f1/recall plus __ALL__ macro_f1, attack_recall, fpr, alarm_rate."""
    K = len(c.keys); N, P = T[:, :K], T[:, K:]; kb = c.keys.index("__benign__") if "__benign__" in c.keys else None
    n_b = N[:, kb] if kb is not None else 0 * N[:, 0]; fp_ = P[:, kb] if kb is not None else 0 * N[:, 0]
    out = {}; atk = [i for i, kk in enumerate(c.keys) if kk != "__benign__"]
    for i in atk:
        tp, fn = P[:, i], N[:, i] - P[:, i]; out[("f1", c.keys[i])] = np.where(N[:, i] > 0, f1(tp, fp_, fn), np.nan); out[("recall", c.keys[i])] = np.where(N[:, i] > 0, tp / np.where(N[:, i] > 0, N[:, i], 1), np.nan)
    TP = P[:, atk].sum(1); FN = N[:, atk].sum(1) - TP; TN = n_b - fp_
    out[("f1", "__ALL__")] = 0.5 * (f1(TP, fp_, FN) + f1(TN, FN, fp_)); out[("recall", "__ALL__")] = np.where(TP + FN > 0, TP / np.where(TP + FN > 0, TP + FN, 1), np.nan)
    out[("fpr", "__ALL__")] = np.where(n_b > 0, fp_ / np.where(n_b > 0, n_b, 1), np.nan); out[("alarm", "__ALL__")] = (TP + fp_) / np.maximum(N.sum(1), 1)
    out[("n", "__ALL__")] = N.sum(1); out[("prev", "__ALL__")] = N[:, atk].sum(1) / np.maximum(N.sum(1), 1)
    for i in atk: out[("n", c.keys[i])] = N[:, i]
    return out
def seeds_of(ds, rung, model, smote, rule): return {k[5]: k for k in have if k[:5] == (ds, rung, model, smote, rule)}
def paired_contrast(ds, model, rule, rA, smA, rB, smB, tag):
    """metric(A) - metric(B), paired by seed (same seed in both files), mean over seeds; CI from time-block bootstrap (each file's own blocks resampled; mean over seeds per replicate)."""
    SA, SB = seeds_of(ds, rA, model, smA, rule), seeds_of(ds, rB, model, smB, rule); common = sorted(set(SA) & set(SB))
    if not common: return None
    rng = np.random.default_rng(zlib.crc32(f"{tag}|{ds}|{model}|{rule}|{rA}|{smA}|{rB}|{smB}".encode()))
    pt, bt, lvl_a, lvl_b = {}, {}, {}, {}
    for s in common:
        ca, cb = CC[SA[s]], CC[SB[s]]
        ma, mb = metrics_of(ca, ca.tot()), metrics_of(cb, cb.tot()); da, db = metrics_of(ca, ca.draw(rng, NB)), metrics_of(cb, cb.draw(rng, NB))
        for key in set(ma) & set(mb):
            if key[0] == "n": continue
            pt.setdefault(key, []).append(ma[key][0] - mb[key][0]); bt.setdefault(key, []).append(da[key] - db[key]); lvl_a.setdefault(key, []).append(ma[key][0]); lvl_b.setdefault(key, []).append(mb[key][0])
        for key in ma:
            if key[0] in ("n", "prev"): lvl_a.setdefault(key, []).append(ma[key][0])
    res = {}
    for key in pt:
        est = float(np.nanmean(pt[key])); bs = np.nanmean(np.vstack(bt[key]), 0) if np.isfinite(np.vstack(bt[key])).any() else np.full(NB, np.nan)
        res[key] = dict(est=est, boots=bs, lo=float(np.nanpercentile(bs, 100 * ALPHA / 2)) if np.isfinite(bs).any() else np.nan, hi=float(np.nanpercentile(bs, 100 * (1 - ALPHA / 2))) if np.isfinite(bs).any() else np.nan,
                        a=float(np.nanmean(lvl_a[key])), b=float(np.nanmean(lvl_b[key])), n_seeds=len(common))
    for key in lvl_a:
        if key[0] in ("n", "prev"): res[key] = dict(a=float(np.nanmean(lvl_a[key])), n_seeds=len(common))
    return res

# ------------------------------------------------------------------ C1: per-family overlap effect
def per_family_overlap():
    rows, store = [], {}
    pairs = []
    for ds in DS:
        for model in ("cnn_lstm", "lgbm_flow", "tcn", "transformer", "xgb_window"):
            for rule in ("last", "any"):
                for r in ("R1_k1", "R1_k5", "R1_k20", "R1_k100", "R1_k1000"):
                    if seeds_of(ds, r, model, "off", rule) and seeds_of(ds, "R2", model, "off", rule): pairs.append((ds, model, rule, r))
    for ds, model, rule, r in pairs:
        res = paired_contrast(ds, model, rule, r, "off", "R2", "off", "c1")
        if not res: continue
        store[(ds, model, rule, r)] = res
        for (met, fam), v in res.items():
            if met not in ("f1", "recall") or "est" not in v: continue
            nk = res.get(("n", fam), {}).get("a", np.nan)
            rows.append(dict(dataset=ds, model=model, rule=rule, rung=r, ref_rung="R2", family=fam, metric=met, level_rung=v["a"], level_ref=v["b"], diff=v["est"], ci_lo=v["lo"], ci_hi=v["hi"],
                             n_seeds=v["n_seeds"], mean_n_windows_in_family_rung=nk, ci_inside_pm0p02=bool(np.isfinite(v["lo"]) and v["lo"] > -0.02 and v["hi"] < 0.02)))
    T = pd.DataFrame(rows); T.to_csv(TABLES / "c1_family_overlap.csv", index=False); return T, store
say("C1 per_family_overlap"); C1, C1S = per_family_overlap()
# figure
fig, axes = plt.subplots(1, 3, figsize=(15, 4.2), squeeze=False)
for ax, ds in zip(axes[0], DS):
    d = C1[(C1.dataset == ds) & (C1.model == "cnn_lstm") & (C1.rule == "last") & (C1.rung == "R1_k1") & (C1.metric == "f1")].sort_values("family") if len(C1) else C1
    if len(d):
        x = np.arange(len(d)); ax.bar(x, d["diff"], color="#4c78a8", yerr=[d["diff"] - d.ci_lo, d.ci_hi - d["diff"]], capsize=2); ax.set_xticks(x); ax.set_xticklabels(d.family, rotation=70, ha="right", fontsize=7)
        ax.axhline(0, color="k", lw=.6); ax.axhline(.02, color="grey", ls=":", lw=.6); ax.axhline(-.02, color="grey", ls=":", lw=.6)
    ax.set_title(f"{ds}: CNN-LSTM, last-flow, F1(R1_k1) - F1(R2)", fontsize=9); ax.set_ylabel("per-family F1 difference")
fig.tight_layout(); fig.savefig(FIGS / "c1_family_overlap.png", dpi=150); plt.close(fig)

# C1 check on cic17c + label-correction diff (families by name; corrected labels change the family set and prevalence)
def cic17c_diff():
    rows = []
    for model in ("cnn_lstm", "lgbm_flow"):
        for rule in ("last", "any"):
            for r in ("R1_k1", "R1_k100"):
                a, b = C1S.get(("cic17", model, rule, r)), C1S.get(("cic17c", model, rule, r))
                if not a or not b: continue
                fams = sorted({f for (m, f) in a if m == "f1" and "est" in a[(m, f)]} | {f for (m, f) in b if m == "f1" and "est" in b[(m, f)]})
                for f in fams:
                    va, vb = a.get(("f1", f)), b.get(("f1", f)); ia, ib = va is not None and "est" in va, vb is not None and "est" in vb
                    row = dict(model=model, rule=rule, rung=r, family=f, in_cic17=ia, in_cic17c=ib, mean_n_cic17=a.get(("n", f), {}).get("a", np.nan), mean_n_cic17c=b.get(("n", f), {}).get("a", np.nan),
                               diff_cic17=va["est"] if ia else np.nan, diff_cic17c=vb["est"] if ib else np.nan)
                    if ia and ib:
                        d = vb["boots"] - va["boots"]; row.update(delta_c_minus_o=vb["est"] - va["est"], delta_ci_lo=float(np.nanpercentile(d, 2.5)), delta_ci_hi=float(np.nanpercentile(d, 97.5)))
                    rows.append(row)
    T = pd.DataFrame(rows)
    pv = []
    for ds in ("cic17", "cic17c"):
        for rule in ("last", "any"):
            for r in ("R2", "R1_k1"):
                S = seeds_of(ds, r, "cnn_lstm", "off", rule)
                if S: pv.append(dict(dataset=ds, rule=rule, rung=r, family="__PREVALENCE__", mean_attack_prevalence=float(np.mean([metrics_of(CC[k], CC[k].tot())[("prev", "__ALL__")][0] for k in S.values()])), n_families=int(np.mean([len([x for x in CC[k].keys if not x.startswith("__")]) for k in S.values()]))))
    T = pd.concat([T, pd.DataFrame(pv)], ignore_index=True); T.to_csv(TABLES / "c1_cic17c_label_diff.csv", index=False); return T
say("C1 cic17c check"); C1C = cic17c_diff()

# ------------------------------------------------------------------ C2: SMOTE window audit and family effect
def smote_window_audit():
    rows = []
    for k in sorted(have):
        if k[3] == "off": continue
        js = PRED / (tag_of(k) + ".json")
        if not js.exists(): continue
        r = json.loads(js.read_text())
        rows.append(dict(level="experiment", dataset=k[0], rung=k[1], model=k[2], smote=k[3], seed=k[5], synth_window_frac=r.get("synth_window_frac", np.nan), n_train_used=r.get("n_train_used", np.nan),
                         macro_f1=r.get("macro_f1", np.nan), attack_recall=r.get("attack_recall", np.nan), fpr=r.get("fpr", np.nan)))
    E = pd.DataFrame(rows)
    if len(E):
        D = E.groupby(["dataset", "smote"]).agg(synth_window_frac=("synth_window_frac", "mean"), synth_min=("synth_window_frac", "min"), synth_max=("synth_window_frac", "max"), n_experiments=("seed", "size")).reset_index(); D.insert(0, "level", "dataset_mean")
        E = pd.concat([D, E], ignore_index=True)
    E.to_csv(TABLES / "c2_synthetic_window_fraction.csv", index=False); return E
say("C2 smote_window_audit"); C2A = smote_window_audit()
def smote_family_effect():
    rows = []
    for ds in ("cic17", "unsw"):
        for r in ("R0", "R2"):
            for model in ("cnn_lstm", "lgbm_flow"):
                for sm in ("flow", "window"):
                    if not seeds_of(ds, r, model, sm, "last"): continue
                    res = paired_contrast(ds, model, "last", r, sm, r, "off", "c2")
                    if not res: continue
                    for (met, fam), v in res.items():
                        if met not in ("f1", "recall") or "est" not in v: continue
                        rows.append(dict(dataset=ds, rung=r, model=model, smote=sm, family=fam, metric=met, level_smote=v["a"], level_off=v["b"], diff=v["est"], ci_lo=v["lo"], ci_hi=v["hi"], n_seeds=v["n_seeds"],
                                         mean_n_windows=res.get(("n", fam), {}).get("a", np.nan)))
                    # class prevalence and prediction-collapse indicators (pooled, one row per arm)
                    ss = list(seeds_of(ds, r, model, sm, "last").values()); so = list(seeds_of(ds, r, model, "off", "last").values())
                    def pooled(ks):
                        m = [metrics_of(CC[k], CC[k].tot()) for k in ks]
                        return dict(alarm=np.mean([x[("alarm", "__ALL__")][0] for x in m]), recall=np.mean([x[("recall", "__ALL__")][0] for x in m]), fpr=np.mean([x[("fpr", "__ALL__")][0] for x in m]),
                                    prev=np.mean([x[("prev", "__ALL__")][0] for x in m]), p1_mean=np.mean([META[k]["p1_mean"] for k in ks]), p1_sd=np.mean([META[k]["p1_sd"] for k in ks]),
                                    p1_hi=np.mean([META[k]["p1_hi"] for k in ks]), p1_lo=np.mean([META[k]["p1_lo"] for k in ks]))
                    a, b = pooled(ss), pooled(so)
                    rows.append(dict(dataset=ds, rung=r, model=model, smote=sm, family="__DIAGNOSTIC__", metric="collapse_check", test_attack_prevalence=a["prev"], alarm_rate_smote=a["alarm"], alarm_rate_off=b["alarm"],
                                     attack_recall_smote=a["recall"], attack_recall_off=b["recall"], fpr_smote=a["fpr"], fpr_off=b["fpr"], p1_mean_smote=a["p1_mean"], p1_mean_off=b["p1_mean"], p1_sd_smote=a["p1_sd"], p1_sd_off=b["p1_sd"],
                                     frac_p1_lt_0p01_smote=a["p1_lo"], frac_p1_lt_0p01_off=b["p1_lo"], frac_p1_gt_0p99_smote=a["p1_hi"], frac_p1_gt_0p99_off=b["p1_hi"],
                                     recall_collapse_flag=bool(b["recall"] > 0 and a["recall"] < 0.5 * b["recall"]), n_seeds=min(len(ss), len(so))))
    T = pd.DataFrame(rows); T.to_csv(TABLES / "c2_smote_family_effect.csv", index=False); return T
say("C2 smote_family_effect"); C2F = smote_family_effect()
def window_arm():
    d = C2F[(C2F.family == "__ALL__") & (C2F.metric == "f1") & (C2F.smote == "window")] if len(C2F) else C2F
    T = d.rename(columns={"level_smote": "macro_f1_window_smote", "level_off": "macro_f1_off", "diff": "diff_window_minus_off"}).drop(columns=["family", "metric", "mean_n_windows"], errors="ignore")
    T = T.dropna(axis=1, how="all"); T["source"] = "saved FULL window-SMOTE arm (CNN-LSTM, cic17 and unsw, R0 and R2); no new GPU arm"; T.to_csv(TABLES / "c2_window_smote_arm.csv", index=False); return T
C2W = window_arm()

# ------------------------------------------------------------------ C3: rank flip and variance decomposition
C3_RUNGS = ["R0", "R1_k1", "R1_k100", "R2"]; C3_MODELS = ["cnn_lstm", "lgbm_flow"]
def macro_cells():
    rows = []
    for k in sorted(have):
        ds, r, a, sm, rule, s = k
        if sm == "off" and r in C3_RUNGS and a in C3_MODELS: rows.append(dict(dataset=ds, rung=r, model=a, rule=rule, seed=s, macro_f1=float(metrics_of(CC[k], CC[k].tot())[("f1", "__ALL__")][0])))
    return pd.DataFrame(rows)
def ktau(x, y):
    if len(x) < 2 or np.ptp(x) == 0 or np.ptp(y) == 0: return np.nan
    return float(st.kendalltau(x, y).correlation)
def rank_flip():
    M = macro_cells(); rows = []; rng = np.random.default_rng(20261120)
    seeds = sorted(M.seed.unique()) if len(M) else []; sidx = {s_: i for i, s_ in enumerate(seeds)}
    arr = {}
    for (d, r, m, ru), g in M.groupby(["dataset", "rung", "model", "rule"]):
        a = np.full(len(seeds), np.nan)
        for sd_, v in zip(g.seed, g.macro_f1): a[sidx[sd_]] = v
        arr[(d, r, m, ru)] = a
    draws = [rng.choice(len(seeds), len(seeds)) for _ in range(NB_SEED)]
    def boot_ci(fn):
        v = []
        for idx in draws: v.append(fn({k: np.nanmean(a[idx]) for k, a in arr.items()}))
        v = np.array(v, float); return (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))) if np.isfinite(v).any() else (np.nan, np.nan)
    mean_all = M.groupby(["dataset", "rung", "model", "rule"]).macro_f1.mean()
    for ds in DS:
        for model in C3_MODELS:                                                    # (a) ordering of the ladder rungs, last vs any
            def fn(mm, ds=ds, model=model):
                x = [mm.get((ds, r, model, "last"), np.nan) for r in C3_RUNGS]; y = [mm.get((ds, r, model, "any"), np.nan) for r in C3_RUNGS]
                return ktau(np.array(x), np.array(y)) if not (np.isnan(x).any() or np.isnan(y).any()) else np.nan
            lo, hi = boot_ci(fn); x = [mean_all.get((ds, r, model, "last"), np.nan) for r in C3_RUNGS]; y = [mean_all.get((ds, r, model, "any"), np.nan) for r in C3_RUNGS]
            ordr = lambda v: " > ".join(r for _, r in sorted(zip(v, C3_RUNGS), reverse=True)) if not np.isnan(v).any() else "n/a"
            rows.append(dict(kind="rung_order", dataset=ds, model=model, rung="|".join(C3_RUNGS), n_items=len(C3_RUNGS), tau=fn(mean_all), tau_ci_lo=lo, tau_ci_hi=hi, order_last=ordr(x), order_any=ordr(y), same_order=ordr(x) == ordr(y)))
        for r in C3_RUNGS:                                                         # (b) model ranking per rung, last vs any (two models: tau degenerate, so the sign of the difference is reported)
            def dm(mm, rule, ds=ds, r=r): return mm.get((ds, r, "cnn_lstm", rule), np.nan) - mm.get((ds, r, "lgbm_flow", rule), np.nan)
            lo_l, hi_l = boot_ci(lambda mm: dm(mm, "last")); lo_a, hi_a = boot_ci(lambda mm: dm(mm, "any"))
            dl, da = dm(mean_all, "last"), dm(mean_all, "any")
            rows.append(dict(kind="model_order", dataset=ds, model="cnn_lstm - lgbm_flow", rung=r, n_items=2, tau=np.nan, diff_last=dl, diff_last_ci_lo=lo_l, diff_last_ci_hi=hi_l, diff_any=da, diff_any_ci_lo=lo_a, diff_any_ci_hi=hi_a,
                             order_flip=bool(np.sign(dl) != np.sign(da)), flip_ci_excludes_zero_both=bool(lo_l * hi_l > 0 and lo_a * hi_a > 0 and np.sign(dl) != np.sign(da))))
    for scope in DS + ["ALL"]:                                                      # (c) ordering of all (model, rung) cells, last vs any
        dss = DS if scope == "ALL" else [scope]; cells = [(d, r, m) for d in dss for r in C3_RUNGS for m in C3_MODELS]
        def fn(mm, cells=cells):
            x = np.array([mm.get((d, r, m, "last"), np.nan) for d, r, m in cells]); y = np.array([mm.get((d, r, m, "any"), np.nan) for d, r, m in cells]); ok = ~(np.isnan(x) | np.isnan(y)); return ktau(x[ok], y[ok])
        lo, hi = boot_ci(fn); rows.append(dict(kind="cell_order", dataset=scope, model="both", rung="|".join(C3_RUNGS), n_items=len(cells), tau=fn(mean_all), tau_ci_lo=lo, tau_ci_hi=hi))
    T = pd.DataFrame(rows); T.to_csv(TABLES / "c3_rank_flip.csv", index=False); return T, M
def variance_decomposition(M):
    F = ["rule", "dataset", "model", "rung"]; y = M.macro_f1.to_numpy(float); grand = y.mean(); tot = float(((y - grand) ** 2).sum()); rows = []
    bal = M.groupby(F).size().nunique() == 1 and len(M.groupby(F)) == 2 * 3 * 2 * 4
    mean_cache = {(): np.full(len(M), grand)}
    def mean_of(S):
        if S not in mean_cache: mean_cache[S] = M.groupby(list(S)).macro_f1.transform("mean").to_numpy(float)
        return mean_cache[S]
    ss_sum = 0.0
    for r in range(1, len(F) + 1):
        for S in itertools.combinations(F, r):
            eff = np.zeros(len(M))
            for t in range(0, len(S) + 1):
                for T in itertools.combinations(S, t): eff += (-1) ** (len(S) - t) * mean_of(T)
            ss = float((eff ** 2).sum()); ss_sum += ss; rows.append(dict(term=" x ".join(S), ss=ss, share=ss / tot if tot > 0 else np.nan, involves_rule="rule" in S))
    resid = float(((y - mean_of(tuple(F))) ** 2).sum()); rows.append(dict(term="seed residual", ss=resid, share=resid / tot if tot > 0 else np.nan, involves_rule=False))
    D = pd.DataFrame(rows); D["design_balanced"] = bool(bal); D["ss_total"] = tot; D["ss_check_sum_minus_total"] = ss_sum + resid - tot
    D.to_csv(TABLES / "c3_variance.csv", index=False); return D
say("C3 rank_flip"); C3, MCELLS = rank_flip(); C3V = variance_decomposition(MCELLS)

# ------------------------------------------------------------------ integrity: sidecar cross-check (recomputed macro-F1 vs the FULL run's own value) and dedupe assertions
inv = pd.DataFrame([dict(dataset=k[0], rung=k[1], model=k[2], smote=k[3], rule=k[4], seed=k[5], n_windows=META[k]["n"], n_nonfinite_p1=META[k]["n_nonfinite"], n_dup_win_end=META[k]["n_dup_win_end"]) for k in sorted(have)])
inv_g = inv.groupby(["dataset", "rung", "model", "smote", "rule"]).agg(n_seeds_found=("seed", "nunique"), seeds=("seed", lambda s: ",".join(map(str, sorted(s)))), total_windows=("n_windows", "sum")).reset_index()
exp_g = pd.DataFrame(sorted(EXPECTED), columns=["dataset", "rung", "model", "smote", "rule", "seed"]).groupby(["dataset", "rung", "model", "smote", "rule"]).size().rename("n_seeds_expected").reset_index()
inv_g = exp_g.merge(inv_g, how="outer", on=["dataset", "rung", "model", "smote", "rule"]).fillna({"n_seeds_found": 0, "n_seeds_expected": 0}); inv_g.to_csv(TABLES / "integrity_inventory.csv", index=False)
dif = []
for k in sorted(have):
    js = PRED / (tag_of(k) + ".json")
    if js.exists():
        try:
            r = json.loads(js.read_text()); mine = float(metrics_of(CC[k], CC[k].tot())[("f1", "__ALL__")][0])
            if r.get("macro_f1") is not None and np.isfinite(r["macro_f1"]) and not r.get("nonfinite_preds", False): dif.append(abs(mine - float(r["macro_f1"])))
        except Exception: pass
max_dif = max(dif) if dif else np.nan
n_dup_rows = int(inv.n_dup_win_end.sum()) if len(inv) else 0
assert len(dup_tags) == 0, f"duplicate prediction files for the same experiment key: {dup_tags[:3]}"      # dedupe assertion (experiment keys)

# ------------------------------------------------------------------ REMEDIAL_AUDIT.md
def md(df, n=60, nd=4):
    if df is None or len(df) == 0: return "_none_"
    try: return df.head(n).round(nd).to_markdown(index=False)
    except Exception: return "```\n" + df.head(n).round(nd).to_string(index=False) + "\n```"
try: import tabulate  # noqa
except Exception: os.system(f"{sys.executable} -m pip -q install tabulate")
GC_TEXT = ("GATE_CHANGELOG (P17, disclosed post-look note, 20 Nov 2026): Analyses C1 (per-family decomposition of the overlap effect, with a check on corrected labels), C2 (synthetic-window fraction of the SMOTE arms and a family-level look at the "
           "CIC-IDS2017 SMOTE effect) and C3 (rank correlation and variance decomposition of the window-label-rule effect on the ladder) were specified AFTER the FULL_PAPER_RUN p17-v2.4 results (job_123, RESULTS_AUDIT of 18 Nov 2026) had been seen. They read "
           "only the saved FULL predictions (no retraining, no raw data). They are EXPLORATORY: no pre-declared hypothesis, gate, margin, seed or verdict was changed, and no multiplicity adjustment is applied. Source of the recomputed numbers: "
           f"{MODEL_VERSION}, tables in project_outputs/remedial/tables/.")
(OUT / "GATE_CHANGELOG_ENTRY_remedial.md").write_text(GC_TEXT + "\n", encoding="utf-8")
def kill_check():
    if not len(C1): return "no C1 rows"
    d = C1[(C1.rung == "R1_k1") & (C1.metric == "f1") & (C1.family != "__ALL__") & (C1.model.isin(["cnn_lstm", "lgbm_flow"]))]
    g = d.groupby(["dataset", "model", "rule"]).agg(n_families=("family", "size"), max_abs_point=("diff", lambda s: float(np.nanmax(np.abs(s)))), all_ci_inside_pm0p02=("ci_inside_pm0p02", "all"), n_ci_outside=("ci_inside_pm0p02", lambda s: int((~s).sum()))).reset_index()
    g["kill_criterion_met_all_points_inside_pm0p02"] = g.max_abs_point < 0.02; return g
KC = kill_check()
req = ["tables/c1_family_overlap.csv", "figures/c1_family_overlap.png", "tables/c1_cic17c_label_diff.csv", "tables/c2_synthetic_window_fraction.csv", "tables/c2_smote_family_effect.csv", "tables/c2_window_smote_arm.csv",
       "tables/c3_rank_flip.csv", "tables/c3_variance.csv", "tables/integrity_inventory.csv", "GATE_CHANGELOG_ENTRY_remedial.md", f"checkpoints/{CACHE_MARK.name}"]
lines = [f"# REMEDIAL_AUDIT - P17 C1 + C2 + C3 ({MODEL_VERSION})", "", f"Run: {time.ctime()} | recorded P17_MODE {RUN_MODE} | account per job spec ACCOUNT_REMOVED | local dummy: {LOCAL}",
         "**Status: EXPLORATORY, post-look. CPU only, saved FULL predictions only (source run p17-v2.4, FULL_PAPER_RUN). No gate, hypothesis, margin or verdict changed; FULL outputs untouched.**", "",
         "## 0. Integrity", f"- FULL prediction files found: {len(have)} of {len(EXPECTED)} expected (profile grid of p17-v2.4: ladder 9 rungs x 2 models, secondary models on R0/R1_k1/R2, label-rule arm, SMOTE off/flow/window, R2FS block sweep; 5 seeds, 3 datasets)",
         f"- Missing predictions: {len(missing_pred)}" + (" -> " + ", ".join(tag_of(k) for k in missing_pred[:20]) if missing_pred else ""), f"- Extra FULL-tagged files outside the grid: {len(extra_pred)}; unparsed FULL-tagged names: {len(unparsed)}",
         f"- Sidecar json missing: {len(sidecar_missing)}", f"- Dedupe assertion: no experiment key has more than one file (passed); duplicated win_end rows inside files: {n_dup_rows}; non-finite p1 dropped: {int(inv.n_nonfinite_p1.sum()) if len(inv) else 0}",
         f"- Recomputed macro-F1 vs the FULL run's own sidecar value, max absolute difference: {max_dif:.2e} over {len(dif)} files (non-finite-flagged files excluded)", "",
         "Inventory by cell (dataset, rung, model, SMOTE arm, label rule), seeds found / expected:", md(inv_g.assign(complete=inv_g.n_seeds_found == inv_g.n_seeds_expected).groupby(["dataset", "smote", "rule"]).agg(cells=("rung", "size"), cells_complete=("complete", "sum")).reset_index()), "",
         "## C1. Per-family overlap effect (exploratory)", "Per-family F1 is the binary F1 of the family's windows (positives) against the benign windows of the same file (negatives), threshold 0.5, family = family of the window's last flow. Difference = F1(R1_k rung) - F1(R2), paired by seed, mean over seeds; "
         "95% CI = percentile of a time-block bootstrap (1-hour blocks of test time, each file's own blocks resampled, mean over seeds per replicate). R1 and R2 test sets differ in family mix (R2 is time-blocked), so a per-family difference mixes overlap with a changed test sample. `__ALL__` is the pooled macro-F1.",
         "Kill criterion from the redesign (all per-family effects inside +/-0.02), R1_k1 vs R2, F1:", md(KC), "",
         "Largest per-family differences, CNN-LSTM, last-flow rule, R1_k1 vs R2 (F1):", md(C1[(C1.model == "cnn_lstm") & (C1.rule == "last") & (C1.rung == "R1_k1") & (C1.metric == "f1")].sort_values("diff", key=lambda s: -s.abs()).head(25) if len(C1) else C1), "",
         "cic17c check and label-correction diff (c1_cic17c_label_diff.csv), first rows:", md(C1C, 30), "",
         "## C2. SMOTE window audit (exploratory)", "Synthetic-window fraction = share of training windows containing at least one synthetic flow (read from the FULL sidecar json). Dataset means:", md(C2A[C2A.level == "dataset_mean"] if len(C2A) else C2A), "",
         "CIC-IDS2017 / UNSW SMOTE effect by arm, pooled (macro-F1 difference vs SMOTE off, paired by seed) and collapse diagnostics:", md(C2F[(C2F.family == "__ALL__") & (C2F.metric == "f1")] if len(C2F) else C2F), "", md(C2F[C2F.family == "__DIAGNOSTIC__"] if len(C2F) else C2F, 40, 3), "",
         "Window-level SMOTE arm: already present in the FULL run for CNN-LSTM (cic17 and unsw, R0 and R2); summarised in c2_window_smote_arm.csv. No new GPU arm was built.", md(C2W), "",
         "## C3. Rank flip across window-label rules (exploratory)", "Rung ordering = ordering of {R0, R1_k1, R1_k100, R2} by seed-mean macro-F1 under last-flow vs any-attack (the only rungs with both rules); tau is Kendall tau-b with a seed bootstrap CI (seeds resampled with replacement, same seeds in both rules). "
         "With two models, a model ranking has only two states, so it is reported as the sign of CNN-LSTM minus LightGBM per rung and rule; `cell_order` is the tau over all (model, rung) cells.", md(C3, 60, 3), "",
         "Variance decomposition of seed-level macro-F1 over rule, dataset, model, rung (balanced fixed-effects sum of squares; share of total):", md(C3V.sort_values("share", ascending=False), 20, 4), "",
         "## GATE_CHANGELOG entry (disclosed post-look note)", GC_TEXT, "", "## Required outputs", ""]
for f in req: lines.append(f"- {f}: {'present' if (OUT / f).exists() else 'MISSING'}")
miss = [f for f in req if not (OUT / f).exists()]
lines += ["", "missing outputs: " + (", ".join(miss) if miss else "none")]
(OUT / "REMEDIAL_AUDIT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
if not (OUT / "REMEDIAL_AUDIT.md").exists(): miss.append("REMEDIAL_AUDIT.md")
say(f"done in {(time.time() - T0) / 60:.1f} min | predictions missing {len(missing_pred)}")
print("missing outputs:", ", ".join(miss) if miss else "none")
