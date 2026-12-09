# P17 REMEDIAL C4 (CPU only, analysis of SAVED FULL predictions; no raw dataset, no training, no GPU).  Version p17-remedial-C4-v1.0 (new file; P17_remedial_C123.py and P17_pipeline.py are not modified).
# EXPLORATORY and post-look: specified on 20 Nov 2026 AFTER the FULL results (p17-v2.4, job_123), the remedial C1-C3 results (job_135) and a simulated review round were seen. No pre-declared gate, threshold, hypothesis,
# margin, seed or verdict is changed; no multiplicity adjustment is applied; every table is descriptive.
# Reads (read-only)  MI10_P17/project_outputs/predictions/{ds}_{rung}_{model}_{smote}_{rule}_s{seed}_FULL_PAPER_RUN_p17-v2.4.{parquet,json}
# Writes ONLY to      MI10_P17/project_outputs/remedial_C4/   (tables/, figures/, checkpoints/, REMEDIAL_AUDIT_C4.md, GATE_CHANGELOG_ENTRY_C4.md). FULL outputs and project_outputs/remedial are never written.
# Runner contract (lesson R26): the runner exports the job mode as P17_MODE (REMEDIAL_C4) and P17_IN_COLAB=1. This script only RECORDS P17_MODE; it never uses it, or any other inherited variable, to select a profile. It has no profiles.
# Analyses (answers to simulated-review comments A1, A5, A6, B2 (partly), B3, B4, B6 of claude/P17-external-review-round-20nov.md):
#   C4a per-family attack recall and alarm rate, flow-level SMOTE arm versus SMOTE off (and window-level SMOTE), with lost-family diagnosis        (B2)
#   C4b seed-level paired contrasts inside the R1 family and against R2, with 90% and 95% t intervals and TOST p at margins 0.02 and 0.01; H1-type fit on the R1_k rungs only  (A1)
#   C4c prevalence-standardised macro-F1 and balanced accuracy; the C3 variance decomposition and rung-order tau recomputed on them              (A5, B6)
#   C4d LightGBM collapse check on every LightGBM file: alarm rate, recall, AUC, p1 range (threshold problem versus training failure)          (A6)
#   C4e cic17c coverage: family windows and occupied one-hour blocks per file, block occupancy for all files, label-correction family differences, per-family F1 by model at R2  (B3, A3)
#   C4f accuracy of CNN-LSTM and LightGBM per ladder cell from the saved predictions (replaces the derived approximation of B4)
import os, sys, time, json, re, zlib, itertools, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

MODEL_VERSION = "p17-remedial-C4-v1.0"
SRC_TAG = "FULL_PAPER_RUN_p17-v2.4"
RUN_MODE = os.environ.get("P17_MODE", "REMEDIAL_C4")                  # recorded only
LOCAL = os.environ.get("P17_REMEDIAL_LOCAL_DUMMY") == "1"
T0 = time.time()
def say(m): print(f"[{time.time() - T0:6.0f}s] {m}", flush=True)
if LOCAL: ROOT = Path(os.environ["P17_REMEDIAL_ROOT"])
else:
    if not os.path.exists("/content/drive/MyDrive"):
        from google.colab import drive; drive.mount("/content/drive")
    ROOT = Path("/content/drive/MyDrive/MI10_P17")
PRED = ROOT / "project_outputs" / "predictions"
OUT = ROOT / "project_outputs" / "remedial_C4"
assert OUT.name == "remedial_C4" and OUT.parent.name == "project_outputs"      # guard: never write anywhere else
TABLES, FIGS, CK = OUT / "tables", OUT / "figures", OUT / "checkpoints"
for d in (TABLES, FIGS, CK): d.mkdir(parents=True, exist_ok=True)
NB = int(os.environ.get("P17_REM_NBOOT", "200" if LOCAL else "1000"))
BLOCK_S = 3600; ALPHA = 0.05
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

# ------------------------------------------------------------------ per-file summary cache (counts by one-hour block and family key, plus confusion counts, AUC and p1 range)
CACHE_MARK = CK / f"CACHE_{MODEL_VERSION}.DONE"
def atomic_write(path, writer):
    tmp = path.with_name(path.name + ".tmp"); writer(tmp); os.replace(tmp, path)
def auc_of(y, p):
    if len(np.unique(y)) < 2: return np.nan
    r = st.rankdata(p); n1 = int(y.sum()); n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
def summarize(path):
    """One prediction file -> (meta, agg). agg rows: (block, key, n, npred); key = attack family | '__benign__' | '__tail__' (attack window whose last flow is benign, rule 'any')."""
    q = pd.read_parquet(path, columns=["win_end", "y", "p1", "fam", "t"])
    p = q.p1.to_numpy(float); fin = np.isfinite(p); n_nonfin = int((~fin).sum()); n_dup = int(q.win_end.duplicated().sum())
    q = q[fin].copy(); p = p[fin]; q["pred"] = (p >= 0.5).astype(int); y = q.y.to_numpy(int)
    benign_fams = set(q.fam[y == 0].unique())
    key = np.where(y == 0, "__benign__", np.where(q.fam.isin(benign_fams), "__tail__", q.fam.astype(str)))
    blk = np.floor(q.t.to_numpy(float) / BLOCK_S).astype(np.int64)
    agg = pd.DataFrame({"block": blk, "key": key, "pred": q.pred.to_numpy(), "one": 1}).groupby(["block", "key"]).agg(n=("one", "sum"), npred=("pred", "sum")).reset_index()
    pr = q.pred.to_numpy()
    meta = dict(n=int(len(q)), n_nonfinite=n_nonfin, n_dup_win_end=n_dup, p1_mean=float(p.mean()), p1_sd=float(p.std()), p1_max=float(p.max()) if len(p) else np.nan,
                p1_q99_attack=float(np.quantile(p[y == 1], 0.99)) if (y == 1).any() else np.nan, p1_hi=float((p > 0.99).mean()), p1_lo=float((p < 0.01).mean()), auc=auc_of(y, p),
                tp=int(((pr == 1) & (y == 1)).sum()), fp=int(((pr == 1) & (y == 0)).sum()), fn=int(((pr == 0) & (y == 1)).sum()), tn=int(((pr == 0) & (y == 0)).sum()),
                n_blocks_occupied=int(len(np.unique(blk))), n_t_min=float(q.t.min()) if len(q) else np.nan, n_t_max=float(q.t.max()) if len(q) else np.nan)
    return meta, agg
