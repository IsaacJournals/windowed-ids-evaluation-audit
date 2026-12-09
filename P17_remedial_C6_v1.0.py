# P17 REMEDIAL C6 (CPU only): scoring of the C5 control arms (job_178 cic17, job_179 unsw) against the SAVED FULL arms (p17-v2.4). No raw dataset, no training, no GPU.  Version p17-remedial-C6-v1.0 (new file).
# EXPLORATORY and post-look. Reads C5_READOUT_PREDECLARED.md rules (written by the C5 pipeline before any control result): descriptive share of the flow-versus-off gap per arm, sequential contrasts, reproduction check.
# No pre-declared gate, hypothesis, margin, seed or verdict is changed; no multiplicity adjustment; no test is used to declare a mechanism.
# Reads (read-only)  MI10_P17/project_outputs/predictions/*FULL_PAPER_RUN_p17-v2.4*   and   MI10_P17/project_outputs_C5/predictions/*CONTROLS_C5_{CIC17,UNSW}_p17-v2.5-controls*
# Writes ONLY to      MI10_P17/project_outputs_C5/scoring_C6/
# Runner contract (lesson R26): the runner exports P17_MODE (REMEDIAL_C6) and P17_IN_COLAB=1; this script only RECORDS P17_MODE and has no profiles.
import os, sys, time, json, re, zlib, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st

MODEL_VERSION = "p17-remedial-C6-v1.0"
RUN_MODE = os.environ.get("P17_MODE", "REMEDIAL_C6")
LOCAL = os.environ.get("P17_REMEDIAL_LOCAL_DUMMY") == "1"
T0 = time.time()
def say(m): print(f"[{time.time() - T0:6.0f}s] {m}", flush=True)
if LOCAL: ROOT = Path(os.environ["P17_REMEDIAL_ROOT"])
else:
    if not os.path.exists("/content/drive/MyDrive"):
        from google.colab import drive; drive.mount("/content/drive")
    ROOT = Path("/content/drive/MyDrive/MI10_P17")
PRED_F = ROOT / "project_outputs" / "predictions"; PRED_C = ROOT / "project_outputs_C5" / "predictions"
OUT = ROOT / "project_outputs_C5" / "scoring_C6"
assert OUT.name == "scoring_C6" and OUT.parent.name == "project_outputs_C5"
TABLES, CK = OUT / "tables", OUT / "checkpoints"
for d in (TABLES, CK): d.mkdir(parents=True, exist_ok=True)
NB = int(os.environ.get("P17_REM_NBOOT", "200" if LOCAL else "1000")); BLOCK_S = 3600
SRC_F = "FULL_PAPER_RUN_p17-v2.4"; VER_C = "p17-v2.5-controls"
ARMS = ["off_repro", "flow_repro", "off_unw", "off_slice", "us_slice", "flow_ownrand", "flow_seedpos", "flow_full"]
say(f"P17 remedial {MODEL_VERSION} | recorded P17_MODE={RUN_MODE} | local={LOCAL} | root={ROOT} | NB={NB}")
NAME_F = re.compile(r"^(cic17|unsw)_(R0|R2)_(cnn_lstm|lgbm_flow)_(off|flow|window)_last_s(\d+)_" + re.escape(SRC_F) + r"\.parquet$")
NAME_C = re.compile(r"^(cic17|unsw)_(R0|R2)_(cnn_lstm|lgbm_flow)_(" + "|".join(ARMS) + r")_last_s(\d+)_CONTROLS_C5_(CIC17|UNSW)_" + re.escape(VER_C) + r"\.parquet$")
FIL = {}                                          # key (ds, rung, model, arm, seed) -> path ; arm in {FULL_off, FULL_flow, FULL_window} + control arms
for f in sorted(PRED_F.glob("*.parquet")):
    m = NAME_F.match(f.name)
    if m: FIL[(m.group(1), m.group(2), m.group(3), "FULL_" + m.group(4), int(m.group(5)))] = f