def load_or_make(k, f):
    stem = CK / f"sum_{tag_of(k)}_{MODEL_VERSION}"; pq, js = stem.with_suffix(".parquet"), stem.with_suffix(".json")
    if pq.exists() and js.exists():
        try: return json.loads(js.read_text()), pd.read_parquet(pq)
        except Exception: pass
    meta, agg = summarize(f)
    atomic_write(pq, lambda t: agg.to_parquet(t, index=False)); atomic_write(js, lambda t: t.write_text(json.dumps(meta)))
    return meta, agg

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
assert len(dup_tags) == 0, f"duplicate prediction files for the same experiment key: {dup_tags[:3]}"
SIDE = {}                                                       # FULL sidecar json (read-only): macro_f1, pr_auc, shared_flow_frac, median_gap_s, synth_window_frac, ...
for k in have:
    js = PRED / (tag_of(k) + ".json")
    if js.exists():
        try: SIDE[k] = json.loads(js.read_text())
        except Exception: pass
COUNTS = {}; META = {}; done = 0
for k in sorted(have):
    META[k], COUNTS[k] = load_or_make(k, files[k]); done += 1
    if done % 100 == 0: say(f"summarised {done}/{len(have)}")
atomic_write(CACHE_MARK, lambda t: t.write_text(f"{MODEL_VERSION} {time.ctime()} files={len(have)}\n"))
say("input cache complete (marker written)")

class Cnt:
    def __init__(s, agg):
        s.blocks = np.sort(agg.block.unique()); s.keys = sorted(agg.key.unique()); bi = {b: i for i, b in enumerate(s.blocks)}; ki = {k: i for i, k in enumerate(s.keys)}
        s.N = np.zeros((len(s.blocks), len(s.keys))); s.P = np.zeros_like(s.N)
        for b, kk, n, p in zip(agg.block, agg.key, agg.n, agg.npred): s.N[bi[b], ki[kk]] = n; s.P[bi[b], ki[kk]] = p
    def draw(s, rng, B): return rng.multinomial(len(s.blocks), np.full(len(s.blocks), 1 / len(s.blocks)), size=B).astype(float) @ np.hstack([s.N, s.P])
    def tot(s): return np.hstack([s.N, s.P]).sum(0, keepdims=True)
CC = {k: Cnt(a) for k, a in COUNTS.items()}
def f1v(tp, fp, fn): d = 2 * tp + fp + fn; return np.where(d > 0, 2 * tp / np.where(d > 0, d, 1), 0.0)
def conf_of(c, T):
    """T: (R, 2K) totals [N | P]; returns dict of arrays: TP, FP, FN, TN, n, nb, natk and per-key arrays."""
    K = len(c.keys); N, P = T[:, :K], T[:, K:]; kb = c.keys.index("__benign__") if "__benign__" in c.keys else None
    nb = N[:, kb] if kb is not None else 0 * N[:, 0]; fp = P[:, kb] if kb is not None else 0 * N[:, 0]
    atk = [i for i, kk in enumerate(c.keys) if kk != "__benign__"]; TP = P[:, atk].sum(1); NA = N[:, atk].sum(1)
    return dict(N=N, P=P, atk=atk, nb=nb, fp=fp, TP=TP, FN=NA - TP, TN=nb - fp, NA=NA)
def macro_f1(cf): return 0.5 * (f1v(cf["TP"], cf["fp"], cf["FN"]) + f1v(cf["TN"], cf["FN"], cf["fp"]))
def tpr_fpr(cf): return np.where(cf["NA"] > 0, cf["TP"] / np.maximum(cf["NA"], 1), np.nan), np.where(cf["nb"] > 0, cf["fp"] / np.maximum(cf["nb"], 1), np.nan)
def std_f1(tpr, fpr, pi):
    fa = 2 * pi * tpr / np.maximum(2 * pi * tpr + pi * (1 - tpr) + (1 - pi) * fpr, 1e-12)
    fb = 2 * (1 - pi) * (1 - fpr) / np.maximum(2 * (1 - pi) * (1 - fpr) + (1 - pi) * fpr + pi * (1 - tpr), 1e-12)
    return 0.5 * (fa + fb)
def seeds_of(ds, rung, model, smote, rule): return {k[5]: k for k in have if k[:5] == (ds, rung, model, smote, rule)}
def ci_t(d, level):
    d = np.asarray(d, float); d = d[np.isfinite(d)]; n = len(d)
    if n < 2: return (np.nan, np.nan)
    m = d.mean(); se = d.std(ddof=1) / np.sqrt(n); h = st.t.ppf(0.5 + level / 2, n - 1) * se; return (float(m - h), float(m + h))
def tost_p(d, margin):
    d = np.asarray(d, float); d = d[np.isfinite(d)]; n = len(d)
    if n < 2: return np.nan
    m = d.mean(); se = max(d.std(ddof=1) / np.sqrt(n), 1e-12)
    return float(max(1 - st.t.cdf((m + margin) / se, n - 1), st.t.cdf((m - margin) / se, n - 1)))
def per_file_macro(k): return float(macro_f1(conf_of(CC[k], CC[k].tot()))[0])

# ------------------------------------------------------------------ C4a per-family recall, flow versus off (and window versus off)
def c4a():
    rows, prow, srow = [], [], []
    for ds in ("cic17", "unsw"):
        for r in ("R0", "R2"):
            for model in ("cnn_lstm", "lgbm_flow"):
                So, Sf = seeds_of(ds, r, model, "off", "last"), seeds_of(ds, r, model, "flow", "last"); Sw = seeds_of(ds, r, model, "window", "last") if model == "cnn_lstm" else {}
                common = sorted(set(So) & set(Sf))
                if not common: continue
                rng = np.random.default_rng(zlib.crc32(f"c4a|{ds}|{r}|{model}".encode()))
                boots = {}; fam_all = set()
                for s in common:
                    co, cf_ = CC[So[s]], CC[Sf[s]]; a, b = conf_of(co, co.tot()), conf_of(cf_, cf_.tot())
                    da, db = conf_of(co, co.draw(rng, NB)), conf_of(cf_, cf_.draw(rng, NB))
                    fams = sorted(set(co.keys) | set(cf_.keys)); fams = [f for f in fams if f != "__benign__"]
                    for f in fams:
                        def rec(c, cfx, tot=True):
                            if f not in c.keys: return None
                            i = c.keys.index(f); return cfx["P"][:, i] / np.maximum(cfx["N"][:, i], 1), cfx["N"][:, i]
                        ro, rf = rec(co, a), rec(cf_, b)
                        if ro is None or rf is None: continue
                        rows.append(dict(dataset=ds, rung=r, model=model, seed=s, family=f, n_windows_off=float(ro[1][0]), n_windows_flow=float(rf[1][0]), recall_off=float(ro[0][0]), recall_flow=float(rf[0][0]),
                                         recall_window=np.nan))
                        bo, bf = rec(co, da), rec(cf_, db); boots.setdefault(f, []).append(bf[0] - bo[0])
                        fam_all.add(f)
                    # window arm
                    if s in Sw:
                        cw = CC[Sw[s]]; w = conf_of(cw, cw.tot())
                        for row in rows[-len(fams):]:
                            if row["seed"] == s and row["dataset"] == ds and row["rung"] == r and row["model"] == model and row["family"] in cw.keys:
                                i = cw.keys.index(row["family"]); row["recall_window"] = float(w["P"][0, i] / max(w["N"][0, i], 1))
                    # per-seed summary: lost families and pooled recall inside versus outside them
                    tl = [row for row in rows if row["seed"] == s and row["dataset"] == ds and row["rung"] == r and row["model"] == model]
                    lost = [x for x in tl if x["recall_flow"] < 0.05 and x["recall_off"] >= 0.5]; nA = sum(x["n_windows_off"] for x in tl)
                    deficit = sum(x["n_windows_off"] * (x["recall_off"] - x["recall_flow"]) for x in tl); deficit_lost = sum(x["n_windows_off"] * (x["recall_off"] - x["recall_flow"]) for x in lost)
                    kept = [x for x in tl if x not in lost]; kn = sum(x["n_windows_off"] for x in kept)
                    srow.append(dict(dataset=ds, rung=r, model=model, seed=s, n_attack_families=len(tl), n_lost_families=len(lost), lost_families=";".join(x["family"] for x in lost),
                                     share_attack_windows_in_lost=sum(x["n_windows_off"] for x in lost) / nA if nA else np.nan, pooled_recall_off=float(a["TP"][0] / max(a["NA"][0], 1)), pooled_recall_flow=float(b["TP"][0] / max(b["NA"][0], 1)),
                                     recall_off_kept=sum(x["n_windows_off"] * x["recall_off"] for x in kept) / kn if kn else np.nan, recall_flow_kept=sum(x["n_windows_off"] * x["recall_flow"] for x in kept) / kn if kn else np.nan,
                                     share_of_recall_deficit_from_lost=deficit_lost / deficit if deficit > 0 else np.nan, alarm_off=float((a["TP"][0] + a["fp"][0]) / max(a["N"][0].sum(), 1)),
                                     alarm_flow=float((b["TP"][0] + b["fp"][0]) / max(b["N"][0].sum(), 1)), fpr_off=float(a["fp"][0] / max(a["nb"][0], 1)), fpr_flow=float(b["fp"][0] / max(b["nb"][0], 1))))
                for f, lst in boots.items():
                    sub = [x for x in rows if x["dataset"] == ds and x["rung"] == r and x["model"] == model and x["family"] == f]
                    est = float(np.mean([x["recall_flow"] - x["recall_off"] for x in sub])); bs = np.nanmean(np.vstack(lst), 0)
                    prow.append(dict(dataset=ds, rung=r, model=model, family=f, n_seeds=len(sub), mean_n_windows=float(np.mean([x["n_windows_off"] for x in sub])), recall_off=float(np.mean([x["recall_off"] for x in sub])),
                                     recall_flow=float(np.mean([x["recall_flow"] for x in sub])), diff_flow_minus_off=est, ci_lo=float(np.nanpercentile(bs, 2.5)), ci_hi=float(np.nanpercentile(bs, 97.5)),
                                     seeds_family_lost=int(sum(1 for x in sub if x["recall_flow"] < 0.05 and x["recall_off"] >= 0.5))))
    A, B, S = pd.DataFrame(rows), pd.DataFrame(prow), pd.DataFrame(srow)
    A.to_csv(TABLES / "c4a_family_recall_by_seed.csv", index=False); B.to_csv(TABLES / "c4a_family_recall_paired.csv", index=False); S.to_csv(TABLES / "c4a_lost_family_summary.csv", index=False)
    return A, B, S