nfull = len(FIL)
for f in sorted(PRED_C.glob("*.parquet")) if PRED_C.exists() else []:
    m = NAME_C.match(f.name)
    if m: FIL[(m.group(1), m.group(2), m.group(3), m.group(4), int(m.group(5)))] = f
say(f"FULL reference files {nfull} | control files {len(FIL) - nfull}")
def atomic_write(path, writer):
    tmp = path.with_name(path.name + ".tmp"); writer(tmp); os.replace(tmp, path)
def tag_of(k): return "_".join(map(str, k))
def summarize(path):
    q = pd.read_parquet(path, columns=["win_end", "y", "p1", "fam", "t"]); p = q.p1.to_numpy(float); fin = np.isfinite(p); n_nonfin = int((~fin).sum()); q = q[fin].copy(); p = p[fin]
    q["pred"] = (p >= 0.5).astype(int); y = q.y.to_numpy(int); benign_fams = set(q.fam[y == 0].unique())
    key = np.where(y == 0, "__benign__", np.where(q.fam.isin(benign_fams), "__tail__", q.fam.astype(str))); blk = np.floor(q.t.to_numpy(float) / BLOCK_S).astype(np.int64)
    agg = pd.DataFrame({"block": blk, "key": key, "pred": q.pred.to_numpy(), "one": 1}).groupby(["block", "key"]).agg(n=("one", "sum"), npred=("pred", "sum")).reset_index()
    we = np.sort(q.win_end.to_numpy(np.int64))
    return dict(n=int(len(q)), n_nonfinite=n_nonfin, win_hash=int(zlib.crc32(we.tobytes())), p1_mean=float(p.mean()), p1_hi=float((p > 0.99).mean()), p1_lo=float((p < 0.01).mean())), agg
def load_or_make(k, f):
    stem = CK / f"sum_{tag_of(k)}_{MODEL_VERSION}"; pq, js = stem.with_suffix(".parquet"), stem.with_suffix(".json")
    if pq.exists() and js.exists() and pq.stat().st_mtime >= f.stat().st_mtime:
        try: return json.loads(js.read_text()), pd.read_parquet(pq)
        except Exception: pass
    meta, agg = summarize(f); atomic_write(pq, lambda t: agg.to_parquet(t, index=False)); atomic_write(js, lambda t: t.write_text(json.dumps(meta))); return meta, agg
META, COUNTS = {}, {}
for i, k in enumerate(sorted(FIL)):
    META[k], COUNTS[k] = load_or_make(k, FIL[k])
    if (i + 1) % 100 == 0: say(f"summarised {i + 1}/{len(FIL)}")
class Cnt:
    def __init__(s, agg):
        s.blocks = np.sort(agg.block.unique()); s.keys = sorted(agg.key.unique()); bi = {b: i for i, b in enumerate(s.blocks)}; ki = {k: i for i, k in enumerate(s.keys)}
        s.N = np.zeros((len(s.blocks), len(s.keys))); s.P = np.zeros_like(s.N)
        for b, kk, n, p in zip(agg.block, agg.key, agg.n, agg.npred): s.N[bi[b], ki[kk]] = n; s.P[bi[b], ki[kk]] = p
    def draw(s, rng, B): return rng.multinomial(len(s.blocks), np.full(len(s.blocks), 1 / len(s.blocks)), size=B).astype(float) @ np.hstack([s.N, s.P])
    def tot(s): return np.hstack([s.N, s.P]).sum(0, keepdims=True)
CC = {k: Cnt(a) for k, a in COUNTS.items()}
def f1v(tp, fp, fn): d = 2 * tp + fp + fn; return np.where(d > 0, 2 * tp / np.where(d > 0, d, 1), 0.0)
def conf(c, T):
    K = len(c.keys); N, P = T[:, :K], T[:, K:]; kb = c.keys.index("__benign__") if "__benign__" in c.keys else None; nb = N[:, kb] if kb is not None else 0 * N[:, 0]; fp = P[:, kb] if kb is not None else 0 * N[:, 0]
    atk = [i for i, kk in enumerate(c.keys) if kk != "__benign__"]; TP = P[:, atk].sum(1); NA = N[:, atk].sum(1)
    return dict(N=N, P=P, nb=nb, fp=fp, TP=TP, FN=NA - TP, TN=nb - fp, NA=NA)