say("C4a per-family recall"); C4A, C4A_P, C4A_S = c4a()

# ------------------------------------------------------------------ C4b seed-level contrasts inside R1 and against R2; H1-type fit on R1_k rungs only
def c4b():
    rows = []
    cons = [("R1_k1", "R1_k1000"), ("R1_k1", "R1_k100"), ("R1_k1", "R1_k20"), ("R1_k1", "R1_k5"), ("R0", "R1_k1"), ("R0g", "R0"), ("R1_k1", "R2"), ("R1_k1000", "R2"), ("R0", "R2"), ("R0", "R1_k1000")]
    for ds in DS:
        for model in ("cnn_lstm", "lgbm_flow"):
            for a, b in cons:
                Sa, Sb = seeds_of(ds, a, model, "off", "last"), seeds_of(ds, b, model, "off", "last"); cm = sorted(set(Sa) & set(Sb))
                if len(cm) < 2: continue
                d = np.array([per_file_macro(Sa[s]) - per_file_macro(Sb[s]) for s in cm]); lo95, hi95 = ci_t(d, 0.95); lo90, hi90 = ci_t(d, 0.90)
                rows.append(dict(dataset=ds, model=model, contrast=f"{a} minus {b}", n_seeds=len(cm), mean_diff=float(d.mean()), sd=float(d.std(ddof=1)), ci95_lo=lo95, ci95_hi=hi95, ci90_lo=lo90, ci90_hi=hi90,
                                 p_tost_pm0p02=tost_p(d, 0.02), p_tost_pm0p01=tost_p(d, 0.01), inside_pm0p02_90=bool(lo90 > -0.02 and hi90 < 0.02), inside_pm0p01_90=bool(lo90 > -0.01 and hi90 < 0.01),
                                 note="paired by seed index only: the two rungs use different random splits or chunks"))
    T = pd.DataFrame(rows); T.to_csv(TABLES / "c4b_seed_contrasts.csv", index=False)
    # H1-type fit restricted to the R1_k rungs (no R2): per-seed OLS slope of macro-F1 on measured shared-flow fraction, gain = slope x overlap(R1_k1), 90% t-CI over seeds, TOST at 0.02 and 0.01
    fr = []; r1 = ["R1_k1", "R1_k5", "R1_k20", "R1_k100", "R1_k1000"]
    for ds in DS:
        for model in ("cnn_lstm", "lgbm_flow"):
            for variant, rungs in (("R1_only", r1), ("R2_plus_R1 (as FULL H1)", ["R2"] + r1)):
                gains, xs, sl = [], [], []
                for s in SEEDS:
                    pts = []
                    for r in rungs:
                        k = (ds, r, model, "off", "last", s)
                        if k in have and k in SIDE and np.isfinite(SIDE[k].get("shared_flow_frac", np.nan)): pts.append((SIDE[k]["shared_flow_frac"], per_file_macro(k)))
                    if len(pts) >= 3 and len({p[0] for p in pts}) > 1:
                        x, y = np.array(pts).T; sl.append(np.polyfit(x, y, 1)[0])
                    k1 = (ds, "R1_k1", model, "off", "last", s)
                    if k1 in SIDE: xs.append(SIDE[k1].get("shared_flow_frac", np.nan))
                if len(sl) < 2: continue
                ov = float(np.nanmean(xs)) if xs else np.nan; g = np.array(sl) * ov; lo90, hi90 = ci_t(g, 0.90)
                fr.append(dict(dataset=ds, model=model, fit=variant, n_seeds=len(sl), mean_slope=float(np.mean(sl)), overlap_R1_k1=ov, predicted_gain=float(g.mean()), gain_ci90_lo=lo90, gain_ci90_hi=hi90,
                               p_tost_pm0p02=tost_p(g, 0.02), p_tost_pm0p01=tost_p(g, 0.01), equivalent_pm0p02=bool(lo90 > -0.02 and hi90 < 0.02), equivalent_pm0p01=bool(lo90 > -0.01 and hi90 < 0.01)))
    F = pd.DataFrame(fr); F.to_csv(TABLES / "c4b_h1_fit_variants.csv", index=False); return T, F
say("C4b seed-level contrasts"); C4B, C4B_F = c4b()

# ------------------------------------------------------------------ C4c prevalence-standardised metrics, variance decomposition and rung ordering recomputed
C3_RUNGS = ["R0", "R1_k1", "R1_k100", "R2"]; C3_MODELS = ["cnn_lstm", "lgbm_flow"]; PIS = (0.05, 0.10, 0.20, 0.30)
def cells():
    rows = []
    for k in sorted(have):
        ds, r, a, sm, rule, s = k
        if sm == "off" and r in C3_RUNGS and a in C3_MODELS:
            cf = conf_of(CC[k], CC[k].tot()); tpr, fpr = tpr_fpr(cf); row = dict(dataset=ds, rung=r, model=a, rule=rule, seed=s, macro_f1=float(macro_f1(cf)[0]), tpr=float(tpr[0]), fpr=float(fpr[0]),
                                                                                  prevalence=float(cf["NA"][0] / max(cf["NA"][0] + cf["nb"][0], 1)), balanced_accuracy=float(0.5 * (tpr[0] + 1 - fpr[0])))
            for pi in PIS: row[f"std_f1_p{int(pi * 100):02d}"] = float(std_f1(tpr, fpr, pi)[0])
            rows.append(row)
    return pd.DataFrame(rows)
def variance_decomposition(M, metric):
    F = ["rule", "dataset", "model", "rung"]; y = M[metric].to_numpy(float); grand = np.nanmean(y); tot = float(np.nansum((y - grand) ** 2)); rows = []
    cache = {(): np.full(len(M), grand)}
    def mean_of(S):
        if S not in cache: cache[S] = M.groupby(list(S))[metric].transform("mean").to_numpy(float)
        return cache[S]
    for r in range(1, len(F) + 1):
        for S in itertools.combinations(F, r):
            eff = np.zeros(len(M))
            for t in range(0, len(S) + 1):
                for T in itertools.combinations(S, t): eff += (-1) ** (len(S) - t) * mean_of(T)
            ss = float((eff ** 2).sum()); rows.append(dict(metric=metric, term=" x ".join(S), ss=ss, share=ss / tot if tot > 0 else np.nan, involves_rule="rule" in S))
    resid = float(((y - mean_of(tuple(F))) ** 2).sum()); rows.append(dict(metric=metric, term="seed residual", ss=resid, share=resid / tot if tot > 0 else np.nan, involves_rule=False))
    return pd.DataFrame(rows)
def ktau(x, y):
    if len(x) < 2 or np.ptp(x) == 0 or np.ptp(y) == 0: return np.nan
    return float(st.kendalltau(x, y).correlation)
def c4c():
    M = cells(); M.to_csv(TABLES / "c4c_cell_metrics.csv", index=False)
    full = M.groupby(["dataset", "model", "rule", "rung"]).size().unstack("rule")
    bal = len(M) == 240 and M.groupby(["rule", "dataset", "model", "rung"]).size().nunique() == 1
    V = pd.concat([variance_decomposition(M, m) for m in ("macro_f1", "std_f1_p10", "std_f1_p20", "balanced_accuracy")], ignore_index=True) if bal else pd.DataFrame()
    V.to_csv(TABLES / "c4c_variance_standardised.csv", index=False)
    summ = V.groupby("metric").apply(lambda g: pd.Series(dict(rule_share=g[g.involves_rule].share.sum(), seed_residual=g[g.term == "seed residual"].share.sum(), rung_alone=g[g.term == "rung"].share.sum()))).reset_index() if len(V) else pd.DataFrame()
    mean = M.groupby(["dataset", "rung", "model", "rule"]).agg(**{m: (m, "mean") for m in ("macro_f1", "std_f1_p10", "std_f1_p20", "balanced_accuracy", "prevalence")}).reset_index()
    rows = []
    for ds in DS:
        for model in C3_MODELS:
            for m in ("macro_f1", "std_f1_p10", "std_f1_p20", "balanced_accuracy"):
                x = [mean[(mean.dataset == ds) & (mean.rung == r) & (mean.model == model) & (mean.rule == "last")][m].mean() for r in C3_RUNGS]
                y = [mean[(mean.dataset == ds) & (mean.rung == r) & (mean.model == model) & (mean.rule == "any")][m].mean() for r in C3_RUNGS]
                o = lambda v: " > ".join(r for _, r in sorted(zip(v, C3_RUNGS), reverse=True)) if not np.isnan(v).any() else "n/a"
                rows.append(dict(dataset=ds, model=model, metric=m, tau_last_vs_any=ktau(np.array(x), np.array(y)), order_last=o(x), order_any=o(y), same_order=o(x) == o(y)))
        for r in C3_RUNGS:
            for m in ("macro_f1", "std_f1_p10", "balanced_accuracy"):
                g = lambda mod, rule: mean[(mean.dataset == ds) & (mean.rung == r) & (mean.model == mod) & (mean.rule == rule)][m].mean()
                rows.append(dict(dataset=ds, model="cnn_lstm minus lgbm_flow", metric=m, rung=r, diff_last=g("cnn_lstm", "last") - g("lgbm_flow", "last"), diff_any=g("cnn_lstm", "any") - g("lgbm_flow", "any")))
    Rk = pd.DataFrame(rows); Rk.to_csv(TABLES / "c4c_rank_standardised.csv", index=False); mean.to_csv(TABLES / "c4c_means.csv", index=False)
    return M, V, summ, Rk, bal
say("C4c prevalence-standardised"); C4C_M, C4C_V, C4C_S, C4C_R, C4C_BAL = c4c()