def mf1(cf): return 0.5 * (f1v(cf["TP"], cf["fp"], cf["FN"]) + f1v(cf["TN"], cf["FN"], cf["fp"]))
def stats_of(k):
    cf = conf(CC[k], CC[k].tot()); return dict(macro_f1=float(mf1(cf)[0]), attack_recall=float(cf["TP"][0] / max(cf["NA"][0], 1)), fpr=float(cf["fp"][0] / max(cf["nb"][0], 1)), alarm=float((cf["TP"][0] + cf["fp"][0]) / max(cf["N"][0].sum(), 1)), n=int(cf["N"][0].sum()))
def seeds_of(ds, rung, model, arm): return {k[4]: k for k in FIL if k[:4] == (ds, rung, model, arm)}
def bootdiff(ka, kb, rng):
    ca, cb = CC[ka], CC[kb]; da, db = conf(ca, ca.draw(rng, NB)), conf(cb, cb.draw(rng, NB)); return mf1(da) - mf1(db)
def contrast(ds, rung, model, A, B):
    SA, SB = seeds_of(ds, rung, model, A), seeds_of(ds, rung, model, B); cm = sorted(set(SA) & set(SB))
    if not cm: return None
    rng = np.random.default_rng(zlib.crc32(f"c6|{ds}|{rung}|{model}|{A}|{B}".encode())); d = [stats_of(SA[s])["macro_f1"] - stats_of(SB[s])["macro_f1"] for s in cm]
    bs = np.mean([bootdiff(SA[s], SB[s], rng) for s in cm], 0); sd = float(np.std(d, ddof=1)) if len(d) > 1 else np.nan
    return dict(dataset=ds, rung=rung, model=model, contrast=f"{A} minus {B}", n_seeds=len(cm), mean_diff=float(np.mean(d)), min_seed=float(np.min(d)), max_seed=float(np.max(d)), seed_sd=sd, boot_ci_lo=float(np.percentile(bs, 2.5)), boot_ci_hi=float(np.percentile(bs, 97.5)))

# integrity: same test windows across arms for one (ds, rung, model, seed)
integ = []
for k in sorted(FIL):
    if k[3] in ARMS:
        ref = (k[0], k[1], k[2], "FULL_off", k[4])
        if ref in META: integ.append(dict(dataset=k[0], rung=k[1], model=k[2], arm=k[3], seed=k[4], same_test_windows_as_FULL_off=bool(META[k]["win_hash"] == META[ref]["win_hash"]), n_control=META[k]["n"], n_full=META[ref]["n"]))
INT = pd.DataFrame(integ); INT.to_csv(TABLES / "c6_integrity.csv", index=False)
# arm summary by cell
rows = []
for k in sorted(FIL):
    s = stats_of(k); sc = {}
    if k[3] in ARMS:
        jp = PRED_C / (Path(FIL[k]).stem + ".json")
        if jp.exists():
            try: j = json.loads(jp.read_text()); sc = dict(slice_s0=j.get("slice_s0"), n_slice_flows=j.get("n_slice_flows"), synth_window_frac=j.get("synth_window_frac"), n_train_used=j.get("n_train_used"), train_window_attack_frac=j.get("train_window_attack_frac"), weighted=j.get("weighted"))
            except Exception: pass
    rows.append(dict(dataset=k[0], rung=k[1], model=k[2], arm=k[3], seed=k[4], **s, **sc))