# ------------------------------------------------------------------ C4d LightGBM collapse check
def c4d():
    rows = []
    for k in sorted(have):
        if k[2] != "lgbm_flow": continue
        m, cf = META[k], conf_of(CC[k], CC[k].tot()); tpr, fpr = tpr_fpr(cf); n = float(cf["N"][0].sum()); alarm = float((cf["TP"][0] + cf["fp"][0]) / max(n, 1)); ba = float(0.5 * (tpr[0] + 1 - fpr[0]))
        rows.append(dict(dataset=k[0], rung=k[1], smote=k[3], rule=k[4], seed=k[5], n=int(n), attack_recall=float(tpr[0]), fpr=float(fpr[0]), alarm_rate=alarm, balanced_accuracy=ba, auc=m["auc"], p1_max=m["p1_max"], p1_q99_attack=m["p1_q99_attack"],
                         macro_f1=float(macro_f1(cf)[0]), benign_only=bool(alarm < 0.001), ba_le_0p51=bool(ba <= 0.51), collapsed_but_auc_ge_0p90=bool(ba <= 0.51 and m["auc"] >= 0.90), collapsed_and_auc_lt_0p60=bool(ba <= 0.51 and m["auc"] < 0.60)))
    T = pd.DataFrame(rows); T["group"] = np.where(T.rung.str.startswith("R2FSb"), "block sweep (R2FS)", np.where(T.smote != "off", "SMOTE arm", np.where(T.rule == "any", "label rule any", "ladder")))
    T.to_csv(TABLES / "c4d_lgbm_collapse_by_file.csv", index=False)
    G = T.groupby(["group", "dataset"]).agg(files=("seed", "size"), n_ba_le_0p51=("ba_le_0p51", "sum"), n_benign_only=("benign_only", "sum"), n_collapsed_auc_ge_0p90=("collapsed_but_auc_ge_0p90", "sum"),
                                              n_collapsed_auc_lt_0p60=("collapsed_and_auc_lt_0p60", "sum"), min_auc=("auc", "min"), median_auc=("auc", "median")).reset_index()
    G.to_csv(TABLES / "c4d_lgbm_collapse_summary.csv", index=False); return T, G
say("C4d lgbm collapse"); C4D, C4D_G = c4d()

# ------------------------------------------------------------------ C4e cic17c coverage, block occupancy, per-family F1 by model at R2
def c4e():
    occ = pd.DataFrame([dict(dataset=k[0], rung=k[1], model=k[2], smote=k[3], rule=k[4], seed=k[5], n_blocks_occupied=META[k]["n_blocks_occupied"], n_windows=META[k]["n"]) for k in sorted(have)])
    occ.to_csv(TABLES / "c4e_block_occupancy_all_files.csv", index=False)
    og = occ.groupby(["dataset", "rung"]).agg(files=("seed", "size"), min_blocks=("n_blocks_occupied", "min"), median_blocks=("n_blocks_occupied", "median"), max_blocks=("n_blocks_occupied", "max")).reset_index()
    og.to_csv(TABLES / "c4e_block_occupancy_summary.csv", index=False)
    fam_rows = []
    for k in sorted(have):
        if k[3] != "off" or k[4] != "last" or k[1] not in ("R2", "R0", "R1_k1") or k[2] not in ("cnn_lstm", "lgbm_flow", "xgb_window", "tcn", "transformer"): continue
        cf = conf_of(CC[k], CC[k].tot()); c = CC[k]
        for i, f in enumerate(c.keys):
            if f in ("__benign__", "__tail__"): continue
            tp, fn = cf["P"][0, i], cf["N"][0, i] - cf["P"][0, i]; occb = int((c.N[:, i] > 0).sum())
            fam_rows.append(dict(dataset=k[0], rung=k[1], model=k[2], seed=k[5], family=f, n_windows=float(cf["N"][0, i]), n_blocks_occupied=occb, recall=float(tp / max(cf["N"][0, i], 1)), f1=float(f1v(tp, cf["fp"][0], fn)),
                                 n_benign=float(cf["nb"][0]), prevalence=float(cf["NA"][0] / max(cf["NA"][0] + cf["nb"][0], 1))))
    FR = pd.DataFrame(fam_rows); FR.to_csv(TABLES / "c4e_family_by_file.csv", index=False)
    mm = FR[FR.rung == "R2"].groupby(["dataset", "model", "family"]).agg(seeds=("seed", "nunique"), mean_windows=("n_windows", "mean"), mean_blocks_occupied=("n_blocks_occupied", "mean"), f1_mean=("f1", "mean"), f1_sd=("f1", "std"), recall_mean=("recall", "mean")).reset_index()
    mm.to_csv(TABLES / "c4e_r2_model_by_family.csv", index=False)
    fam_sets = FR[FR.rung == "R2"].groupby("dataset").family.apply(lambda s: sorted(set(s))).to_dict()
    dif = []
    for r in ("R2", "R0", "R1_k1"):
        a = FR[(FR.dataset == "cic17") & (FR.rung == r) & (FR.model == "cnn_lstm")].groupby("family").n_windows.mean(); b = FR[(FR.dataset == "cic17c") & (FR.rung == r) & (FR.model == "cnn_lstm")].groupby("family").n_windows.mean()
        for f in sorted(set(a.index) | set(b.index)): dif.append(dict(rung=r, family=f, mean_windows_cic17=float(a.get(f, np.nan)), mean_windows_cic17c=float(b.get(f, np.nan))))
    D = pd.DataFrame(dif); D.to_csv(TABLES / "c4e_cic17_vs_cic17c_family_windows.csv", index=False)
    mix = occ[occ.rung.str.startswith("R2FSb")].merge(FR[FR.model.isin(["cnn_lstm"])][["dataset", "rung", "seed", "model", "prevalence"]].drop_duplicates(), on=["dataset", "rung", "model", "seed"], how="left") if len(FR) else pd.DataFrame()
    # test prevalence and family count by block size for the gap sweep (CNN-LSTM files)
    sw = []
    for k in sorted(have):
        if k[1].startswith("R2FSb") and k[2] == "cnn_lstm":
            cf = conf_of(CC[k], CC[k].tot()); sw.append(dict(dataset=k[0], block_s=int(k[1].replace("R2FSb", "")), seed=k[5], prevalence=float(cf["NA"][0] / max(cf["NA"][0] + cf["nb"][0], 1)), n_attack_families=len([x for x in CC[k].keys if not x.startswith("__")]), n_windows=META[k]["n"]))
    SW = pd.DataFrame(sw); SW.to_csv(TABLES / "c4e_gap_sweep_test_mix.csv", index=False)
    return og, mm, D, SW, fam_sets