AS = pd.DataFrame(rows); AS.to_csv(TABLES / "c6_arm_by_seed.csv", index=False)
AM = AS.groupby(["dataset", "rung", "model", "arm"]).agg(seeds=("seed", "nunique"), macro_f1=("macro_f1", "mean"), macro_f1_min=("macro_f1", "min"), macro_f1_max=("macro_f1", "max"), attack_recall=("attack_recall", "mean"), fpr=("fpr", "mean"), alarm=("alarm", "mean")).reset_index()
AM.to_csv(TABLES / "c6_arm_summary.csv", index=False)
# share of gap
sg = []
for (ds, rung, model), g in AS.groupby(["dataset", "rung", "model"]):
    off = g[g.arm == "FULL_off"].set_index("seed").macro_f1; fl = g[g.arm == "FULL_flow"].set_index("seed").macro_f1
    for arm in [a for a in ARMS if a in set(g.arm)]:
        a_ = g[g.arm == arm].set_index("seed").macro_f1; cm = sorted(set(a_.index) & set(off.index) & set(fl.index))
        if not cm: continue
        gap = (fl.loc[cm] - off.loc[cm]).to_numpy(); share = np.where(np.abs(gap) >= 0.02, (a_.loc[cm] - off.loc[cm]).to_numpy() / np.where(gap == 0, np.nan, gap), np.nan)
        m = float(np.nanmean(share)) if np.isfinite(share).any() else np.nan
        sg.append(dict(dataset=ds, rung=rung, model=model, arm=arm, n_seeds=len(cm), mean_gap_flow_minus_off=float(gap.mean()), mean_arm_minus_off=float((a_.loc[cm] - off.loc[cm]).mean()), share_of_gap_mean=m, share_min=float(np.nanmin(share)) if np.isfinite(share).any() else np.nan,
                       share_max=float(np.nanmax(share)) if np.isfinite(share).any() else np.nan, n_seeds_with_gap_ge_0p02=int((np.abs(gap) >= 0.02).sum()), band=("not defined (gap < 0.02)" if not np.isfinite(m) else "large (>=0.5)" if m >= 0.5 else "moderate (0.2-0.5)" if m >= 0.2 else "small (<0.2)")))
SG = pd.DataFrame(sg); SG.to_csv(TABLES / "c6_share_of_gap.csv", index=False)
# sequential contrasts
SEQ = [("off_unw", "FULL_off"), ("off_slice", "FULL_off"), ("us_slice", "off_slice"), ("flow_ownrand", "us_slice"), ("flow_seedpos", "flow_ownrand"), ("flow_full", "flow_ownrand"), ("flow_ownrand", "FULL_flow"), ("FULL_flow", "FULL_off"), ("FULL_window", "FULL_off")]
sq = []
for ds in ("cic17", "unsw"):
    for rung in ("R0", "R2"):
        for model in ("cnn_lstm", "lgbm_flow"):
            for A, B in SEQ:
                r = contrast(ds, rung, model, A, B)
                if r: sq.append(r)
SQ = pd.DataFrame(sq); SQ.to_csv(TABLES / "c6_sequential_contrasts.csv", index=False)
# per-family recall by arm (CNN-LSTM and LightGBM, cic17 and unsw, R2)
fr = []
for k in sorted(FIL):
    if k[1] != "R2": continue
    c = CC[k]; cf = conf(c, c.tot())
    for i, f in enumerate(c.keys):
        if f in ("__benign__", "__tail__"): continue
        fr.append(dict(dataset=k[0], model=k[2], arm=k[3], seed=k[4], family=f, n_windows=float(cf["N"][0, i]), recall=float(cf["P"][0, i] / max(cf["N"][0, i], 1))))
FR = pd.DataFrame(fr); FRm = FR.groupby(["dataset", "model", "family", "arm"]).recall.mean().unstack("arm").reset_index() if len(FR) else FR; FRm.to_csv(TABLES / "c6_family_recall_by_arm_R2.csv", index=False)
# reproduction check
rp = []
for (ds, rung, model, arm, seed), f in FIL.items():
    if arm in ("off_repro", "flow_repro"):
        ref = (ds, rung, model, "FULL_off" if arm == "off_repro" else "FULL_flow", seed)
        if ref in FIL:
            a, b = pd.read_parquet(f, columns=["win_end", "p1"]).sort_values("win_end"), pd.read_parquet(FIL[ref], columns=["win_end", "p1"]).sort_values("win_end")
            same = len(a) == len(b) and np.array_equal(a.win_end.to_numpy(), b.win_end.to_numpy())
            rp.append(dict(dataset=ds, rung=rung, model=model, arm=arm, seed=seed, same_windows=bool(same), max_abs_p1_diff=float(np.nanmax(np.abs(a.p1.to_numpy() - b.p1.to_numpy()))) if same else np.nan,
                           macro_f1_control=stats_of((ds, rung, model, arm, seed))["macro_f1"], macro_f1_full=stats_of(ref)["macro_f1"]))