say("C4e coverage"); C4E_OG, C4E_MM, C4E_D, C4E_SW, FAMSETS = c4e()

# ------------------------------------------------------------------ C4f accuracy per ladder cell (CNN-LSTM, LightGBM)
def c4f():
    rows = []
    for k in sorted(have):
        if k[3] != "off" or k[4] != "last" or k[2] not in ("cnn_lstm", "lgbm_flow") or k[1].startswith("R2FSb"): continue
        m = META[k]; n = m["tp"] + m["fp"] + m["fn"] + m["tn"]; rows.append(dict(dataset=k[0], rung=k[1], model=k[2], seed=k[5], accuracy=(m["tp"] + m["tn"]) / max(n, 1), macro_f1=per_file_macro(k)))
    T = pd.DataFrame(rows).groupby(["dataset", "rung", "model"]).agg(seeds=("seed", "nunique"), accuracy_mean=("accuracy", "mean"), accuracy_sd=("accuracy", "std"), macro_f1_mean=("macro_f1", "mean")).reset_index()
    T.to_csv(TABLES / "c4f_accuracy.csv", index=False); return T
say("C4f accuracy"); C4F = c4f()

# ------------------------------------------------------------------ figure: per-family recall flow vs off (cic17, R2, CNN-LSTM)
fig, axes = plt.subplots(1, 2, figsize=(11, 4), squeeze=False)
for ax, ds in zip(axes[0], ("cic17", "unsw")):
    d = C4A_P[(C4A_P.dataset == ds) & (C4A_P.rung == "R2") & (C4A_P.model == "cnn_lstm")].sort_values("family") if len(C4A_P) else C4A_P
    if len(d):
        x = np.arange(len(d)); ax.bar(x - .2, d.recall_off, .4, label="SMOTE off", color="#4c78a8"); ax.bar(x + .2, d.recall_flow, .4, label="flow SMOTE", color="#e45756"); ax.set_xticks(x); ax.set_xticklabels(d.family, rotation=70, ha="right", fontsize=7); ax.set_ylim(0, 1.02); ax.legend(fontsize=7)
    ax.set_title(f"{ds}, R2, CNN-LSTM: per-family attack recall (mean of seeds)", fontsize=8)
fig.tight_layout(); fig.savefig(FIGS / "c4a_family_recall.png", dpi=150); plt.close(fig)

# ------------------------------------------------------------------ integrity and REMEDIAL_AUDIT_C4.md
dif = []
for k in sorted(have):
    if k in SIDE and SIDE[k].get("macro_f1") is not None and np.isfinite(SIDE[k]["macro_f1"]) and not SIDE[k].get("nonfinite_preds", False): dif.append(abs(per_file_macro(k) - float(SIDE[k]["macro_f1"])))
max_dif = max(dif) if dif else np.nan
def md(df, n=60, nd=4):
    if df is None or len(df) == 0: return "_none_"
    try: return df.head(n).round(nd).to_markdown(index=False)
    except Exception: return "```\n" + df.head(n).round(nd).to_string(index=False) + "\n```"
try: import tabulate  # noqa
except Exception: os.system(f"{sys.executable} -m pip -q install tabulate")
GC_TEXT = ("GATE_CHANGELOG (P17, disclosed post-look note, 20 Nov 2026): Analyses C4a-C4f (per-family recall of the flow-level SMOTE arm against SMOTE off with a lost-family diagnosis; seed-level contrasts inside the R1 family and an R1-only dose-response fit; "
           "prevalence-standardised metrics with the C3 variance decomposition recomputed; a collapse check of every LightGBM file; cic17c coverage and block occupancy; accuracy per ladder cell) were specified AFTER the FULL_PAPER_RUN p17-v2.4 results "
           "(job_123, RESULTS_AUDIT of 18 Nov 2026), the remedial C1-C3 results (job_135) and a simulated review round were seen. They read only the saved FULL predictions (no retraining, no raw data). They are EXPLORATORY: no pre-declared hypothesis, "
           f"gate, margin, seed or verdict was changed, and no multiplicity adjustment is applied. Source of the numbers: {MODEL_VERSION}, tables in project_outputs/remedial_C4/tables/.")
(OUT / "GATE_CHANGELOG_ENTRY_C4.md").write_text(GC_TEXT + "\n", encoding="utf-8")
req = ["tables/c4a_family_recall_by_seed.csv", "tables/c4a_family_recall_paired.csv", "tables/c4a_lost_family_summary.csv", "tables/c4b_seed_contrasts.csv", "tables/c4b_h1_fit_variants.csv", "tables/c4c_cell_metrics.csv",
       "tables/c4c_variance_standardised.csv", "tables/c4c_rank_standardised.csv", "tables/c4d_lgbm_collapse_by_file.csv", "tables/c4d_lgbm_collapse_summary.csv", "tables/c4e_block_occupancy_all_files.csv", "tables/c4e_block_occupancy_summary.csv",
       "tables/c4e_family_by_file.csv", "tables/c4e_r2_model_by_family.csv", "tables/c4e_cic17_vs_cic17c_family_windows.csv", "tables/c4e_gap_sweep_test_mix.csv", "tables/c4f_accuracy.csv", "figures/c4a_family_recall.png", "GATE_CHANGELOG_ENTRY_C4.md", f"checkpoints/{CACHE_MARK.name}"]
lines = [f"# REMEDIAL_AUDIT_C4 - P17 ({MODEL_VERSION})", "", f"Run: {time.ctime()} | recorded P17_MODE {RUN_MODE} | local dummy: {LOCAL}",
         "**Status: EXPLORATORY, post-look. CPU only, saved FULL predictions only (source run p17-v2.4, FULL_PAPER_RUN). No gate, hypothesis, margin or verdict changed; FULL outputs untouched; no multiplicity adjustment.**", "",
         "## 0. Integrity", f"- FULL prediction files found: {len(have)} of {len(EXPECTED)} expected; missing {len(missing_pred)}; extra {len(extra_pred)}; unparsed FULL-tagged names {len(unparsed)}; duplicate keys 0 (asserted)",
         f"- Recomputed macro-F1 vs the FULL sidecar value, max absolute difference: {max_dif:.2e} over {len(dif)} files", f"- Sidecar json read for {len(SIDE)} files",
         f"- C4c design balanced for the variance decomposition: {C4C_BAL}", "",
         "## C4a. Per-family attack recall, flow-level SMOTE versus off (B2, partial answer)",
         "Recall = share of the family's windows predicted attack at threshold 0.5; paired by seed; CI = time-block bootstrap (1-hour blocks, 95%). A family is `lost` in a seed if recall under the flow arm is below 0.05 while recall with SMOTE off is at least 0.5. "
         "If most of the recall deficit sits in lost families, the collapse resembles missing training coverage; if recall falls inside retained families too, it resembles a distribution or placement effect. The reading is descriptive; the control arms of job_178/179 test it.",
         "Per-seed lost-family summary:", md(C4A_S, 80, 3), "", "Paired per-family difference (flow minus off), CNN-LSTM, R2:", md(C4A_P[(C4A_P.model == "cnn_lstm") & (C4A_P.rung == "R2")] if len(C4A_P) else C4A_P, 60, 3), "",
         "## C4b. Seed-level contrasts and the R1-only fit (A1)", "Contrasts are macro-F1 differences (A minus B) paired by seed index; the two rungs use different random splits or chunks, so the pairing is by seed value only. Intervals are t intervals over 5 seeds; TOST p is the larger of the two one-sided p values.", md(C4B, 80, 4), "",
         "H1-type fit: gain = per-seed OLS slope of macro-F1 on measured shared-flow fraction times the R1_k1 overlap, 90% t interval over seeds. `R2_plus_R1` reproduces the FULL H1 construction; `R1_only` drops R2.", md(C4B_F, 40, 4), "",
         "## C4c. Prevalence-standardised metrics (A5, B6)", "Standardised macro-F1 recomputes the two class F1 values from the file's attack recall (TPR) and benign false-positive rate (FPR) at a common prevalence pi (0.10 or 0.20); balanced accuracy is prevalence free. Variance decomposition as in C3 (balanced fixed effects; rule, dataset, model, rung; 240 cell-seed rows).",
         "Rule-involving share, seed residual and rung share by metric:", md(C4C_S, 10, 4), "", "Rung ordering last vs any, and CNN-LSTM minus LightGBM per rung, on each metric:", md(C4C_R, 80, 3), "",
         "## C4d. LightGBM collapse check (A6)", "Collapsed = balanced accuracy at threshold 0.5 of at most 0.51 (benign-only predictions). If AUC is high while the file is collapsed, the failure is the 0.5 threshold; if AUC is below 0.60 the model did not learn.", md(C4D_G, 40, 3), "",
         "## C4e. cic17c coverage, block occupancy and per-family F1 by model at R2 (B3, A3)", "Occupied one-hour blocks per file (all files), by dataset and rung:", md(C4E_OG, 60, 1), "",
         "Per-family F1 by model at R2 (mean and sd over seeds, mean windows and mean occupied blocks):", md(C4E_MM, 120, 3), "", "cic17 versus cic17c family windows (CNN-LSTM, mean over seeds):", md(C4E_D, 60, 1), "",
         "Gap-sweep test mix (CNN-LSTM, per block size): mean prevalence and attack families by dataset and block size:", md(C4E_SW.groupby(["dataset", "block_s"]).agg(prevalence_mean=("prevalence", "mean"), prevalence_min=("prevalence", "min"), prevalence_max=("prevalence", "max"), families_mean=("n_attack_families", "mean")).reset_index() if len(C4E_SW) else C4E_SW, 20, 4), "",
         "## C4f. Accuracy per ladder cell (B4)", md(C4F, 80, 4), "",
         "## GATE_CHANGELOG entry (disclosed post-look note)", GC_TEXT, "", "## Required outputs", ""]
for f in req: lines.append(f"- {f}: {'present' if (OUT / f).exists() else 'MISSING'}")
miss = [f for f in req if not (OUT / f).exists()]
lines += ["", "missing outputs: " + (", ".join(miss) if miss else "none")]
(OUT / "REMEDIAL_AUDIT_C4.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
say(f"done in {(time.time() - T0) / 60:.1f} min | predictions missing {len(missing_pred)}")
print("missing outputs:", ", ".join(miss) if miss else "none")