RP = pd.DataFrame(rp); RP.to_csv(TABLES / "c6_repro_check.csv", index=False)

GC_TEXT = ("GATE_CHANGELOG (P17, disclosed post-look note, 20 Nov 2026): C6 scores the C5 control arms (job_178, job_179; pipeline p17-v2.5-controls) against the saved FULL arms. C5 and C6 were specified AFTER the FULL (p17-v2.4) and remedial C1-C3 results were seen; "
           "the arms, the share-of-gap readout and its descriptive bands were written to config/C5_READOUT_PREDECLARED.md before any control result. EXPLORATORY: no hypothesis, gate, margin, seed or verdict was changed; no multiplicity adjustment; "
           f"no mechanism is declared by a test. Source: {MODEL_VERSION}.")
(OUT / "GATE_CHANGELOG_ENTRY_C6.md").write_text(GC_TEXT + "\n", encoding="utf-8")
def md(df, n=80, nd=4):
    if df is None or len(df) == 0: return "_none_"
    try: return df.head(n).round(nd).to_markdown(index=False)
    except Exception: return "```\n" + df.head(n).round(nd).to_string(index=False) + "\n```"
try: import tabulate  # noqa
except Exception: os.system(f"{sys.executable} -m pip -q install tabulate")
req = ["tables/c6_integrity.csv", "tables/c6_arm_by_seed.csv", "tables/c6_arm_summary.csv", "tables/c6_share_of_gap.csv", "tables/c6_sequential_contrasts.csv", "tables/c6_family_recall_by_arm_R2.csv", "tables/c6_repro_check.csv", "GATE_CHANGELOG_ENTRY_C6.md"]
lines = [f"# CONTROLS_AUDIT_C6 - P17 ({MODEL_VERSION})", f"Run {time.ctime()} | recorded P17_MODE {RUN_MODE} | local dummy {LOCAL}", "**EXPLORATORY, post-look, descriptive. CPU only; saved FULL predictions and C5 control predictions only. No gate, margin or verdict changed; no multiplicity adjustment.**", "",
         "## 0. Integrity", f"- FULL reference files {nfull}; control files {len(FIL) - nfull}; same test windows as FULL off for {int(INT.same_test_windows_as_FULL_off.sum()) if len(INT) else 0} of {len(INT)} control files",
         "- Reproduction check (replicas of the FULL off and flow arms built with the original code path; GPU non-determinism is possible, differences are reported not tested):", md(RP, 20, 6), "",
         "## 1. Arm means by cell (macro-F1, attack recall, FPR, alarm rate; seeds)", md(AM, 120, 4), "",
         "## 2. Share of the flow-versus-off gap reproduced by each arm (pre-declared descriptive readout; bands are not tests)", md(SG, 80, 3), "",
         "## 3. Sequential contrasts (macro-F1, A minus B; seed mean with min and max; 95% time-block bootstrap CI, 1-hour blocks, descriptive)", md(SQ, 120, 4), "",
         "## 4. Per-family attack recall by arm at R2 (mean over seeds)", md(FRm, 80, 3), "",
         "## GATE_CHANGELOG entry (disclosed post-look note)", GC_TEXT, "", "## Required outputs", ""]
for f in req: lines.append(f"- {f}: {'present' if (OUT / f).exists() else 'MISSING'}")
miss = [f for f in req if not (OUT / f).exists()]; lines += ["", "missing outputs: " + (", ".join(miss) if miss else "none")]
(OUT / "CONTROLS_AUDIT_C6.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
say(f"done in {(time.time() - T0) / 60:.1f} min"); print("missing outputs:", ", ".join(miss) if miss else "none")
