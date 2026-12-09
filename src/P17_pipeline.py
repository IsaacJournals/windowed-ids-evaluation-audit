# %% [markdown]
# # MI-10 Paper 17 — Overlapping windows, random splits and resampling: how much of a CNN-LSTM intrusion detector's accuracy survives a time-ordered evaluation with the attack mix held fixed?
#
# **Base paper.** Ghavidel M. "A deployment-efficient CNN-LSTM framework for real-time malicious traffic detection across heterogeneous, imbalanced, and encrypted network traffic", *Discover Artificial Intelligence* 6:1622 (2026), doi:10.1007/s44163-026-02550-z. Conv1D(64,128) + squeeze-excitation + LSTM(128,64) on windows of 10 consecutive flows (stride 1); random 75/25 flow-level split; SMOTE + random undersampling to 1:1 on training flows before windowing; scaling (and, for CERNET, Chi-square selection) fitted before partitioning; 99.2% accuracy on CICIDS-2017; 2.3 ms/flow CPU latency excluding preprocessing and window construction. CERNET-2020 is not public, so the base headline cannot be reproduced; CICIDS-2017 and UNSW-NB15 are used.
#
# **Closest prior work.** Moczkodan & Ragab, arXiv:2606.11098 (2026) compare a random window split with conversation-grouped and chronological splits on CIC-IDS2017 for nine models. This notebook adds a *graded* overlap ladder with the attack mix held fixed, the measured train/test window overlap as the explanatory variable (dose-response), SMOTE placement and preprocessing-fit order as crossed factors, and two window-labelling rules.
#
# **Ladder (every rung uses the same evaluation universe: the attack families that can be split across time blocks, so train and test hold the same attack mix).**
# - R0g fit-before-split: R0 with imputation/scaling fitted on all flows (base paper error E2).
# - R0 random-flow split, windows built within each partition (base protocol, preprocessing fitted on training flows).
# - R1_k chunked random-window split: windows built over the whole stream, then split in contiguous chunks of k windows (k = 1 is the plain random-window split). Larger k lowers the share of test-window flows that also sit in training windows — the dose of the dose-response curve.
# - R2 within-day chronological blocks: blocks of `block_s` seconds assigned to test within each day (≈ 25% per day), the assignment chosen so every attack family keeps a similar train/test share; a purge gap removes training flows within `WIN_LEN` flows or `purge_s` seconds of any test flow.
# - R2FS (v2.4, temporal-gap sweep only; design change 14 Nov 2026): the same within-day blocks and purge, but the sweep universe keeps only attack families that whole blocks can split at every sweep block size, and the test blocks are chosen family-first so every such family has >= R2FS["MIN_FLOWS"] test and training flows at every block size (attack mix constant across block sizes).
# - R3 day-held-out (CICIDS-2017 Mon–Wed / Thu–Fri; UNSW-NB15 day 1 / day 2): reported separately as "time + novel attacks"; its unseen-family component belongs to Paper 18 and no zero-day claim is made here.
#
# **Hypotheses (red-team revised design, 12 Nov 2026; gates provisional until PHASE0, changes in GATE_CHANGELOG).**
# - H1 (headline, dose-response): macro-F1 of the base CNN-LSTM rises with the measured shared-flow fraction across R2 and R1_k (attack mix fixed): seed-level slope > 0 with CI excluding 0, and predicted gain from overlap 0 to the R1 overlap ≥ GATES["H1_GAIN_MIN"], on ≥ GATES["H1_MIN_DATASETS"] datasets.
# - H2 (TOST): under R2, base flow-SMOTE changes CNN-LSTM macro-F1 by less than ± GATES["H2_MARGIN"] (90% CI inside the margin, ≥ 5 seeds).
# - H3 (secondary, TOST): under R2, CNN-LSTM and the best gradient-boosting model are equivalent within ± GATES["H3_MARGIN"] macro-F1 (secondary model-comparison table).
# - Descriptive checks: D1 the ladder ordering is the same under both window-labelling rules (last flow / any attack in the window); D2 fit-before-split (R0g − R0); D3 original vs corrected CICIDS-2017 labels; D4 end-to-end vs model-only CPU latency at batch 1; D5 R3 benign false-positive rate vs R2.
#
# **Novelty-to-evidence matrix.** N1/H1 → tables/ladder.csv, tables/overlap.csv, tables/dose_response.csv, figures/fig_dose_response; N1/H2/D2 → tables/factorial.csv, tables/factorial_effects.csv; N1/D1 → tables/label_rule.csv; N2/H3/D4 → tables/model_comparison.csv, tables/latency.csv; N4/D3 → tables/label_correction.csv; D5 → tables/day_heldout_families.csv; all rungs → tables/bootstrap_ci.csv (time-block bootstrap of macro-F1 and PR-AUC).
#
# **Baselines.** Base CNN-LSTM (re-implemented from the paper's text; code not public); TCN; small Transformer encoder; LightGBM on the last flow of each window (flow-level reference); XGBoost on the flattened window.
#
# **Threats to validity.** CICIDS-2017 timestamps have minute resolution in part of the files (ties broken by file order); families too short to span two time blocks are removed from every rung (listed in data_audit/universe.csv); the Engelen et al. corrected release must keep timestamps (checked at load); Colab CPU differs from the base paper's Intel i7-10700, so latency is compared as ratios.
#
# > **Reproducibility warning.** PREP, SMOKE_TEST and PHASE0 outputs are NOT FOR PUBLICATION. Only FULL_PAPER_RUN on real data may fill manuscript tables. Run on the Google account recorded in CONFIG.

# %%
# ===================== CONFIG (edit MODE only) =====================
import os as _os
MODE = _os.environ.get("P17_MODE", "STANDARD_RUN")     # "PREP" (CPU, data cache) | "PHASE0" | "GAPSWEEP" (13 Nov, temporal-gap dose-response, v2.2 R2 assignment) | "GAPSWEEP2" (14 Nov, same sweep with the family-stratified R2FS assignment) | "SMOKE_TEST" | "STANDARD_RUN" | "FULL_PAPER_RUN"
RUN_ACCOUNT = "ACCOUNT_REMOVED"
DATASETS_CONFIRMED = {"date": "pending Step 6a", "by": "user",
                      "datasets": ["CICIDS-2017 GeneratedLabelledFlows (UNB CIC; HF mirror bencorn/CICIDS2017)", "CICIDS-2017 corrected (Engelen et al. 2021, WTMC-2021) — route to confirm",
                                   "UNSW-NB15 CSV 1-4 with Stime (UNSW; Kaggle mrwellsdavid/unsw-nb15)"]}
USE_DRIVE = True
P17_FOLDER = "/content/drive/MyDrive/MI10_P17"
MODEL_VERSION = "p17-v2.4"       # v2.4 (14 Nov 2026): family-stratified block assignment R2FS for the gap sweep (GAPSWEEP2, STANDARD, FULL); H4/H4-M rules unchanged | v2.1 (13 Nov 2026): GAPSWEEP mode, H4 gap gate, H1 TOST row; experiment() unchanged | v2.2 (13 Nov 2026): fp16-overflow fix in predict_dl + non-finite-safe metrics() (job_76 NaN crash); no gate/design change | v2.3 (14 Nov 2026): pre-declared H4-M (mix-controlled gap test) computed from saved predictions; experiment(), splits, models, seeds, blocks unchanged
WIN_LEN, STRIDE = 10, 1          # base paper
TEST_FRAC = 0.25                 # base paper 75/25
CACHE_MAX_FLOWS = 3_000_000
ATTEMPTED_AS = "benign"          # corrected CICIDS-2017: "X - Attempted" flows -> benign (Engelen et al. recommendation); "drop" also allowed
REQUIRED_FULL = ["cic17", "unsw"] # FULL stops early if either is missing; cic17c optional (D3 N/A without it)
LABEL_RULES = ["last", "any"]     # window label = label of the last flow (main) | 1 if any flow in the window is an attack
_COMMON = dict(rungs=["R0g", "R0", "R1_k1", "R1_k5", "R1_k20", "R1_k100", "R1_k1000", "R2", "R3"], sec_rungs=["R0", "R1_k1", "R2"], purge_s=60, purge_flows=WIN_LEN, smote_cap=300_000)
PROFILES = {
    "PREP":           dict(datasets=["cic17", "cic17c", "unsw"]),
    "PHASE0":         dict(_COMMON, datasets=["cic17", "unsw"], models=["cnn_lstm", "lgbm_flow"], seeds=[0, 1, 2], models2=[], rule_rungs=["R0", "R1_k1", "R2"],
                           epochs=4, patience=2, cap_train=150_000, cap_test=150_000, block_s=300, block_sweep=[60, 300, 1800],
                           fact_ds=["cic17"], fact_rungs=["R2"], fact_models=["cnn_lstm"], smote=["off", "flow"], gbdt_trees=200, lat_n=1000, boot=200, sweep_assign="r2"),
    # GAPSWEEP (user-approved 13 Nov 2026, 12:05 IST): R2 within-day blocks at 5 block sizes x 2 datasets x 5 seeds x {CNN-LSTM, LightGBM}; universe fixed at block_s=300 (same as the ladder)
    "GAPSWEEP":       dict(_COMMON, datasets=["cic17", "unsw"], models=["cnn_lstm", "lgbm_flow"], seeds=[0, 1, 2, 3, 4], models2=[], rule_rungs=[], epochs=8, patience=3,
                           cap_train=200_000, cap_test=200_000, block_s=300, block_sweep=[60, 300, 900, 1800, 3600], sweep_ds=["cic17", "unsw"], sweep_all_seeds=True,
                           fact_ds=[], fact_rungs=[], fact_models=[], smote=["off"], gbdt_trees=300, lat_n=0, boot=0, sweep_assign="r2"),
    # GAPSWEEP2 (user-approved 14 Nov 2026, 11:50 IST, design change): GAPSWEEP budget unchanged, sweep on the family-stratified R2FS assignment; outputs in project_outputs_GAPSWEEP2/
    "GAPSWEEP2":      dict(_COMMON, datasets=["cic17", "unsw"], models=["cnn_lstm", "lgbm_flow"], seeds=[0, 1, 2, 3, 4], models2=[], rule_rungs=[], epochs=8, patience=3,
                           cap_train=200_000, cap_test=200_000, block_s=300, block_sweep=[60, 300, 900, 1800, 3600], sweep_ds=["cic17", "unsw"], sweep_all_seeds=True,
                           fact_ds=[], fact_rungs=[], fact_models=[], smote=["off"], gbdt_trees=300, lat_n=0, boot=0, sweep_assign="fs"),
    "SMOKE_TEST":     dict(_COMMON, datasets=["cic17", "unsw"], models=["cnn_lstm", "lgbm_flow"], seeds=[0], models2=["tcn", "transformer", "xgb_window"],
                           rule_rungs=["R1_k1", "R2"], epochs=1, patience=1, cap_train=20_000, cap_test=20_000, block_s=300, block_sweep=[300],
                           fact_ds=["cic17"], fact_rungs=["R2"], fact_models=["cnn_lstm"], smote=["off", "flow", "window"], gbdt_trees=50, lat_n=300, boot=50),
    "STANDARD_RUN":   dict(_COMMON, datasets=["cic17", "cic17c", "unsw"], models=["cnn_lstm", "lgbm_flow"], seeds=[0, 1, 2], models2=["tcn", "transformer", "xgb_window"],
                           rule_rungs=["R0", "R1_k1", "R2"], epochs=8, patience=3, cap_train=200_000, cap_test=200_000, block_s=300, block_sweep=[60, 300, 1800],
                           fact_ds=["cic17", "unsw"], fact_rungs=["R0", "R2"], fact_models=["cnn_lstm", "lgbm_flow"], smote=["off", "flow", "window"],
                           gbdt_trees=300, lat_n=2000, boot=500),
    "FULL_PAPER_RUN": dict(_COMMON, datasets=["cic17", "cic17c", "unsw"], models=["cnn_lstm", "lgbm_flow"], seeds=[0, 1, 2, 3, 4], models2=["tcn", "transformer", "xgb_window"],
                           rule_rungs=["R0", "R1_k1", "R1_k100", "R2"], epochs=8, patience=3, cap_train=200_000, cap_test=300_000, block_s=300,
                           block_sweep=[60, 300, 900, 1800, 3600], sweep_ds=["cic17", "unsw"], sweep_all_seeds=True, fact_ds=["cic17", "unsw"], fact_rungs=["R0", "R2"], fact_models=["cnn_lstm", "lgbm_flow"],
                           smote=["off", "flow", "window"], gbdt_trees=400, lat_n=3000, boot=1000),
}
P = PROFILES[MODE]
GATES = dict(H1_GAIN_MIN=0.02, H1_MIN_DATASETS=2, H2_MARGIN=0.01, H3_MARGIN=0.01, MIN_SEEDS_TOST=5, D2_EFFECT_MIN=0.005, D4_E2E_FACTOR=1.5, D5_FPR_FACTOR=2.0,
             UNIV_MIN_FLOWS=100, UNIV_MIN_BLOCKS=4, SHARE_LO=0.10, SHARE_HI=0.40, ALPHA_FAMILY=0.05,
             H1_TOST_MARGIN=0.02, H4_GAP_BLOCKS=[60, 300, 900, 1800, 3600], H4_GAP_MIN_DATASETS=2, H4_MIN_SEEDS=5)
# v2.4 R2FS (design change 14 Nov 2026): family-stratified within-day block assignment for the temporal-gap sweep (every mode except the historical GAPSWEEP / PHASE0, which keep "r2")
R2FS = dict(MIN_FLOWS=200, DRAWS=500, STOP_DEV=0.05, RNG_BASE=20261114, EXP_MIN_WIN=30)
GATE_CHANGELOG = [("2026-11-12", "Stage 1 design approved by user", "design", "H1 R1-R3 >= 0.10; H2/H3 'CI includes 0'; NetFlow-v2 cross-dataset"),
                  ("2026-11-12", "red-team MUST-FIX (binding brief update 09:50 IST)", "red team", "H1 -> dose-response slope with attack mix fixed; H2/H3 -> TOST, >= 5 seeds; "
                   "day-held-out -> separate descriptive rung (P18 scope); NetFlow cross-dataset dropped; two window-labelling rules; fit-before-split rung R0g"),
                  ("2026-11-12", "notebook build", "build agent", "all gates provisional; PHASE0 pending"),
                  ("2026-11-13", "USER-APPROVED 13 Nov 2026 12:05 IST (Phase 0 review, decision 5); written BEFORE any GAPSWEEP/FULL result", "reframe to honest null on overlap + temporal-gap dose-response; target Q2 (JNCA / Computer Networks)",
                   "H1 (overlap) kept as pre-declared and additionally reported as a TOST equivalence null: per-seed predicted gain (slope x R1_k1 overlap) within +/-0.02 (90% CI). "
                   "NEW pre-declared H4 (temporal gap): per (dataset, model) and seed, OLS slope of macro-F1 on log10(median train-test gap, s) across R2 block sizes {60, 300, 900, 1800, 3600} s; "
                   "PASS if the CNN-LSTM mean slope has a 95% t-CI entirely < 0 on >= 2 datasets (CICIDS-2017, UNSW-NB15), 5 seeds; LightGBM slope and the CNN-LSTM - LightGBM slope difference are "
                   "secondary/descriptive. Median gap = median over test windows of the time from the window's last flow to the nearest training flow (overlap_stats). New mode GAPSWEEP; FULL block_sweep set to the same 5 sizes, both datasets, all seeds."),
                  ("2026-11-13", "v2.1 build note", "implementation", "universe for every block size = the block_s=300 universe (same as the ladder); test prevalence, test families and R2 family-share deviation are logged per block size because large blocks can change the test attack mix"),
                  ("2026-11-13", "v2.2 bug-fix note (NO gate, hypothesis, threshold, seed, block size or design change)", "implementation / FAILED_PATHS",
                   "job_76 GAPSWEEP crashed (roc_auc_score: Input contains NaN) because test windows outside the training min-max range are scaled far beyond fp16 range and overflow under CUDA autocast; "
                   "predict_dl now recomputes non-finite rows in fp32 (finite rows unchanged); metrics() no longer crashes on residual non-finite predictions: it logs the count, sets the primary metrics to NaN, "
                   "keeps finite-subset values as fs_* columns and flags the row (nonfinite_preds). Diagnostics added per row: fp32_fallback_rows, test_absmax_scaled, test_nonfinite_inputs. See P17_FAILED_PATHS.md."),
                  ("2026-11-14", "USER-APPROVED 14 Nov 2026 10:12 IST (GAPSWEEP review, P17 weakness 1, option b); written BEFORE FULL_PAPER_RUN and before any prediction-level H4-M number. "
                   "Disclosure: written AFTER the GAPSWEEP aggregate slopes and test-mix table were seen", "add pre-declared mix-controlled gap test H4-M; H4 kept unchanged, status 'declared; expected not supported' (GAPSWEEP: 1 of 2 datasets)",
                   "H4-M, CNN-LSTM primary, same R2 blocks {60, 300, 900, 1800, 3600} s, both datasets, 5 seeds, x = log10(median gap), per-seed OLS slope, mean slope 95% t-CI over seeds. "
                   "M1: AUC and BA (thr 0.5) slopes on the full test set; met on a dataset if BOTH CIs are entirely < 0. "
                   "M2: macro-F1 slope on family-stratified, prevalence-matched test subsets: F*(dataset, seed) = attack families with >= 30 test windows in every block of that seed (seeds with |F*| < 2 dropped; "
                   "M2 evaluated if >= 3 seeds remain, else N/A = not met); per resample 2,000 attack windows split equally over F* + benign windows for prevalence pi = 0.10, with replacement within strata, "
                   "R = 200 resamples, rng = default_rng(20261114 + 1000 x model_index + 100 x seed + block_index); experiment value = mean macro-F1 over resamples; met if CI entirely < 0. "
                   "PASS if M1 and M2 are both met on >= 2 datasets (intersection-union, no multiplicity adjustment); PARTIAL if on exactly 1; FAIL otherwise; N/A without all H4 blocks and >= 2 seeds. "
                   "Descriptive only: LightGBM, CNN-LSTM - LightGBM slope difference, pi = 0.05 / 0.20, M2p (prevalence-matched, family mix not controlled), per-family recall slopes, AUC/BA on M2 subsets. "
                   "Approved Q2 headline formula (H1-TOST + H4) unchanged; H4-M reported beside it. Full text: config/PREDECLARED_H4M.md."),
                  ("2026-11-14", "v2.3 build note", "implementation", "H4-M is computed after the block sweep from the saved prediction parquets (CPU, no retraining) by the same code as the standalone P17_h4m.py; "
                   "outputs tables/h4m_*.csv and a gates.csv row 'H4-M'; GAPSWEEP mode computes it too. No change to experiment(), splits, preprocessing, models, seeds, block sizes or any existing gate."),
                  ("2026-11-14", "USER-APPROVED 14 Nov 2026 11:50 IST ('P17 CHANGE THE DESIGN', option b); pre-declared DESIGN CHANGE of the temporal-gap sweep, written BEFORE GAPSWEEP2, STANDARD_RUN v2.4 and FULL_PAPER_RUN. "
                   "Disclosure: written AFTER the GAPSWEEP v2.2 pilot (job_76 re-run) and its descriptive H4-M pilot were seen", "gap sweep uses a family-stratified block assignment (R2FS); H4 and H4-M rules, thresholds, block sizes, seeds, models, caps and all other gates unchanged",
                   "Why: in the v2.2 pilot the R2 assignment (best of 500 draws minimising the max |family test share - 0.25|) put whole cic17 attack families in training at block sizes >= 900 s (r2_max_share_dev = 0.25 = share 0; "
                   "DoS Hulk 0 test windows at 900-3600 s; seeds 1 and 4 had no family with >= 30 windows in every block), so time gap and test attack mix were confounded and the H4-M M2 test was N/A on cic17. "
                   "R2FS (gap sweep only; the ladder rung R2 at block_s = 300 s used by H1/H2/H3 is unchanged): (1) sweep universe per dataset = the block_s = 300 s universe minus attack families that whole blocks cannot split at EVERY sweep block size "
                   "{60, 300, 900, 1800, 3600} s; a family is splittable at a block size if some set of its blocks holds between R2FS MIN_FLOWS = 200 flows and (its flows - 200); dropped families are removed from the stream at every block size (fixed family set, listed in data_audit/sweep_universe.csv). "
                   "(2) Per (dataset, seed, block size): R2FS DRAWS = 500 draws, rng = default_rng([20261114, seed, block_s]); each draw visits the kept families in random order and moves random blocks of a family to test until it has >= 200 test flows, "
                   "never leaving any kept family with < 200 flows outside the test blocks; each day's test quota (round(0.25 x blocks of that day), >= 1) is then filled with random blocks under the same constraint. "
                   "Score = (number of families violating the 200/200 rule, max |family test share - 0.25|); the lowest score is kept (stop early at 0 violations and max deviation <= 0.05). "
                   "(3) Unchanged: block grid (day start + k x block_s), purge (WIN_LEN flows and purge_s seconds), window construction, training-only preprocessing, validation (last 10% in time), caps, models, seeds, median-gap definition (overlap_stats). "
                   "Temporal gap keeps its meaning: test data are still whole contiguous blocks and the gap to the nearest training flow grows with block size; only WHICH blocks are test changes, by the same rule at every block size. "
                   "Before any training, GAPSWEEP2 / STANDARD / FULL write tables/gap_sweep_family_counts.csv (per dataset, seed, block size and family: test and training flows, test windows before and expected after the cap, same-family median gap) "
                   "and a FAMILY CHECK line (expected capped test windows >= 30 for every kept family at every block size). Alternative rejected: restricting cic17 to the block sizes where families survive (60-300/900 s) would change the pre-declared H4 / H4-M block set and leave < 1 decade of gap. "
                   "GAPSWEEP (v2.2 assignment) stays available only to reproduce the pilot."),
                  ("2026-11-14", "v2.4 build note", "implementation", "new rung R2FS used only by gap_sweep() (tag R2FSb<block_s>), new mode GAPSWEEP2 (outputs in project_outputs_GAPSWEEP2/, ZIP P17_outputs_GAPSWEEP2.zip, nothing of v2.2/v2.3 overwritten); "
                   "GAPSWEEP and PHASE0 keep sweep_assign = 'r2'. experiment(), r2_assignment(), the ladder, H4/H4-M code and every gate unchanged.")]

# %%
# ===================== SETUP =====================
import os, sys, json, time, hashlib, zipfile, shutil, glob, math, random, subprocess, platform, warnings, io, re, urllib.request
from pathlib import Path
warnings.filterwarnings("ignore")
IN_COLAB = ("google.colab" in sys.modules) or os.environ.get("P17_IN_COLAB") == "1"
LOCAL_DUMMY = os.environ.get("P17_LOCAL_DUMMY") == "1"
if LOCAL_DUMMY:
    MODE = os.environ.get("P17_DUMMY_MODE", "SMOKE_TEST"); P = dict(PROFILES[MODE]); USE_DRIVE = False
    if MODE != "PREP":
        P.update(datasets=["cic17", "cic17c", "unsw"], fact_ds=["cic17"], block_s=1800, block_sweep=[1800, 3600], purge_s=0, purge_flows=1, gbdt_trees=20, lat_n=100, cap_train=4000, cap_test=4000, boot=30)
        if MODE in ("GAPSWEEP", "GAPSWEEP2"): P.update(datasets=["cic17", "unsw"], fact_ds=[], block_sweep=[60, 900, 1800, 3600], seeds=[0, 1, 2], lat_n=0, boot=0)     # 60 s exercised too (job_76 failed at block_s=60)
        GATES.update(UNIV_MIN_FLOWS=6, UNIV_MIN_BLOCKS=2)
        if MODE in ("GAPSWEEP", "GAPSWEEP2"): GATES.update(H4_GAP_BLOCKS=[60, 900, 1800, 3600], H4_MIN_SEEDS=3)
        R2FS.update(MIN_FLOWS=3, EXP_MIN_WIN=2)                                                                  # tiny synthetic bursts (6 flows); real runs use 200 flows / 30 windows
        if MODE == "FULL_PAPER_RUN": P.update(block_sweep=[900, 1800, 3600]); GATES.update(H4_GAP_BLOCKS=[900, 1800, 3600])     # exercises the FULL H4 path
_FAULT = os.environ.get("P17_DUMMY_FAULT", "") if LOCAL_DUMMY else ""     # test hooks, LOCAL_DUMMY only: "fp16_overflow" (emulates the CUDA-autocast half cast + 5 out-of-range test rows) | "nan_pred" (3 NaN predictions)
def _pip(pkgs): subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + pkgs, check=False)
if IN_COLAB: _pip(["kagglehub>=0.4.1", "statsmodels", "pyarrow", "lightgbm", "xgboost", "imbalanced-learn"])
import numpy as np, pandas as pd
import scipy.stats as st
import torch, torch.nn as nn, torch.nn.functional as F
from sklearn.metrics import balanced_accuracy_score, roc_auc_score, f1_score, accuracy_score
from statsmodels.stats.multitest import multipletests
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
if MODE not in ("SMOKE_TEST", "PREP") and DEVICE != "cuda" and not LOCAL_DUMMY:
    raise RuntimeError("GPU expected. Fix: Runtime -> Change runtime type -> T4 GPU, then Run all. (PREP alone may run on a CPU runtime.)")
def set_seed(s):
    random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)
    torch.backends.cudnn.deterministic = True; torch.backends.cudnn.benchmark = False
set_seed(0)
if LOCAL_DUMMY: torch.set_num_threads(1)
print(f"MODE={MODE} | device={DEVICE} | torch={torch.__version__}")
print("Manuscript eligibility:", "ELIGIBLE (if all gates PASS)" if MODE == "FULL_PAPER_RUN" and not LOCAL_DUMMY else "NOT FOR PUBLICATION")

def safe_save(obj, path, tries=5):
    """torch.save to local disk, then copy to Drive with retries (Drive FUSE can refuse a direct overwrite)."""
    import tempfile as _tf
    tmp = os.path.join(_tf.gettempdir(), "ss_" + os.path.basename(str(path))); torch.save(obj, tmp)
    for i in range(tries):
        try: shutil.copyfile(tmp, str(path) + ".tmp"); os.replace(str(path) + ".tmp", str(path)); break
        except OSError:
            if i == tries - 1: raise
            time.sleep(5 * (i + 1))
    try: os.remove(tmp)
    except OSError: pass
STATE_EVERY_S = 1200; _STATE_T = {}
def state_save(obj, path):
    """resume state at most every 20 min per model (Drive 750 GB/day upload cap)."""
    k, now = str(path), time.time()
    if k not in _STATE_T: _STATE_T[k] = now; return
    if now - _STATE_T[k] >= STATE_EVERY_S: _STATE_T[k] = now; safe_save(obj, path)

# %%
# ===================== DRIVE / DIRECTORIES =====================
if IN_COLAB and USE_DRIVE:
    if not os.path.exists("/content/drive/MyDrive"):
        from google.colab import drive; drive.mount("/content/drive")
    ROOT = Path(P17_FOLDER)
else:
    ROOT = Path("./MI10_P17_local")
RAW = Path("/content/p17_raw") if IN_COLAB else ROOT / "raw"          # raw downloads (local disk, deleted after caching)
MANUAL = ROOT / "manual"                                               # manual drop folder on Drive (fallback for form-gated downloads)
CACHE = ROOT / "data_cache"                                            # compact parquet caches written by PREP (read by GPU modes)
OUT = ROOT / ("project_outputs_GAPSWEEP2" if MODE == "GAPSWEEP2" else "project_outputs")     # v2.4: GAPSWEEP2 never overwrites the v2.2/v2.3 outputs
SUB = {k: OUT / k for k in ["config", "data_audit", "checkpoints", "predictions", "tables", "figures", "models", "logs"]}
for p_ in [RAW, MANUAL, CACHE, *SUB.values()]: p_.mkdir(parents=True, exist_ok=True)
lock = ROOT / f"RUN_LOCK_{MODE}.txt"
if lock.exists() and (time.time() - lock.stat().st_mtime) < 600: print("WARNING: another session wrote here in the last 10 min. Run one notebook at a time.")
lock.write_text(time.ctime())
print(f"outputs: {OUT} | free {shutil.disk_usage(str(ROOT)).free/1e9:.1f} GB")
print({"PREP": "Est. ~30-45 min (CPU runtime is enough; downloads + parsing)", "PHASE0": "Est. ~1.5 h on T4", "GAPSWEEP": "Est. ~2-3 h on T4 (100 experiments; resume = Run all)", "GAPSWEEP2": "Est. ~1-1.5 h on T4 (100 experiments, v2.2 pilot took 43 min; resume = Run all)", "SMOKE_TEST": "Est. ~20 min",
       "STANDARD_RUN": "Est. ~4 h on T4", "FULL_PAPER_RUN": "Est. ~10-12 h on T4 (incl. 5-size x 2-dataset x 5-seed gap sweep; resume = Run all)"}.get(MODE, "Est. n/a"))
def save_csv(df, path): df.to_csv(path, index=False); print(f"saved {path} shape={df.shape}")
def save_text(txt, path): Path(path).write_text(txt, encoding="utf-8"); print(f"saved {path}")
STATUS = ROOT / "P17_STATUS.md"
def status(msg):
    line = f"- {time.strftime('%Y-%m-%d %H:%M:%S')} | {MODE} | {msg}"; print(line)
    for _k in range(3):
        try:
            with open(STATUS, "a") as f: f.write(line + "\n")
            break
        except OSError: time.sleep(2)
status("START"); TIMES = {}


# %% [markdown]
# ## B1 · Shared helpers: downloads with retries, Kaggle access via Colab userdata only, manual-drop fallback

# %%
def kaggle_auth():
    if IN_COLAB:
        try:
            from google.colab import userdata
            for name in ["KAGGLE_API_TOKEN", "KAGGLE_USERNAME", "KAGGLE_KEY"]:
                try:
                    v = userdata.get(name)
                    if v: os.environ[name] = v.strip()
                except Exception: pass
        except Exception: pass
    ok = bool(os.environ.get("KAGGLE_API_TOKEN") or (os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY")))
    print("Kaggle auth", "found (value not printed)" if ok else "missing"); return ok
def http_get(url, out, retries=4):
    for k in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 research-notebook"})
            with urllib.request.urlopen(req, timeout=600) as r, open(out, "wb") as f:
                first = r.read(1 << 16)
                if first[:15].lower().startswith(b"<!doctype html") or first[:6].lower().startswith(b"<html") or b"<html" in first[:512].lower():
                    raise RuntimeError("HTML returned instead of data")
                f.write(first); shutil.copyfileobj(r, f, 1 << 22)
            return out
        except Exception as e:
            print(f"  retry {k+1}/{retries}: {type(e).__name__}: {str(e)[:150]}"); time.sleep(2 ** k)
            if "HTML returned" in str(e): break
    if Path(out).exists(): Path(out).unlink()
    return None
def find_links(page_url, pattern):
    """fetch an HTML page and return absolute links matching pattern (used for pages whose file URLs may change)."""
    try:
        req = urllib.request.Request(page_url, headers={"User-Agent": "Mozilla/5.0 research-notebook"})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        links = re.findall(r'href=["\']([^"\']+)["\']', html, re.I)
        return [urllib.parse.urljoin(page_url, l) for l in links if re.search(pattern, l, re.I)]
    except Exception as e:
        print(f"  page fetch failed {page_url}: {type(e).__name__}"); return []
import urllib.parse
def manual_files(ds, pattern):
    d = MANUAL / ds; d.mkdir(parents=True, exist_ok=True)
    return sorted([p for p in d.rglob("*") if p.is_file() and re.search(pattern, p.name, re.I)])
KAGGLE_OK = False if (LOCAL_DUMMY or MODE != "PREP") else kaggle_auth()
TIMES["B1"] = 0.0


# %% [markdown]
# ## B2 · Datasets: registry, synthetic raw files in the real layouts (LOCAL_DUMMY), loaders, compact time-ordered caches (PREP, CPU only)
# Each cache holds: `t` (seconds, float64), `day`, `y` (0 benign / 1 attack), `fam` (attack family), float32 features. Identifiers (IP addresses, source ports, protocol, flow IDs, timestamps) are never features.

# %%
_tb = time.time()
DSREG = {
    "cic17":  dict(name="CICIDS-2017 (original CICFlowMeter labels)", route="HF mirror https://huggingface.co/datasets/bencorn/CICIDS2017/resolve/main/csvs/GeneratedLabelledFlows.zip (284 MB; UNB CIC original behind a form at https://www.unb.ca/cic/datasets/ids-2017.html)",
                   licence="UNB CIC terms: free for research, cite Sharafaldin et al., ICISSP 2018", approx_total=2_830_743,
                   train_days=["Monday", "Tuesday", "Wednesday"], test_days=["Thursday", "Friday"]),
    "cic17c": dict(name="CICIDS-2017 corrected (Engelen et al., IEEE SPW/WTMC 2021)", route="https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html (page parsed for CSV/ZIP links) or manual drop MI10_P17/manual/cic17c/",
                   licence="research use; cite Engelen, Rimmer & Joosen, IEEE SPW 2021", approx_total=2_100_000,
                   train_days=["Monday", "Tuesday", "Wednesday"], test_days=["Thursday", "Friday"]),
    "unsw":   dict(name="UNSW-NB15 (full CSV 1-4, 2,540,044 records, Stime timestamps)", route="Kaggle mrwellsdavid/unsw-nb15 (UNSW-NB15_1..4.csv) or UNSW SharePoint via https://research.unsw.edu.au/projects/unsw-nb15-dataset (manual drop MI10_P17/manual/unsw/)",
                   licence="free for academic research; commercial use by agreement; cite Moustafa & Slay, MilCIS 2015", approx_total=2_540_044, tz_h=11),
}
CIC_FILES = {"Monday": ["Monday-WorkingHours.pcap_ISCX.csv"], "Tuesday": ["Tuesday-WorkingHours.pcap_ISCX.csv"], "Wednesday": ["Wednesday-workingHours.pcap_ISCX.csv"],
             "Thursday": ["Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv", "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv"],
             "Friday": ["Friday-WorkingHours-Morning.pcap_ISCX.csv", "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv", "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"]}
UNSW_COLS = ["srcip", "sport", "dstip", "dsport", "proto", "state", "dur", "sbytes", "dbytes", "sttl", "dttl", "sloss", "dloss", "service", "Sload", "Dload", "Spkts",
             "Dpkts", "swin", "dwin", "stcpb", "dtcpb", "smeansz", "dmeansz", "trans_depth", "res_bdy_len", "Sjit", "Djit", "Stime", "Ltime", "Sintpkt", "Dintpkt",
             "tcprtt", "synack", "ackdat", "is_sm_ips_ports", "ct_state_ttl", "ct_flw_http_mthd", "is_ftp_login", "ct_ftp_cmd", "ct_srv_src", "ct_srv_dst",
             "ct_dst_ltm", "ct_src_ltm", "ct_src_dport_ltm", "ct_dst_sport_ltm", "ct_dst_src_ltm", "attack_cat", "Label"]
ID_RE = re.compile(r"^(flow ?id|src ?ip|source ?ip|dst ?ip|destination ?ip|src ?port|source ?port|protocol|timestamp|label|attempted.*|id|unnamed.*)$", re.I)

# ---------- synthetic raw files in the real layouts (LOCAL_DUMMY only; plumbing test, never results) ----------
def _dummy_stream(n, nfeat, rng, days, t0s, fams):
    rows = []
    for d, t0 in zip(days, t0s):
        t = t0 + np.sort(rng.uniform(0, 3 * 3600, n)); y = np.zeros(n, int); fam = np.array(["BENIGN"] * n, dtype=object)
        for f_ in fams.get(d, []):                      # each attack recurs in several short bursts during the day (so it can be split by blocks)
            for _ in range(3):
                s = rng.integers(0, n - 8); y[s:s + 6] = 1; fam[s:s + 6] = f_
        base = rng.normal(0, 1, (n, nfeat)).cumsum(0) * 0.1 + rng.normal(0, 1, (n, nfeat)); base[y == 1] += 1.5
        rows.append((d, t, y, fam, np.abs(base) * 100))
    return rows
def make_dummy_raw(ds):
    rng = np.random.default_rng(abs(hash(ds)) % 2**32); n = 40
    if ds in ("cic17", "cic17c"):
        fams = {"Tuesday": ["FTP-Patator"], "Wednesday": ["DoS Hulk"], "Thursday": ["Web Attack \x96 Brute Force"], "Friday": ["PortScan"]}
        t0s = [pd.Timestamp(f"2017-07-0{i+3} 12:00").timestamp() for i in range(5)]
        rows = _dummy_stream(n, 12, rng, list(CIC_FILES), t0s, fams)
        feats = [" Destination Port"] + [f" Feat {i}" for i in range(11)]
        if ds == "cic17":
            zp = MANUAL / "cic17" / "GeneratedLabelledFlows.zip"; zp.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zp, "w") as zf:
                for d, t, y, fam, X in rows:
                    ts = pd.to_datetime(t, unit="s")
                    tstr = [f"{x.day}/{x.month}/{x.year} {x.hour - 12 if x.hour > 12 else x.hour}:{x.minute:02d}" for x in ts]   # 12-h clock without AM/PM, as in the real files
                    df = pd.DataFrame(X, columns=feats); df.insert(0, " Timestamp", tstr); df.insert(0, " Protocol", 6); df.insert(0, " Source Port", rng.integers(1024, 65000, n))
                    df.insert(0, " Destination IP", "192.168.10.50"); df.insert(0, " Source IP", "172.16.0.1"); df.insert(0, "Flow ID", "x"); df[" Label"] = fam
                    df.loc[3, " Feat 2"] = np.inf
                    for k_, fn in enumerate(CIC_FILES[d]):
                        zf.writestr(f"TrafficLabelling/{fn}", df.iloc[k_::len(CIC_FILES[d])].to_csv(index=False).encode("latin-1", "replace"))
        else:
            d0 = MANUAL / "cic17c"; d0.mkdir(parents=True, exist_ok=True)
            for d, t, y, fam, X in rows:
                df = pd.DataFrame(X, columns=[c.strip().replace("Destination", "Dst") for c in feats]); df.insert(0, "Timestamp", pd.to_datetime(t, unit="s").strftime("%Y-%m-%d %H:%M:%S.%f"))
                df.insert(0, "Src IP", "172.16.0.1"); df.insert(0, "Flow ID", "x"); df.insert(0, "id", np.arange(n))
                lab = fam.copy(); lab[(y == 1) & (rng.random(n) < 0.2)] = "DoS Hulk - Attempted"; df["Label"] = lab
                df.to_csv(d0 / f"{d.lower()}.csv", index=False)
    elif ds == "unsw":
        d0 = MANUAL / "unsw"; d0.mkdir(parents=True, exist_ok=True)
        rows = _dummy_stream(2 * n, 40, rng, ["d1", "d2"], [1421927414, 1424262067], {"d1": ["Exploits", "Fuzzers"], "d2": ["Exploits", "Fuzzers"]})
        allr = []
        for d, t, y, fam, X in rows:
            for i in range(len(t)):
                r = ["59.166.0.0", 1390, "149.171.126.6", 53, "udp", "CON", *X[i, :7].round(3), "dns", *X[i, 7:21].round(3), int(t[i]), int(t[i]) + 1, *X[i, 21:40].round(3)]
                allr.append(r[:47] + [("" if y[i] == 0 else fam[i]), int(y[i])])
        df = pd.DataFrame(allr); h = len(df) // 2
        df.iloc[:h].to_csv(d0 / "UNSW-NB15_1.csv", index=False, header=False); df.iloc[h:].to_csv(d0 / "UNSW-NB15_2.csv", index=False, header=False)

# ---------- acquisition (one archive at a time) ----------
def acquire(ds):
    """returns a list of raw files (zip/csv) for ds, or [] if unavailable."""
    if LOCAL_DUMMY:
        if not manual_files(ds, r"\.(zip|csv)$"): make_dummy_raw(ds)
        return manual_files(ds, r"\.(zip|csv)$")
    got = manual_files(ds, r"\.(zip|csv)$")
    if got: print(f"  {ds}: using manual drop {[g.name for g in got][:6]}"); return got
    dest = RAW / ds; dest.mkdir(parents=True, exist_ok=True)
    if ds == "cic17":
        out = http_get("https://huggingface.co/datasets/bencorn/CICIDS2017/resolve/main/csvs/GeneratedLabelledFlows.zip", dest / "GeneratedLabelledFlows.zip")
        return [out] if out else []
    if ds == "cic17c":
        links = [l for l in find_links("https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html", r"\.(zip|csv|tar\.gz)$") if re.search(r"2017|cicids|dataset", l, re.I)]
        print(f"  cic17c candidate links: {links[:8]}"); files = []
        for l in links[:8]:
            o = http_get(l, dest / Path(urllib.parse.urlparse(l).path).name)
            if o: files.append(o)
        return files
    if ds == "unsw" and KAGGLE_OK:
        try:
            import kagglehub; pth = Path(kagglehub.dataset_download("mrwellsdavid/unsw-nb15"))
            f = sorted(pth.rglob("UNSW-NB15_[1-4].csv")); print(f"  unsw kaggle files: {[x.name for x in f]}")
            if len(f) == 4: return f
        except Exception as e: print("  kagglehub UNSW-NB15 failed:", type(e).__name__)
    return []

# ---------- parsers -> standard frame (t, day, y, fam, features) ----------
def _iter_csv(files, **kw):
    for f in files:
        f = Path(f)
        if f.suffix.lower() == ".zip":
            with zipfile.ZipFile(f) as zf:
                for n in sorted(zf.namelist()):
                    if n.lower().endswith(".csv"):
                        with zf.open(n) as fh:
                            for ch in pd.read_csv(fh, chunksize=500_000, low_memory=False, encoding="latin-1", **kw): yield Path(n).name, ch
        elif f.suffix.lower() == ".csv":
            for ch in pd.read_csv(f, chunksize=500_000, low_memory=False, encoding="latin-1", **kw): yield f.name, ch
def _numeric(df, cols):
    X = np.array(df[cols].apply(pd.to_numeric, errors="coerce").to_numpy(np.float32), copy=True); X[~np.isfinite(X)] = np.nan; return X
def _day_from_name(n):
    for d in CIC_FILES:
        if d.lower() in n.lower(): return d
    return None
def parse(ds, files):
    frames, feat_names, row0 = [], None, 0
    for name, ch in (_iter_csv(files) if ds != "unsw" else _iter_csv(files, header=None)):
        if ds in ("cic17", "cic17c"):
            ch.columns = [str(c).strip() for c in ch.columns]
            lab = next((c for c in ch.columns if c.lower() == "label"), None); tcol = next((c for c in ch.columns if c.lower() == "timestamp"), None)
            if lab is None or tcol is None: raise RuntimeError(f"{ds}/{name}: no Label or Timestamp column — the ladder needs timestamps")
            ch = ch[ch[lab].notna()]
            lbl = ch[lab].astype(str).str.replace(r"[^\x20-\x7e]", "-", regex=True).str.strip()
            fam = lbl.str.replace(r"\s*-\s*Attempted$", "", regex=True); attempted = np.array(lbl.str.contains("Attempted", case=False).to_numpy(), copy=True)
            ts = pd.to_datetime(ch[tcol].astype(str), format="mixed", dayfirst=(ds == "cic17"), errors="coerce")
            if ds == "cic17":     # original files use a 12-h clock without AM/PM: afternoon hours appear as 1..6
                hrs = np.array(ts.dt.hour.to_numpy(), copy=True); ts = ts + pd.to_timedelta(np.where(hrs < 7, 12, 0), unit="h")
            day = _day_from_name(name)
            day_s = np.array([day] * len(ch), dtype=object) if day else np.array(ts.dt.day_name().to_numpy(), dtype=object)
            feats = [c for c in ch.columns if not ID_RE.match(c) and c not in (lab, tcol)]
            y = np.array((fam.str.upper() != "BENIGN").to_numpy(), dtype=np.int8)
            if ds == "cic17c" and ATTEMPTED_AS == "benign": y[attempted] = 0; fam = fam.where(~attempted, "BENIGN")
            keep = np.array(ts.notna().to_numpy(), copy=True)
            if ds == "cic17c" and ATTEMPTED_AS == "drop": keep &= ~attempted
            t = (ts - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy(np.float64) + (np.arange(len(ch)) + row0) * 1e-6   # unit-safe (pandas 2/3)     # sub-second tie-break by file order
            fr = dict(t=t[keep], day=day_s[keep], y=y[keep], fam=np.asarray(fam.to_numpy(), dtype=object)[keep], X=_numeric(ch, feats)[keep], feats=feats)
        else:
            ch.columns = UNSW_COLS[:ch.shape[1]]
            t = pd.to_numeric(ch["Stime"], errors="coerce").to_numpy(np.float64) + (np.arange(len(ch)) + row0) * 1e-6
            fam = ch["attack_cat"].fillna("").astype(str).str.strip().replace({"": "Normal", "Backdoors": "Backdoor"})
            y = np.array(pd.to_numeric(ch["Label"], errors="coerce").fillna(0).astype(np.int8).to_numpy(), copy=True)
            ch = ch.copy()
            for c in ("proto", "state", "service"):      # label-free fixed codes (hash of the category string)
                ch[c] = ch[c].astype(str).str.strip().str.lower().map(lambda s: int(hashlib.md5(s.encode()).hexdigest()[:6], 16) % 997)
            ch["dsport"] = pd.to_numeric(ch["dsport"], errors="coerce")
            feats = [c for c in UNSW_COLS if c not in ("srcip", "sport", "dstip", "Stime", "Ltime", "attack_cat", "Label")]
            day = np.array(pd.to_datetime(np.nan_to_num(t) + 3600 * DSREG[ds]["tz_h"], unit="s").strftime("%Y-%m-%d"), dtype=object)
            keep = np.isfinite(t); fr = dict(t=t[keep], day=day[keep], y=y[keep], fam=np.asarray(fam.to_numpy(), dtype=object)[keep], X=_numeric(ch, feats)[keep], feats=feats)
        if feat_names is None: feat_names = fr["feats"]
        elif fr["feats"] != feat_names:
            idx = [fr["feats"].index(c) if c in fr["feats"] else None for c in feat_names]
            fr["X"] = np.stack([fr["X"][:, i] if i is not None else np.full(len(fr["X"]), np.nan, np.float32) for i in idx], 1)
        row0 += len(ch); frames.append(fr)
    if not frames: return None
    t = np.concatenate([f["t"] for f in frames]); o = np.argsort(t, kind="stable")
    df = pd.DataFrame(np.concatenate([f["X"] for f in frames])[o], columns=[f"f{i}" for i in range(len(feat_names))])
    df.insert(0, "fam", np.concatenate([f["fam"] for f in frames])[o].astype(str)); df.insert(0, "y", np.concatenate([f["y"] for f in frames])[o])
    df.insert(0, "day", np.concatenate([f["day"] for f in frames])[o].astype(str)); df.insert(0, "t", t[o])
    return df, feat_names
def build_cache(ds):
    cp = CACHE / f"{ds}.parquet"
    if cp.exists(): return True
    files = acquire(ds)
    if not files: status(f"{ds}: NOT AVAILABLE (route: {DSREG[ds]['route']}). Drop the raw file(s) into {MANUAL / ds} and re-run PREP."); return False
    res = parse(ds, files)
    if res is None: status(f"{ds}: parse produced no rows"); return False
    df, feats = res
    tmp = Path("/tmp") / f"p17_{ds}.parquet"; df.to_parquet(tmp, index=False); shutil.copyfile(tmp, cp); tmp.unlink()
    (CACHE / f"{ds}.json").write_text(json.dumps(dict(features=feats, rows=len(df), files=[str(Path(f).name) for f in files], built=time.ctime())))
    if not LOCAL_DUMMY and not str(files[0]).startswith(str(MANUAL)) and RAW in Path(files[0]).parents:
        for f in files:
            try: Path(f).unlink()
            except OSError: pass
    status(f"{ds}: cache {len(df):,} flows, {len(feats)} features, {df.day.nunique()} days, attack fraction {df.y.mean():.3f}")
    return True
def md_table(df):
    if df is None or len(df) == 0: return "_none_"
    rows = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    for _, r_ in df.iterrows(): rows.append("| " + " | ".join(f"{v:.4f}" if isinstance(v, (float, np.floating)) else str(v) for v in r_.values) + " |")
    return "\n".join(rows)
def prep_report():
    rows = []
    for ds in DSREG:
        cp = CACHE / f"{ds}.parquet"
        if not cp.exists(): rows.append(dict(dataset=ds, available=False, route=DSREG[ds]["route"])); continue
        d = pd.read_parquet(cp, columns=["t", "day", "y", "fam"]); meta = json.loads((CACHE / f"{ds}.json").read_text())
        rows.append(dict(dataset=ds, available=True, flows=len(d), features=len(meta["features"]), days=d.day.nunique(), attack_frac=round(float(d.y.mean()), 4),
                         families=d.fam.nunique(), t_monotone=bool(np.all(np.diff(d.t.values) >= 0)), route=DSREG[ds]["route"]))
        save_csv(d.groupby(["day", "fam"]).size().rename("flows").reset_index(), SUB["data_audit"] / f"{ds}_day_family_counts.csv")
    R = pd.DataFrame(rows); save_csv(R, SUB["data_audit"] / "prep_report.csv")
    prov = ["# DATA_PROVENANCE (Paper 17)", f"run {time.ctime()} | mode {MODE} | account {RUN_ACCOUNT} | LOCAL_DUMMY={LOCAL_DUMMY}", ""]
    for ds, r in DSREG.items(): prov.append(f"- **{ds}** {r['name']}: route {r['route']}; licence/citation: {r['licence']}")
    prov += ["", "CERNET-2020 (base paper) is not public and is not used. NetFlow sets are not used in Paper 17 (cross-dataset work belongs to Paper 18).", "", md_table(R)]
    save_text("\n".join(prov), SUB["data_audit"] / "DATA_PROVENANCE.md"); return R

if MODE == "PREP":
    KAGGLE_OK = False if LOCAL_DUMMY else kaggle_auth()
    for ds in P["datasets"]:
        try: build_cache(ds)
        except Exception as e: status(f"{ds}: PREP failed ({type(e).__name__}: {str(e)[:200]})")
    R = prep_report(); TIMES["PREP"] = time.time() - _tb
    missing = [f for f in ["data_audit/prep_report.csv", "data_audit/DATA_PROVENANCE.md"] if not (OUT / f).exists()] + [f"data_cache/{d}.parquet" for d in REQUIRED_FULL if not (CACHE / f"{d}.parquet").exists()]
    status(f"DONE PREP: caches {int(R.available.sum())}/{len(R)} | optional missing: {[d for d in R.dataset[~R.available] if d not in REQUIRED_FULL]} | missing outputs: {missing or 'none'}")
    raise SystemExit(0)
TIMES["B2_datasets"] = time.time() - _tb

# %% [markdown]
# ## B3 · Load caches (GPU modes read only the cache; a missing cache is built inline only for the small CSV sets; a missing required set stops FULL early)

# %%
_tb = time.time(); DS = {}
for ds in P["datasets"]:
    cp = CACHE / f"{ds}.parquet"
    if not cp.exists():
        KAGGLE_OK = False if LOCAL_DUMMY else kaggle_auth()
        try: build_cache(ds)
        except Exception as e: status(f"{ds}: inline cache build failed ({type(e).__name__}: {str(e)[:150]})")
    if not cp.exists():
        if MODE == "FULL_PAPER_RUN" and ds in REQUIRED_FULL and not LOCAL_DUMMY:
            raise RuntimeError(f"{ds} cache missing; run PREP first (or drop the raw files in {MANUAL / ds}). Stopping early so the job can be re-queued.")
        status(f"{ds}: unavailable, skipped in this mode"); continue
    d = pd.read_parquet(cp); meta = json.loads((CACHE / f"{ds}.json").read_text()); fc = [c for c in d.columns if re.fullmatch(r"f\d+", c)]
    DS[ds] = dict(t=d.t.to_numpy(np.float64), day=d.day.to_numpy(str), y=d.y.to_numpy(np.int64), fam=d.fam.to_numpy(str), X=np.ascontiguousarray(d[fc].to_numpy(np.float32)), feats=meta["features"])
    status(f"{ds}: {len(d):,} flows x {len(fc)} features | days {sorted(set(DS[ds]['day']))[:7]} | attack {DS[ds]['y'].mean():.3f}")
    del d
if not DS: raise RuntimeError("No dataset available. Run PREP first.")
prep_report()
TIMES["B3_load"] = time.time() - _tb

# %% [markdown]
# ## B4 · Evaluation universe (same attack mix in every rung), preprocessing, the rungs, window labels and measured train/test overlap

# %%
def block_ids(ds, block_s):
    """block id per flow: (day, floor((t - first flow of that day) / block_s)) encoded as one integer."""
    d = DS[ds]; day_code = pd.factorize(d["day"])[0].astype(np.int64)
    t0 = pd.Series(d["t"]).groupby(day_code).transform("min").to_numpy()
    return day_code * 1_000_000 + np.floor((d["t"] - t0) / block_s).astype(np.int64), day_code
UNIV = {}
def universe(ds):
    """flows kept in every rung: benign + attack families with >= UNIV_MIN_FLOWS flows spread over >= UNIV_MIN_BLOCKS time blocks."""
    if ds in UNIV: return UNIV[ds]
    d = DS[ds]; b, _ = block_ids(ds, P["block_s"]); rows = []; keep_f = set()
    for f_, g in pd.DataFrame({"fam": d["fam"], "y": d["y"], "b": b}).groupby("fam"):
        ok = bool(g.y.iloc[0] == 0) or (len(g) >= GATES["UNIV_MIN_FLOWS"] and g.b.nunique() >= GATES["UNIV_MIN_BLOCKS"])
        rows.append(dict(dataset=ds, family=f_, flows=len(g), blocks=int(g.b.nunique()), days=int(pd.Series(d["day"][g.index]).nunique()), attack=bool(g.y.iloc[0] == 1), in_universe=ok))
        if ok: keep_f.add(f_)
    U = np.where(np.isin(d["fam"], list(keep_f)))[0]; UNIV[ds] = U
    return U, pd.DataFrame(rows)
UNIV_TAB = []
for ds in list(DS):
    U, tab = universe(ds); UNIV[ds] = U; UNIV_TAB.append(tab)
    status(f"{ds}: universe {len(U):,}/{len(DS[ds]['t']):,} flows; families dropped (cannot be split by time blocks): {list(tab[~tab.in_universe].family)}")
save_csv(pd.concat(UNIV_TAB), SUB["data_audit"] / "universe.csv")

def fit_prep(X):
    """constant-feature removal + mean imputation + min-max scaling (base paper order), fitted on X."""
    with np.errstate(all="ignore"):
        mu = np.nanmean(X, 0); lo = np.nanmin(X, 0); hi = np.nanmax(X, 0)
    keep = np.isfinite(mu) & (hi > lo)
    return dict(keep=keep, mu=np.nan_to_num(mu[keep]).astype(np.float32), lo=np.nan_to_num(lo[keep]).astype(np.float32), rng=np.maximum(hi[keep] - lo[keep], 1e-12).astype(np.float32))
def apply_prep(pp, X):
    Z = np.array(X[:, pp["keep"]], copy=True); m = np.isnan(Z)
    if m.any(): Z[m] = np.take(pp["mu"], np.where(m)[1])
    return ((Z - pp["lo"]) / pp["rng"]).astype(np.float32)
def windows_of(idx_sorted, L=WIN_LEN):
    """windows of L consecutive flows (stride 1) within a time-ordered partition; returns (n, L) flow indices (built lazily by index, never as feature copies)."""
    if len(idx_sorted) < L: return np.zeros((0, L), np.int64)
    return np.lib.stride_tricks.sliding_window_view(np.asarray(idx_sorted), L)[::STRIDE].copy()
def win_label(ds, W, rule):
    y = DS[ds]["y"]; return y[W[:, -1]] if rule == "last" else y[W].max(1)
_R2CACHE = {}
def r2_assignment(ds, seed, block_s):
    """within-day block assignment: ~TEST_FRAC of each day's blocks to test; best of 500 random draws for balanced per-family test shares."""
    key = (ds, seed, block_s)
    if key in _R2CACHE: return _R2CACHE[key]
    d = DS[ds]; U = UNIV[ds]; b, dc = block_ids(ds, block_s); bu = b[U]
    ub, inv = np.unique(bu, return_inverse=True); bday = ub // 1_000_000
    fams = [f_ for f_ in np.unique(d["fam"][U]) if d["y"][U][d["fam"][U] == f_][0] == 1]
    C = np.stack([np.bincount(inv[d["fam"][U] == f_], minlength=len(ub)) for f_ in fams]) if fams else np.zeros((0, len(ub)))
    rng = np.random.default_rng(seed + 1000); best, best_m = 9, None
    for _ in range(500):
        m = np.zeros(len(ub), bool)
        for dd in np.unique(bday):
            ii = np.where(bday == dd)[0]; m[rng.choice(ii, max(1, int(round(TEST_FRAC * len(ii)))), replace=False)] = True
        sh = C[:, m].sum(1) / np.maximum(C.sum(1), 1) if len(C) else np.zeros(0)
        sc = float(np.max(np.abs(sh - TEST_FRAC))) if len(sh) else 0.0
        if sc < best: best, best_m, best_sh = sc, m.copy(), sh
        if best <= 0.05: break
    res = (best_m[inv], dict(zip(fams, np.round(best_sh, 3))) if fams else {}, best); _R2CACHE[key] = res; return res
def make_rung(ds, rung, seed, block_s=None):
    """returns train windows and test windows (flow-index matrices) over the evaluation universe."""
    d = DS[ds]; U = UNIV[ds]; rng = np.random.default_rng(seed); block_s = block_s or P["block_s"]
    if rung in ("R0", "R0g"):                           # random flow split, windows within each partition (base protocol); R0g differs only in preprocessing fit
        te = rng.random(len(U)) < TEST_FRAC; return windows_of(U[~te]), windows_of(U[te])
    if rung.startswith("R1_k"):                         # windows over the whole stream, split in contiguous chunks of k windows
        k = int(rung.split("_k")[1]); W = windows_of(U); ch = np.arange(len(W)) // k
        tch = rng.random(ch.max() + 1 if len(ch) else 0) < TEST_FRAC; te = tch[ch] if len(ch) else np.zeros(0, bool)
        return W[~te], W[te]
    if rung == "R2":                                    # within-day chronological blocks + purge (>= WIN_LEN flows and >= purge_s seconds)
        te, _, _ = r2_assignment(ds, seed, block_s); pos = np.arange(len(U)); tp = pos[te]; trp = pos[~te]
        if len(tp):
            j = np.searchsorted(tp, trp); near = np.minimum(np.abs(trp - tp[np.clip(j - 1, 0, len(tp) - 1)]), np.abs(tp[np.clip(j, 0, len(tp) - 1)] - trp))
            tt = d["t"][U][te]; jt = np.searchsorted(tt, d["t"][U][trp])
            gap = np.minimum(np.abs(d["t"][U][trp] - tt[np.clip(jt - 1, 0, len(tt) - 1)]), np.abs(tt[np.clip(jt, 0, len(tt) - 1)] - d["t"][U][trp]))
            trp = trp[(near >= P["purge_flows"]) & (gap >= P["purge_s"])]
        return windows_of(U[trp]), windows_of(U[tp])
    if rung == "R3":                                    # day-held-out: time + novel attacks (descriptive; P18 owns the unseen-family question)
        if "train_days" in DSREG[ds]: trd = DSREG[ds]["train_days"]
        else: days = sorted(set(d["day"][U])); trd = days[:max(1, len(days) // 2)]
        m = np.isin(d["day"][U], trd); return windows_of(U[m]), windows_of(U[~m])
    if rung == "R2FS":                                  # v2.4 gap sweep: family-stratified within-day blocks over the sweep universe, same purge as R2
        Us = sweep_universe(ds); te = r2fs_assignment(ds, seed, block_s)[0]; trp, tp = _purged_positions(ds, Us, te)
        return windows_of(Us[trp]), windows_of(Us[tp])
    raise ValueError(rung)
# ---- v2.4 R2FS (pre-declared design change, 14 Nov 2026; GATE_CHANGELOG): family-stratified block assignment for the temporal-gap sweep ----
FS_ON = P.get("sweep_assign", "fs") == "fs"
_BID = {}
def _bid(ds, block_s):
    if (ds, block_s) not in _BID: _BID[(ds, block_s)] = block_ids(ds, block_s)[0]
    return _BID[(ds, block_s)]
def _splittable(c, m):
    """True if some set of whole blocks (flow counts c) holds between m and sum(c) - m flows (exact: prefix sums, single blocks, then subset-sum DP)."""
    c = np.sort(np.asarray(c, np.int64)); c = c[c > 0]; tot = int(c.sum())
    if len(c) < 2 or tot < 2 * m: return False
    ps = np.cumsum(c)[:-1]
    if np.any((ps >= m) & (ps <= tot - m)) or np.any((c >= m) & (c <= tot - m)): return True
    reach = np.zeros(tot + 1, bool); reach[0] = True
    for v in c: reach[v:] |= reach[:-v].copy()
    return bool(reach[m:tot - m + 1].any())
def sweep_blocks(): return sorted(set(int(b) for b in GATES["H4_GAP_BLOCKS"]) | set(int(b) for b in P.get("block_sweep", [])))
SWEEP_U, SWEEP_U_TAB = {}, {}
def sweep_universe(ds):
    """block_s=300 universe minus attack families that whole blocks cannot split (>= MIN_FLOWS on each side) at EVERY sweep block size; fixed across block sizes."""
    if ds in SWEEP_U: return SWEEP_U[ds]
    d = DS[ds]; U = UNIV[ds]; famU = d["fam"][U]; yU = d["y"][U]; keep, rows = [], []
    for f_ in np.unique(famU):
        sel = famU == f_
        if yU[sel][0] == 0: keep.append(f_); continue
        r = dict(dataset=ds, family=f_, flows=int(sel.sum())); ok = True
        for b in sweep_blocks():
            cnt = np.unique(_bid(ds, b)[U][sel], return_counts=True)[1]; sp = _splittable(cnt, R2FS["MIN_FLOWS"])
            r[f"blocks_{b}s"] = len(cnt); r[f"largest_block_share_{b}s"] = round(float(cnt.max() / cnt.sum()), 3); r[f"splittable_{b}s"] = sp; ok = ok and sp
        r["in_sweep_universe"] = ok; rows.append(r)
        if ok: keep.append(f_)
    SWEEP_U[ds] = U[np.isin(famU, keep)]; SWEEP_U_TAB[ds] = pd.DataFrame(rows)
    return SWEEP_U[ds]
_FSCACHE = {}
def r2fs_assignment(ds, seed, block_s):
    """family-first within-day block assignment over the sweep universe. Returns (test mask over sweep_universe(ds), {family: test share}, max |share - TEST_FRAC|, violations)."""
    key = (ds, seed, block_s)
    if key in _FSCACHE: return _FSCACHE[key]
    d = DS[ds]; U = sweep_universe(ds); ub, inv = np.unique(_bid(ds, block_s)[U], return_inverse=True); bday = ub // 1_000_000
    famU = d["fam"][U]; fams = sorted(set(famU[d["y"][U] == 1]))
    C = np.stack([np.bincount(inv[famU == f_], minlength=len(ub)) for f_ in fams]).astype(np.int64) if fams else np.zeros((0, len(ub)), np.int64)
    tot = C.sum(1); M = R2FS["MIN_FLOWS"]; rng = np.random.default_rng([R2FS["RNG_BASE"], int(seed), int(block_s)])
    fam_blocks = [np.where(C[i] > 0)[0] for i in range(len(fams))]; att_block = C.sum(0) > 0
    day_ix = [np.where(bday == dd)[0] for dd in np.unique(bday)]; best = None
    for _ in range(R2FS["DRAWS"]):
        m = np.zeros(len(ub), bool); tc = np.zeros(len(fams), np.int64)
        for i in rng.permutation(len(fams)):                  # 1) family-first: random blocks of the family to test until >= M test flows, never < M left in training
            while tc[i] < M:
                fb = fam_blocks[i]; ok = np.all((tot - tc)[:, None] - C[:, fb] >= M, axis=0) & ~m[fb]
                if not ok.any(): break
                j = rng.choice(fb[ok]); m[j] = True; tc += C[:, j]
        for ii in day_ix:                                     # 2) fill each day's quota (round(TEST_FRAC x blocks), >= 1) with random blocks under the same constraint
            need = max(1, int(round(TEST_FRAC * len(ii)))) - int(m[ii].sum())
            for j in rng.permutation(ii[~m[ii]]):
                if need <= 0: break
                if att_block[j] and not np.all(tot - tc - C[:, j] >= M): continue
                m[j] = True; tc += C[:, j]; need -= 1
        tr = tot - tc; viol = int(np.sum((tc < M) | (tr < M))); sh = tc / np.maximum(tot, 1)
        dev = float(np.max(np.abs(sh - TEST_FRAC))) if len(fams) else 0.0
        if best is None or (viol, dev) < (best[0], best[1]): best = (viol, dev, m.copy(), sh)
        if viol == 0 and dev <= R2FS["STOP_DEV"]: break
    viol, dev, m, sh = best
    res = (m[inv], dict(zip(fams, np.round(sh, 3))), dev, viol); _FSCACHE[key] = res; return res
def _purged_positions(ds, U, te):
    """same purge as R2 (training flows within purge_flows flows or purge_s seconds of any test flow are removed); positions into U."""
    d = DS[ds]; pos = np.arange(len(U)); tp = pos[te]; trp = pos[~te]
    if len(tp):
        j = np.searchsorted(tp, trp); near = np.minimum(np.abs(trp - tp[np.clip(j - 1, 0, len(tp) - 1)]), np.abs(tp[np.clip(j, 0, len(tp) - 1)] - trp))
        tt = d["t"][U][te]; jt = np.searchsorted(tt, d["t"][U][trp])
        gap = np.minimum(np.abs(d["t"][U][trp] - tt[np.clip(jt - 1, 0, len(tt) - 1)]), np.abs(tt[np.clip(jt, 0, len(tt) - 1)] - d["t"][U][trp]))
        trp = trp[(near >= P["purge_flows"]) & (gap >= P["purge_s"])]
    return trp, tp
def r2fs_family_counts(dss, seeds, blocks):
    """per (dataset, seed, block size, kept attack family): test/train flows and windows, expected test windows after the cap, same-family median gap. Written BEFORE any sweep training."""
    rows = []
    for ds in [x for x in dss if x in DS]:
        d = DS[ds]; Us = sweep_universe(ds); fams = sorted(set(d["fam"][Us][d["y"][Us] == 1]))
        for b in blocks:
            for seed in seeds:
                te, sh, dev, viol = r2fs_assignment(ds, seed, b); trp, tp = _purged_positions(ds, Us, te)
                te_f, tr_f = Us[tp], Us[trp]; te_last, tr_last = te_f[WIN_LEN - 1:], tr_f[WIN_LEN - 1:]
                assert not np.intersect1d(te_f, tr_f).size, "R2FS: a flow is in both train and test"
                capf = min(1.0, P["cap_test"] / max(len(te_last), 1)); fte = pd.Series(d["fam"][te_last]).value_counts(); ftr = pd.Series(d["fam"][tr_last]).value_counts()
                fam_te, fam_tr = d["fam"][te_f], d["fam"][tr_f]
                for f_ in fams:
                    tt = d["t"][te_f[fam_te == f_]]; rt = np.sort(d["t"][tr_f[fam_tr == f_]])
                    if len(tt) and len(rt):
                        jj = np.searchsorted(rt, tt); fg = np.minimum(np.abs(tt - rt[np.clip(jj - 1, 0, len(rt) - 1)]), np.abs(rt[np.clip(jj, 0, len(rt) - 1)] - tt)); fg = float(np.median(fg))
                    else: fg = np.nan
                    ew = float(fte.get(f_, 0)) * capf
                    rows.append(dict(dataset=ds, seed=seed, block_s=b, family=f_, test_flows=len(tt), train_flows_after_purge=len(rt), test_windows=int(fte.get(f_, 0)),
                                     exp_test_windows_capped=round(ew, 1), train_windows=int(ftr.get(f_, 0)), test_share=sh.get(f_, np.nan), max_share_dev=round(dev, 3), violations=viol,
                                     n_test_windows=len(te_last), test_attack_frac=round(float(d["y"][te_last].mean()), 4) if len(te_last) else np.nan, same_family_median_gap_s=fg,
                                     ok=bool(ew >= R2FS["EXP_MIN_WIN"] and int(ftr.get(f_, 0)) > 0)))
    return pd.DataFrame(rows)
FS_CHECK = None
if FS_ON and MODE not in ("PREP",) and P.get("block_sweep"):
    _tb = time.time(); _sds = [x for x in P.get("sweep_ds", ["cic17"]) if x in DS]; _sseeds = P["seeds"] if P.get("sweep_all_seeds") else [0]
    FSC = r2fs_family_counts(_sds, _sseeds, P["block_sweep"]); save_csv(FSC, SUB["tables"] / "gap_sweep_family_counts.csv")
    save_csv(pd.concat([SWEEP_U_TAB[x] for x in _sds if x in SWEEP_U_TAB]) if _sds else pd.DataFrame(), SUB["data_audit"] / "sweep_universe.csv")
    _chk = []
    for x in _sds:
        h = FSC[FSC.dataset == x]; kept = sorted(h.family.unique()); dropped = SWEEP_U_TAB[x].loc[~SWEEP_U_TAB[x].in_sweep_universe, "family"].tolist() if len(SWEEP_U_TAB[x]) else []
        ok = bool(len(h) and h.ok.all() and len(kept) >= 2)
        piv = h.pivot_table(index="family", columns="block_s", values="exp_test_windows_capped", aggfunc="min") if len(h) else pd.DataFrame()
        _chk.append(f"{x}: {'PASS' if ok else 'FAIL'} | kept families {len(kept)} {kept} | dropped from the sweep (not splittable at every block size) {dropped} | "
                    f"min expected capped test windows per family over seeds: " + "; ".join(f"{f}: " + "/".join(f"{int(v)}" for v in piv.loc[f].values) for f in piv.index) + f" (blocks {list(piv.columns)})"
                    + f" | rows below {R2FS['EXP_MIN_WIN']} windows: {int((~h.ok).sum())}; assignment violations: {int(h.drop_duplicates(['seed', 'block_s']).violations.sum())}")
    FS_CHECK = _chk
    for c_ in _chk: status("FAMILY CHECK (R2FS, before any sweep training) " + c_)
    TIMES["B4_r2fs_check"] = time.time() - _tb
def _rowhash(A):
    """64-bit-ish row fingerprint by two random projections of rounded values (duplicate-window check without string copies)."""
    if len(A) == 0: return np.zeros(0)
    A = np.round(A.reshape(len(A), -1).astype(np.float64), 4); r = np.random.default_rng(7)
    return np.round(A @ r.normal(size=A.shape[1]), 6) + 1e-3 * np.round(A @ r.normal(size=A.shape[1]), 3)
def overlap_stats(ds, Wtr, Wte, Xs, cap=100_000, seed=0):
    """measured leakage: shared flows (dose), temporal gap to the nearest training flow, exact-duplicate windows and last flows."""
    d = DS[ds]; rng = np.random.default_rng(seed)
    if len(Wtr) == 0 or len(Wte) == 0: return dict(n_train_win=len(Wtr), n_test_win=len(Wte))
    trf = np.unique(Wtr); te_s = Wte[rng.choice(len(Wte), min(cap, len(Wte)), replace=False)]; tr_s = Wtr[rng.choice(len(Wtr), min(cap, len(Wtr)), replace=False)]
    shared = np.isin(te_s, trf); ttr = np.sort(d["t"][trf]); tt = d["t"][te_s[:, -1]]
    j = np.searchsorted(ttr, tt); gap = np.minimum(np.abs(tt - ttr[np.clip(j - 1, 0, len(ttr) - 1)]), np.abs(ttr[np.clip(j, 0, len(ttr) - 1)] - tt))
    fam_tr = set(d["fam"][Wtr[:, -1]][d["y"][Wtr[:, -1]] == 1]); fam_te = set(d["fam"][Wte[:, -1]][d["y"][Wte[:, -1]] == 1])
    return dict(n_train_win=len(Wtr), n_test_win=len(Wte), shared_flow_frac=float(shared.mean()), test_win_any_shared=float(shared.any(1).mean()),
                median_gap_s=float(np.median(gap)), p10_gap_s=float(np.percentile(gap, 10)),
                dup_window_rate=float(np.isin(_rowhash(Xs[te_s]), _rowhash(Xs[tr_s])).mean()), dup_lastflow_rate=float(np.isin(_rowhash(Xs[te_s[:, -1]]), _rowhash(Xs[tr_s[:, -1]])).mean()),
                test_attack_frac=float(d["y"][Wte[:, -1]].mean()), test_families=len(fam_te), test_families_unseen=len(fam_te - fam_tr))
TIMES["B4"] = 0.0

# %% [markdown]
# ## B5 · Models: base CNN-LSTM (Conv1D 64/128 + SE + LSTM 128/64), TCN, small Transformer, LightGBM (last flow), XGBoost (flattened window); SMOTE variants

# %%
class SE(nn.Module):
    def __init__(s, c, r=4): super().__init__(); s.f = nn.Sequential(nn.Linear(c, c // r), nn.ReLU(), nn.Linear(c // r, c), nn.Sigmoid())
    def forward(s, x): return x * s.f(x.mean(2)).unsqueeze(2)          # x: (B, C, T)
class CNNLSTM(nn.Module):
    """base paper: Conv1D(64,k3)+MaxPool -> Conv1D(128,k3)+MaxPool -> SE(r=4) -> LSTM(128) -> LSTM(64) -> Dense(256) -> Dense(2), dropout 0.3."""
    def __init__(s, nf, small=False):
        super().__init__(); c1, c2, h1, h2, dz = (8, 16, 16, 8, 32) if small else (64, 128, 128, 64, 256)
        s.c = nn.Sequential(nn.Conv1d(nf, c1, 3, padding=1), nn.ReLU(), nn.MaxPool1d(2, ceil_mode=True), nn.Conv1d(c1, c2, 3, padding=1), nn.ReLU(), nn.MaxPool1d(2, ceil_mode=True))
        s.se = SE(c2); s.l1 = nn.LSTM(c2, h1, batch_first=True); s.l2 = nn.LSTM(h1, h2, batch_first=True); s.dr = nn.Dropout(0.3)
        s.head = nn.Sequential(nn.Linear(h2, dz), nn.ReLU(), nn.Dropout(0.3), nn.Linear(dz, 2))
    def forward(s, x):                                                   # x: (B, L, F)
        h = s.se(s.c(x.transpose(1, 2))).transpose(1, 2); h, _ = s.l1(h); h, _ = s.l2(s.dr(h)); return s.head(h[:, -1])
class TCN(nn.Module):
    def __init__(s, nf, ch=64, small=False):
        super().__init__(); ch = 16 if small else ch; s.inp = nn.Conv1d(nf, ch, 1); s.blocks = nn.ModuleList()
        for dil in (1, 2, 4):
            s.blocks.append(nn.Sequential(nn.ConstantPad1d((2 * dil, 0), 0), nn.Conv1d(ch, ch, 3, dilation=dil), nn.ReLU(), nn.Dropout(0.1),
                                          nn.ConstantPad1d((2 * dil, 0), 0), nn.Conv1d(ch, ch, 3, dilation=dil), nn.ReLU()))
        s.head = nn.Linear(ch, 2)
    def forward(s, x):
        h = s.inp(x.transpose(1, 2))
        for b in s.blocks: h = h + b(h)
        return s.head(h[:, :, -1])
class TinyTransformer(nn.Module):
    def __init__(s, nf, d=64, small=False):
        super().__init__(); d = 16 if small else d; s.proj = nn.Linear(nf, d); s.pos = nn.Parameter(torch.zeros(1, WIN_LEN, d))
        s.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 2 * d, 0.1, batch_first=True), 1 if small else 2); s.head = nn.Linear(d, 2)
    def forward(s, x): return s.head(s.enc(s.proj(x) + s.pos[:, :x.shape[1]]).mean(1))
DL_MODELS = {"cnn_lstm": CNNLSTM, "tcn": TCN, "transformer": TinyTransformer}
def smote_flows(Xtr_flows, ytr, seed, cap):
    """base protocol: SMOTE + random undersampling to 1:1 on training flows; synthetic flows have no timestamp and are inserted at random stream positions."""
    from imblearn.over_sampling import SMOTE; from imblearn.under_sampling import RandomUnderSampler
    n = len(ytr); rng = np.random.default_rng(seed)
    if n > cap: s0 = rng.integers(0, n - cap); sl = slice(s0, s0 + cap); Xtr_flows, ytr = Xtr_flows[sl], ytr[sl]; n = cap
    if len(np.unique(ytr)) < 2 or min(np.bincount(ytr)) < 6: return Xtr_flows, ytr, np.zeros(n, bool)
    cnt = np.bincount(ytr, minlength=2); r = cnt.min() / cnt.max()             # minority may be either class
    pos = np.arange(n, dtype=np.float64); Xs_, ys_ = Xtr_flows, ytr
    if r < 1.0:
        mn = int(np.argmin(cnt)); target = int(max(cnt[mn] + 1, np.ceil(0.5 * cnt.max())))          # SMOTE minority up to >= 1:2, then undersample to 1:1
        Xs_, ys_ = SMOTE(sampling_strategy={mn: target}, random_state=seed, k_neighbors=min(5, cnt[mn] - 1)).fit_resample(Xtr_flows, ytr)
        pos = np.r_[pos, np.full(len(ys_) - n, np.nan)]                  # imblearn appends synthetic rows after the originals
        if np.bincount(ys_).min() < np.bincount(ys_).max():
            rus = RandomUnderSampler(sampling_strategy=1.0, random_state=seed); Xs_, ys_ = rus.fit_resample(Xs_, ys_); pos = pos[rus.sample_indices_]
    is_syn = np.isnan(pos)
    key = np.where(is_syn, rng.uniform(0, n, len(pos)), pos)              # synthetic flows (no timestamp) dropped at random positions in the time order
    o = np.argsort(key, kind="stable"); return np.asarray(Xs_)[o].astype(np.float32), np.asarray(ys_)[o].astype(np.int64), is_syn[o]
def smote_windows(Xw, yw, seed, cap):
    from imblearn.over_sampling import SMOTE
    rng = np.random.default_rng(seed); s = rng.choice(len(Xw), min(cap, len(Xw)), replace=False); Xw, yw = Xw[s], yw[s]
    if len(np.unique(yw)) < 2 or min(np.bincount(yw)) < 6: return Xw, yw
    Xr, yr = SMOTE(random_state=seed).fit_resample(Xw.reshape(len(Xw), -1), yw); return Xr.reshape(-1, *Xw.shape[1:]).astype(np.float32), yr
TIMES["B5"] = 0.0


# %% [markdown]
# ## B6 · One experiment = (dataset, rung, model, seed, SMOTE placement, window-label rule); predictions cached on Drive (MODE + MODEL_VERSION in every file name)

# %%
from sklearn.metrics import average_precision_score
def _metrics_core(y, p1, thr=0.5):
    pred = (p1 >= thr).astype(int); out = dict(n=len(y), prevalence=float(y.mean()) if len(y) else np.nan, acc=float(accuracy_score(y, pred)) if len(y) else np.nan)
    if len(np.unique(y)) > 1:
        out.update(macro_f1=float(f1_score(y, pred, average="macro")), ba=float(balanced_accuracy_score(y, pred)), auc=float(roc_auc_score(y, p1)), pr_auc=float(average_precision_score(y, p1)),
                   attack_recall=float((pred[y == 1] == 1).mean()), fpr=float((pred[y == 0] == 1).mean()))
    elif len(y): out.update(fpr=float((pred[y == 0] == 1).mean()) if (y == 0).any() else np.nan, attack_recall=float((pred[y == 1] == 1).mean()) if (y == 1).any() else np.nan)
    return out
def metrics(y, p1, thr=0.5):
    """v2.2: fail-safe. Finite predictions -> identical to v2.1 (+ nonfinite_preds=False). Any non-finite prediction -> count logged to the run log (P17_STATUS.md), primary metrics NaN
    (so no gate silently uses a partial test set), finite-subset values kept as fs_* columns, row flagged nonfinite_preds=True; the sweep continues instead of crashing."""
    y = np.asarray(y); p1 = np.asarray(p1, dtype=np.float64); fin = np.isfinite(p1); nbad = int((~fin).sum())
    if nbad == 0: return dict(_metrics_core(y, p1, thr), nonfinite_preds=False, n_nonfinite_preds=0)
    status(f"WARNING non-finite predictions: {nbad}/{len(p1)} ({nbad / max(1, len(p1)):.2e}) - row flagged nonfinite_preds, primary metrics set to NaN (finite-subset values kept as fs_*)")
    core = _metrics_core(y[fin], p1[fin], thr) if fin.any() else {}
    out = dict(n=len(y), prevalence=float(y.mean()) if len(y) else np.nan, nonfinite_preds=True, n_nonfinite_preds=nbad, frac_nonfinite_preds=nbad / max(1, len(p1)))
    for k in ("acc", "macro_f1", "ba", "auc", "pr_auc", "attack_recall", "fpr"): out[k] = np.nan; out["fs_" + k] = core.get(k, np.nan)
    return out
def cap_idx(n, cap, rng): return np.sort(rng.choice(n, cap, replace=False)) if n > cap else np.arange(n)
def train_dl(arch, Xtr, ytr, Xva, yva, seed, tag, weighted):
    ck = SUB["checkpoints"] / f"{tag}.pt"; st_ = SUB["checkpoints"] / f"{tag}.state.pt"
    set_seed(seed); model = DL_MODELS[arch](Xtr.shape[2], small=LOCAL_DUMMY).to(DEVICE)
    if ck.exists(): model.load_state_dict(torch.load(ck, map_location=DEVICE, weights_only=False)["model"]); return model
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    w = torch.tensor(len(ytr) / (2 * np.bincount(ytr, minlength=2).clip(1)), dtype=torch.float32, device=DEVICE) if weighted else None
    ep0, best, best_state, bad = 0, 1e9, None, 0
    if st_.exists():
        s = torch.load(st_, map_location=DEVICE, weights_only=False); model.load_state_dict(s["model"]); opt.load_state_dict(s["opt"]); ep0, best, best_state, bad = s["epoch"] + 1, s["best"], s["best_state"], s["bad"]
    bs = 64 if LOCAL_DUMMY else 512; Xt = torch.from_numpy(Xtr); yt = torch.from_numpy(ytr)
    for ep in range(ep0, P["epochs"]):
        model.train(); perm = np.random.default_rng(seed * 100 + ep).permutation(len(ytr)); t0 = time.time(); ls = []
        for s0 in range(0, len(perm), bs):
            b = perm[s0:s0 + bs]; xb = Xt[b].to(DEVICE, non_blocking=True); yb = yt[b].to(DEVICE)
            with torch.autocast(device_type="cuda", enabled=(DEVICE == "cuda")): loss = F.cross_entropy(model(xb).float(), yb, weight=w)
            opt.zero_grad(); loss.backward(); opt.step(); ls.append(loss.item())
        pv = predict_dl(model, Xva); vl = float(-np.log(np.clip(np.where(yva == 1, pv, 1 - pv), 1e-7, 1)).mean()) if len(yva) else float(np.mean(ls))
        if vl < best or best_state is None: best, bad = vl, 0; best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        else: bad += 1
        state_save({"model": model.state_dict(), "opt": opt.state_dict(), "epoch": ep, "best": best, "best_state": best_state, "bad": bad}, st_)
        if not LOCAL_DUMMY: print(f"    {tag} ep{ep} loss {np.mean(ls):.4f} val {vl:.4f} ({time.time()-t0:.0f}s)", flush=True)
        if bad >= P["patience"]: break
    model.load_state_dict(best_state); safe_save({"model": best_state}, ck)
    if st_.exists(): st_.unlink()
    return model
_PRED_STATS = {"fp32_fallback_rows": 0}
def predict_dl(model, X, bs=4096):
    """v2.2: windows outside the training min-max range (test scaled values can be >> 1; no clipping, by design) overflow fp16 under CUDA autocast -> inf/NaN probabilities.
    Rows whose autocast output is non-finite are recomputed in fp32; finite rows are untouched (no change to any previously finite result)."""
    model.eval(); out = []
    with torch.no_grad():
        for s0 in range(0, len(X), bs):
            xb = torch.from_numpy(X[s0:s0 + bs]).to(DEVICE)
            with torch.autocast(device_type="cuda", enabled=(DEVICE == "cuda")):
                xa = xb.half().float() if _FAULT == "fp16_overflow" else xb              # test hook: emulates the fp16 input cast on CPU
                p = torch.softmax(model(xa).float(), 1)[:, 1]
            bad = ~torch.isfinite(p)
            if bool(bad.any()):
                with torch.autocast(device_type="cuda", enabled=False): p[bad] = torch.softmax(model(xb[bad]).float(), 1)[:, 1]
                _PRED_STATS["fp32_fallback_rows"] += int(bad.sum())
            out.append(p.cpu().numpy())
    return np.concatenate(out) if out else np.zeros(0)
def fit_gbdt(arch, Xtr, ytr, Xva, yva, seed, weighted):
    if len(np.unique(ytr)) < 2: return None
    spw = float((ytr == 0).sum() / max(1, (ytr == 1).sum())) if weighted else 1.0
    if arch == "lgbm_flow":
        import lightgbm as lgb
        m = lgb.LGBMClassifier(n_estimators=P["gbdt_trees"], learning_rate=0.05, num_leaves=63, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                               scale_pos_weight=spw, random_state=seed, verbose=-1, n_jobs=1 if LOCAL_DUMMY else -1, min_child_samples=5 if LOCAL_DUMMY else 20)
        es = len(np.unique(yva)) > 1
        m.fit(Xtr, ytr, eval_set=[(Xva, yva)] if es else None, callbacks=[lgb.early_stopping(30, verbose=False)] if es else None)
    else:
        import xgboost as xgb
        es = len(np.unique(yva)) > 1
        m = xgb.XGBClassifier(n_estimators=P["gbdt_trees"], learning_rate=0.05, max_depth=8, subsample=0.8, colsample_bytree=0.5, tree_method="hist",
                              device="cuda" if DEVICE == "cuda" else "cpu", scale_pos_weight=spw, random_state=seed, n_jobs=1 if LOCAL_DUMMY else -1,
                              early_stopping_rounds=30 if es else None, eval_metric="logloss")
        m.fit(Xtr, ytr, eval_set=[(Xva, yva)] if es else None, verbose=False)
    return m
def gbdt_view(arch, Xw): return Xw[:, -1, :] if arch == "lgbm_flow" else Xw.reshape(len(Xw), -1)
KEEP = {}                                                     # R2 seed-0 models of the first dataset, kept for the latency block
def experiment(ds, rung, arch, seed, smote="off", rule="last", block_s=None, tag_extra=""):
    tag = f"{ds}_{rung}{tag_extra}_{arch}_{smote}_{rule}_s{seed}_{MODE}_{MODEL_VERSION}"
    pf = SUB["predictions"] / f"{tag}.parquet"; mf = SUB["predictions"] / f"{tag}.json"
    keep_for_latency = (rung == "R2" and seed == 0 and smote == "off" and rule == "last" and ds == next(iter(DS)) and not tag_extra)
    if pf.exists() and mf.exists() and not keep_for_latency: return json.loads(mf.read_text())
    d = DS[ds]; rng = np.random.default_rng(seed + 17)
    Wtr, Wte = make_rung(ds, rung, seed, block_s)
    if len(Wtr) < 50 or len(Wte) < 20: return None
    trf = np.unique(Wtr)
    pp = fit_prep(d["X"][UNIV[ds]] if rung == "R0g" else d["X"][trf])        # R0g: base paper E2 (fit before split); every other rung: training flows only
    Xs = apply_prep(pp, d["X"]); y = d["y"]
    ov = overlap_stats(ds, Wtr, Wte, Xs, seed=seed)
    if rung in ("R0", "R0g") or rung.startswith("R1"): va_m = rng.random(len(Wtr)) < 0.10          # random validation, as in the base paper
    else: va_m = np.zeros(len(Wtr), bool); va_m[np.argsort(d["t"][Wtr[:, -1]])[int(0.9 * len(Wtr)):]] = True   # last 10% in time
    Wva, Wtr2 = Wtr[va_m], Wtr[~va_m]
    Wva = Wva[cap_idx(len(Wva), max(2000, P["cap_train"] // 5), rng)]; Wte_c = Wte[cap_idx(len(Wte), P["cap_test"], rng)]
    syn_frac = 0.0
    if smote == "flow":                                        # SMOTE + undersampling on training flows before windowing (base protocol)
        tr_flows = np.unique(Wtr2); Xf, yf, is_syn = smote_flows(Xs[tr_flows], y[tr_flows], seed, P["smote_cap"])
        Wf = windows_of(np.arange(len(yf))); Wf = Wf[cap_idx(len(Wf), P["cap_train"], rng)]
        Xtr_w = Xf[Wf]; ytr_w = yf[Wf[:, -1]] if rule == "last" else yf[Wf].max(1); syn_frac = float(is_syn[Wf].any(1).mean()) if len(Wf) else 0.0
    else:
        Wt = Wtr2[cap_idx(len(Wtr2), P["cap_train"], rng)]; Xtr_w, ytr_w = Xs[Wt], win_label(ds, Wt, rule)
        if smote == "window": Xtr_w, ytr_w = smote_windows(Xtr_w, ytr_w, seed, P["cap_train"])
    Xva_w, yva = Xs[Wva], win_label(ds, Wva, rule); Xte_w, yte = Xs[Wte_c], win_label(ds, Wte_c, rule)
    if _FAULT == "fp16_overflow": Xte_w = Xte_w.copy(); Xte_w[:5] *= 1e7           # LOCAL_DUMMY test hook only
    diag = dict(test_absmax_scaled=float(max(Xte_w.max(), -Xte_w.min())) if Xte_w.size else np.nan, test_nonfinite_inputs=int(Xte_w.size - np.count_nonzero(np.isfinite(Xte_w))))
    t0 = time.time(); fb0 = _PRED_STATS["fp32_fallback_rows"]
    if len(np.unique(ytr_w)) < 2: return None
    if arch in DL_MODELS:
        model = train_dl(arch, Xtr_w, ytr_w, Xva_w, yva, seed, tag, weighted=(smote == "off")); p1 = predict_dl(model, Xte_w)
    else:
        model = fit_gbdt(arch, gbdt_view(arch, Xtr_w), ytr_w, gbdt_view(arch, Xva_w), yva, seed, weighted=(smote == "off"))
        if model is None: return None
        p1 = model.predict_proba(gbdt_view(arch, Xte_w))[:, 1]
    if keep_for_latency: KEEP[arch] = (model, pp)
    if _FAULT == "nan_pred": p1 = np.array(p1, dtype=float); p1[:3] = np.nan           # LOCAL_DUMMY test hook only
    pd.DataFrame({"win_end": Wte_c[:, -1], "y": yte, "p1": p1, "fam": d["fam"][Wte_c[:, -1]], "day": d["day"][Wte_c[:, -1]], "t": d["t"][Wte_c[:, -1]]}).to_parquet(pf, index=False)
    res = dict(dataset=ds, rung=rung + tag_extra, model=arch, seed=seed, smote=smote, rule=rule, train_sec=round(time.time() - t0, 1), synth_window_frac=syn_frac,
               n_train_used=len(ytr_w), fp32_fallback_rows=_PRED_STATS["fp32_fallback_rows"] - fb0, **diag, **ov, **metrics(yte, p1))
    if diag["test_nonfinite_inputs"] or res.get("nonfinite_preds") or res["fp32_fallback_rows"]:
        status(f"{tag}: test_absmax_scaled {diag['test_absmax_scaled']:.3g}, non-finite input cells {diag['test_nonfinite_inputs']}, fp32-fallback rows {res['fp32_fallback_rows']}, non-finite preds {res.get('n_nonfinite_preds', 0)}")
    mf.write_text(json.dumps(res, default=float)); return res

# %% [markdown]
# ## B6b · Temporal-gap sweep (H4, user-approved 13 Nov 2026): R2 within-day blocks at several block sizes; macro-F1 vs log10(median train-test gap). GAPSWEEP mode runs only this block and stops.

# %%
def gap_sweep(dss, seeds, models, blocks):
    """R2 at each block size (universe fixed at P['block_s']); cached per experiment tag (resume-safe). Logs the measured median gap and the test attack mix."""
    rows = []
    for ds in [x for x in dss if x in DS]:
        for bsec in blocks:
            for arch in models:
                for seed in seeds:
                    r = experiment(ds, "R2FS" if FS_ON else "R2", arch, seed, block_s=bsec, tag_extra=f"b{bsec}")     # v2.4: R2FS (family-stratified) unless sweep_assign = "r2"
                    if not r: continue
                    if FS_ON: _, _sh, sc, nv = r2fs_assignment(ds, seed, bsec)
                    else: (_, _sh, sc), nv = r2_assignment(ds, seed, bsec), np.nan
                    g_ = r.get("median_gap_s", np.nan)
                    rows.append(dict(block_s=bsec, log10_median_gap=float(np.log10(g_)) if g_ == g_ and g_ > 0 else np.nan, r2_max_share_dev=sc, r2fs_violations=nv, sweep_assign="fs" if FS_ON else "r2", **r))
                    print(f"  gap sweep {ds} b{bsec} {arch} s{seed}: macroF1 {r.get('macro_f1', np.nan):.4f} BA {r.get('ba', np.nan):.4f} median gap {g_:.1f}s "
                          f"test attack {r.get('test_attack_frac', np.nan):.3f} families {r.get('test_families', '-')}" + (" | NONFINITE_PREDS flagged" if r.get("nonfinite_preds") else ""), flush=True)
    return pd.DataFrame(rows)
GAP_METRICS = ("macro_f1", "ba", "auc", "pr_auc")
def gap_fit(SW):
    """per (dataset, model, metric) and seed: OLS slope of the metric on log10(median gap) over the block sizes; mean slope with 95% t-CI over seeds.
    Secondary: paired (by seed) CNN-LSTM minus LightGBM slope."""
    sl = []
    if not len(SW) or "log10_median_gap" not in SW: return pd.DataFrame(), pd.DataFrame()
    for (ds, arch, seed), h in SW.groupby(["dataset", "model", "seed"]):
        for met in GAP_METRICS:
            if met not in h: continue
            hh = h.dropna(subset=[met, "log10_median_gap"])
            if len(hh) >= 3 and hh.log10_median_gap.nunique() >= 3:
                sl.append(dict(dataset=ds, model=arch, seed=seed, metric=met, slope=float(np.polyfit(hh.log10_median_gap, hh[met], 1)[0]), n_blocks=len(hh),
                               blocks=";".join(str(int(b)) for b in sorted(hh.block_s))))
    SL = pd.DataFrame(sl); fits = []
    if not len(SL): return SL, pd.DataFrame()
    def _t(v):
        v = np.asarray(v, float); n = len(v); m = v.mean(); sd = v.std(ddof=1) if n > 1 else np.nan
        h = st.t.ppf(0.975, n - 1) * sd / np.sqrt(n) if n > 1 and sd > 0 else np.nan
        return dict(slope=m, slope_sd=sd, ci_lo=m - h, ci_hi=m + h, n_seeds=n, p=float(st.ttest_1samp(v, 0).pvalue) if n > 1 and sd > 0 else np.nan)
    for (ds, arch, met), g in SL.groupby(["dataset", "model", "metric"]):
        fits.append(dict(dataset=ds, model=arch, metric=met, kind="slope", **_t(g.slope.values), blocks=g.blocks.iloc[0]))
    for (ds, met), g in SL.groupby(["dataset", "metric"]):
        pv = g.pivot_table(index="seed", columns="model", values="slope")
        if {"cnn_lstm", "lgbm_flow"} <= set(pv.columns):
            d_ = (pv["cnn_lstm"] - pv["lgbm_flow"]).dropna()
            if len(d_): fits.append(dict(dataset=ds, model="cnn_lstm - lgbm_flow", metric=met, kind="slope difference (secondary)", **_t(d_.values), blocks=g.blocks.iloc[0]))
    return SL, pd.DataFrame(fits)
def h4_gate(SW, GF):
    q = "H4 (pre-declared 13 Nov; declared, expected not supported - see H4-M): does CNN-LSTM macro-F1 fall as the median train-test time gap grows (slope on log10 gap, 95% CI < 0)?"
    blocks_run = set(int(b) for b in SW.block_s.unique()) if len(SW) else set()
    c = GF[(GF.model == "cnn_lstm") & (GF.metric == "macro_f1") & (GF.kind == "slope")] if len(GF) else pd.DataFrame()
    if not len(c) or not set(GATES["H4_GAP_BLOCKS"]) <= blocks_run or c.n_seeds.max() < 2:
        return dict(H="H4", question=q, value=f"N/A at this resolution (blocks run {sorted(blocks_run)}; needs {GATES['H4_GAP_BLOCKS']} and >= 2 seeds)", verdict="N/A")
    ok = c[(c.ci_hi < 0) & (c.n_seeds >= GATES["H4_MIN_SEEDS"])]
    lg = GF[(GF.model == "lgbm_flow") & (GF.metric == "macro_f1") & (GF.kind == "slope")].set_index("dataset")
    dif = GF[(GF.kind.str.startswith("slope difference")) & (GF.metric == "macro_f1")].set_index("dataset")
    val = "; ".join(f"{r.dataset}: CNN-LSTM slope {r.slope:+.4f} per decade (CI {r.ci_lo:+.4f} to {r.ci_hi:+.4f}, n={int(r.n_seeds)})"
                    + (f", LightGBM {lg.loc[r.dataset, 'slope']:+.4f}" if r.dataset in lg.index else "")
                    + (f", difference {dif.loc[r.dataset, 'slope']:+.4f} (CI {dif.loc[r.dataset, 'ci_lo']:+.4f} to {dif.loc[r.dataset, 'ci_hi']:+.4f})" if r.dataset in dif.index else "") for r in c.itertuples())
    if (c.n_seeds < GATES["H4_MIN_SEEDS"]).any(): val += f" | fewer than {GATES['H4_MIN_SEEDS']} seeds: exploratory"
    return dict(H="H4", question=q, value=val, verdict="PASS" if ok.dataset.nunique() >= GATES["H4_GAP_MIN_DATASETS"] else ("PARTIAL" if (c.slope < 0).any() else "FAIL"))

# ## B6c · H4-M (v2.3, pre-declared 14 Nov 2026): mix-controlled temporal-gap test from saved predictions (CPU). Core identical to standalone P17_h4m.py.
# ===================== CORE (identical in P17_pipeline.py v2.3) =====================
H4M = dict(BLOCKS=[60, 300, 900, 1800, 3600], MIN_SEEDS=5, MIN_DATASETS=2, FAM_MIN_WIN=30, MIN_FAMS=2, MIN_VALID_SEEDS=3,
           N_ATTACK=2000, PI=0.10, PI_SENS=[0.05, 0.20], R=200, RNG_BASE=20261114, THR=0.5)
H4M_MODELS = ["cnn_lstm", "lgbm_flow"]
def h4m_fast_metrics(y, p1, thr=0.5, auc=True):
    """macro-F1 (binary, both classes), balanced accuracy, attack recall and ROC-AUC (Mann-Whitney with average ranks); NaN if one class is absent."""
    y = np.asarray(y).astype(bool); pr = np.asarray(p1) >= thr
    tp = float(np.sum(pr & y)); fn = float(np.sum(~pr & y)); fp = float(np.sum(pr & ~y)); tn = float(np.sum(~pr & ~y))
    if tp + fn == 0 or tn + fp == 0: return dict(macro_f1=np.nan, ba=np.nan, attack_recall=np.nan, auc=np.nan)
    f1p = 2 * tp / max(2 * tp + fp + fn, 1e-12); f1n = 2 * tn / max(2 * tn + fn + fp, 1e-12)
    out = dict(macro_f1=(f1p + f1n) / 2, ba=(tp / (tp + fn) + tn / (tn + fp)) / 2, attack_recall=tp / (tp + fn))
    if auc:
        r = st.rankdata(np.asarray(p1, np.float64)); n1 = tp + fn; n0 = tn + fp
        out["auc"] = float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
    else: out["auc"] = np.nan
    return out
def h4m_family_support(fam_counts):
    """fam_counts: DataFrame (dataset, seed, block_s, family, n_win) of ATTACK windows per experiment (one model is enough: same test windows).
    F*(dataset, seed) = families with >= FAM_MIN_WIN windows in every block of that seed."""
    rows = []
    for (ds, seed), g in fam_counts.groupby(["dataset", "seed"]):
        blocks = sorted(g.block_s.unique()); pv = g.pivot_table(index="family", columns="block_s", values="n_win", aggfunc="sum").reindex(columns=blocks).fillna(0)
        ok = pv.index[(pv >= H4M["FAM_MIN_WIN"]).all(axis=1)].tolist()
        rows.append(dict(dataset=ds, seed=seed, blocks=";".join(str(int(b)) for b in blocks), n_families_support=len(ok), families_support=";".join(sorted(map(str, ok))),
                         valid=len(ok) >= H4M["MIN_FAMS"], min_windows_per_family=";".join(f"{f}:{int(pv.loc[f].min())}" for f in sorted(pv.index, key=str))))
    return pd.DataFrame(rows)
def h4m_experiment(y, p1, fam, fstar, rng_seed):
    """Per-experiment H4-M values. M1: AUC/BA on the full test set. M2: mean over R resamples of metrics on family-stratified, prevalence-matched subsets
    (equal windows per F* family, benign share fixed by PI; with replacement within strata). Sensitivity PI_SENS and M2p (prevalence only) are descriptive."""
    y = np.asarray(y).astype(int); p1 = np.asarray(p1, np.float64); fam = np.asarray(fam).astype(str)
    fin = np.isfinite(p1); y, p1, fam = y[fin], p1[fin], fam[fin]
    full = h4m_fast_metrics(y, p1, H4M["THR"]); out = dict(n_test=len(y), n_nonfinite_dropped=int((~fin).sum()), m1_auc=full["auc"], m1_ba=full["ba"], m1_macro_f1=full["macro_f1"])
    ben = np.where(y == 0)[0]; att_all = np.where(y == 1)[0]
    strata = [np.where((y == 1) & (fam == f))[0] for f in fstar]
    rng = np.random.default_rng(rng_seed)
    def _draw(pi, fam_ctrl):
        if fam_ctrl:
            if len(strata) < H4M["MIN_FAMS"] or any(len(s) == 0 for s in strata): return None
            k = H4M["N_ATTACK"] // len(strata); a = np.concatenate([rng.choice(s, k, replace=True) for s in strata])
        else:
            if len(att_all) == 0: return None
            a = rng.choice(att_all, H4M["N_ATTACK"], replace=True)
        b = rng.choice(ben, int(round(len(a) * (1 - pi) / pi)), replace=True); return np.concatenate([a, b])
    if len(ben) == 0: return out
    for name, pi, fam_ctrl, with_auc in [("m2", H4M["PI"], True, True)] + [(f"m2_pi{int(round(p * 100)):02d}", p, True, False) for p in H4M["PI_SENS"]] + [("m2p", H4M["PI"], False, False)]:
        vals = []
        for _ in range(H4M["R"]):
            ix = _draw(pi, fam_ctrl)
            if ix is None: break
            vals.append(h4m_fast_metrics(y[ix], p1[ix], H4M["THR"], auc=with_auc))
        if not vals: continue
        V = pd.DataFrame(vals)
        for m in (["macro_f1", "ba", "auc", "attack_recall"] if with_auc else ["macro_f1"]):
            out[f"{name}_{m}"] = float(V[m].mean())
        out[f"{name}_macro_f1_q025"] = float(V.macro_f1.quantile(0.025)); out[f"{name}_macro_f1_q975"] = float(V.macro_f1.quantile(0.975))
    for f, s in zip(fstar, strata):                                      # per-family attack recall (descriptive)
        out[f"recall_fam::{f}"] = float((p1[s] >= H4M["THR"]).mean()) if len(s) else np.nan
    return out
def _h4m_t(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]; n = len(v)
    if n == 0: return dict(slope=np.nan, slope_sd=np.nan, ci_lo=np.nan, ci_hi=np.nan, n_seeds=0, p=np.nan)
    m = v.mean(); sd = v.std(ddof=1) if n > 1 else np.nan
    h = st.t.ppf(0.975, n - 1) * sd / np.sqrt(n) if n > 1 and sd > 0 else np.nan
    return dict(slope=m, slope_sd=sd, ci_lo=m - h, ci_hi=m + h, n_seeds=n, p=float(st.ttest_1samp(v, 0).pvalue) if n > 1 and sd > 0 else np.nan)
H4M_METRICS = ["m1_auc", "m1_ba", "m1_macro_f1", "m2_macro_f1", "m2_auc", "m2_ba", "m2_pi05_macro_f1", "m2_pi20_macro_f1", "m2p_macro_f1"]
def h4m_fit(E, support):
    """E: per-experiment rows (dataset, model, seed, block_s, log10_median_gap, metrics). Seeds with invalid family support are dropped from m2* metrics.
    Returns per-seed slopes and seed-level mean slope fits (+ paired CNN-LSTM minus LightGBM difference)."""
    valid = {(r.dataset, r.seed): bool(r.valid) for r in support.itertuples()} if len(support) else {}
    sl = []
    for (ds, arch, seed), h in E.groupby(["dataset", "model", "seed"]):
        fam_cols = [c for c in h.columns if c.startswith("recall_fam::")]
        for met in H4M_METRICS + fam_cols:
            if met not in h: continue
            if (met.startswith("m2_") or met.startswith("recall_fam")) and not valid.get((ds, seed), False): continue     # m2p (prevalence only) does not need F*
            hh = h.dropna(subset=[met, "log10_median_gap"])
            if len(hh) >= 3 and hh.log10_median_gap.nunique() >= 3:
                sl.append(dict(dataset=ds, model=arch, seed=seed, metric=met, slope=float(np.polyfit(hh.log10_median_gap, hh[met], 1)[0]), n_blocks=len(hh),
                               blocks=";".join(str(int(b)) for b in sorted(hh.block_s))))
    SL = pd.DataFrame(sl); fits = []
    if not len(SL): return SL, pd.DataFrame()
    for (ds, arch, met), g in SL.groupby(["dataset", "model", "metric"]):
        fits.append(dict(dataset=ds, model=arch, metric=met, kind="slope", **_h4m_t(g.slope.values), blocks=g.blocks.iloc[0]))
    for (ds, met), g in SL.groupby(["dataset", "metric"]):
        pv = g.pivot_table(index="seed", columns="model", values="slope")
        if set(H4M_MODELS) <= set(pv.columns):
            d_ = (pv["cnn_lstm"] - pv["lgbm_flow"]).dropna()
            if len(d_): fits.append(dict(dataset=ds, model="cnn_lstm - lgbm_flow", metric=met, kind="slope difference (secondary)", **_h4m_t(d_.values), blocks=g.blocks.iloc[0]))
    return SL, pd.DataFrame(fits)
def h4m_gate(E, GF, support, blocks_required=None, min_seeds=None, datasets=("cic17", "unsw")):
    """Pre-declared 14 Nov 2026 rule. Per dataset: M1 met if CNN-LSTM AUC and BA slope CI_hi < 0; M2 met if CNN-LSTM m2_macro_f1 slope CI_hi < 0 (>= MIN_VALID_SEEDS valid seeds).
    PASS if M1 and M2 both met on >= MIN_DATASETS datasets; PARTIAL if on exactly 1; FAIL otherwise; N/A without all blocks / >= 2 seeds."""
    blocks_required = blocks_required or H4M["BLOCKS"]; min_seeds = min_seeds or H4M["MIN_SEEDS"]
    q = "H4-M (pre-declared 14 Nov): with the test attack mix held fixed, does CNN-LSTM performance fall as the median train-test gap grows? (M1 AUC+BA slopes; M2 family-stratified prevalence-matched macro-F1 slope; 95% CI < 0)"
    blocks_run = set(int(b) for b in E.block_s.unique()) if len(E) else set()
    c = GF[(GF.model == "cnn_lstm") & (GF.kind == "slope")].set_index(["dataset", "metric"]) if len(GF) else pd.DataFrame()
    nmax = int(c.n_seeds.max()) if len(c) else 0
    if not len(c) or not set(blocks_required) <= blocks_run or nmax < 2:
        return dict(H="H4-M", question=q, value=f"N/A at this resolution (blocks run {sorted(blocks_run)}; needs {blocks_required} and >= 2 seeds); per-seed slopes are exploratory", verdict="N/A"), pd.DataFrame()
    def _g(ds, m, k):
        try: return float(c.loc[(ds, m), k])
        except KeyError: return np.nan
    rows = []
    for ds in datasets:
        m1 = (_g(ds, "m1_auc", "ci_hi") < 0) and (_g(ds, "m1_ba", "ci_hi") < 0)
        n2 = _g(ds, "m2_macro_f1", "n_seeds"); m2_ok = n2 == n2 and n2 >= H4M["MIN_VALID_SEEDS"]
        m2 = bool(m2_ok and _g(ds, "m2_macro_f1", "ci_hi") < 0)
        rows.append(dict(dataset=ds, M1_met=bool(m1), M2_evaluable=bool(m2_ok), M2_met=m2, H4M_holds=bool(m1 and m2),
                         auc_slope=_g(ds, "m1_auc", "slope"), auc_ci=f"{_g(ds, 'm1_auc', 'ci_lo'):+.4f} to {_g(ds, 'm1_auc', 'ci_hi'):+.4f}",
                         ba_slope=_g(ds, "m1_ba", "slope"), ba_ci=f"{_g(ds, 'm1_ba', 'ci_lo'):+.4f} to {_g(ds, 'm1_ba', 'ci_hi'):+.4f}",
                         m2_f1_slope=_g(ds, "m2_macro_f1", "slope"), m2_ci=f"{_g(ds, 'm2_macro_f1', 'ci_lo'):+.4f} to {_g(ds, 'm2_macro_f1', 'ci_hi'):+.4f}",
                         m2_valid_seeds=n2, n_seeds_m1=_g(ds, "m1_auc", "n_seeds"),
                         families_support=";".join(sorted(set(";".join(support[(support.dataset == ds) & support.valid].families_support).split(";")) - {""})) if len(support) else ""))
    D = pd.DataFrame(rows); k = int(D.H4M_holds.sum())
    val = "; ".join(f"{r.dataset}: AUC {r.auc_slope:+.4f} ({r.auc_ci}), BA {r.ba_slope:+.4f} ({r.ba_ci}), M2 F1 {r.m2_f1_slope:+.4f} ({r.m2_ci}, valid seeds {r.m2_valid_seeds:.0f})"
                    f" -> M1 {'met' if r.M1_met else 'not met'}, M2 {'met' if r.M2_met else ('not met' if r.M2_evaluable else 'N/A')}" for r in D.itertuples())
    if nmax < min_seeds: val += f" | fewer than {min_seeds} seeds: exploratory"
    return dict(H="H4-M", question=q, value=val, verdict="PASS" if k >= H4M["MIN_DATASETS"] else ("PARTIAL" if k == 1 else "FAIL")), D
# ===================== END CORE =====================
# ---- v2.3 adapter (pipeline only): locate this run's R2b* prediction parquets, compute H4-M, write tables ----
if LOCAL_DUMMY: H4M.update(FAM_MIN_WIN=2, R=20)                     # LOCAL_DUMMY plumbing only (tiny synthetic test sets); real runs use the pre-declared 30 windows / R = 200
_PRE_H4M = SUB["config"] / "PREDECLARED_H4M.md"
if MODE in ("GAPSWEEP", "GAPSWEEP2", "STANDARD_RUN", "FULL_PAPER_RUN") and not _PRE_H4M.exists():     # written once, before the first experiment of this run (kept on resume)
    try: _sha_h4m = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    except Exception: _sha_h4m = "n/a (interactive)"
    save_text("\n".join(["# Pre-declared hypothesis H4-M (Paper 17) - written before any H4-M result of this run", f"written {time.ctime()} | {MODEL_VERSION} | mode {MODE} | script sha256 {_sha_h4m}", ""]
                        + [f"- {a} | {b} | {c} | {e}" for a, b, c, e in GATE_CHANGELOG if a in ("2026-11-13", "2026-11-14")]
                        + ["", f"H4M constants: {json.dumps(H4M)}", f"R2FS constants (v2.4 sweep assignment, active: {FS_ON}): {json.dumps(R2FS)}", f"GATES: H4_GAP_BLOCKS={GATES['H4_GAP_BLOCKS']}, H4_MIN_SEEDS={GATES['H4_MIN_SEEDS']}, H4_GAP_MIN_DATASETS={GATES['H4_GAP_MIN_DATASETS']}"]), _PRE_H4M)
def h4m_run(SW):
    """v2.3 (pre-declared 14 Nov 2026): H4-M from the saved prediction parquets of the block sweep (CPU, no retraining). Writes tables/h4m_*.csv; returns (gate row, per-dataset table)."""
    H4M.update(BLOCKS=list(GATES["H4_GAP_BLOCKS"]), MIN_SEEDS=GATES["H4_MIN_SEEDS"], MIN_DATASETS=GATES["H4_GAP_MIN_DATASETS"])
    meta, fams = [], []
    for r in (SW.itertuples() if len(SW) else []):
        pf = SUB["predictions"] / f"{r.dataset}_{r.rung}_{r.model}_{r.smote}_{r.rule}_s{r.seed}_{MODE}_{MODEL_VERSION}.parquet"
        g_ = getattr(r, "median_gap_s", np.nan)
        if r.smote != "off" or r.rule != "last" or not pf.exists() or not (g_ == g_ and g_ > 0): continue
        meta.append(dict(path=pf, dataset=r.dataset, block_s=int(r.block_s), model=r.model, seed=int(r.seed), median_gap_s=float(g_)))
    M = pd.DataFrame(meta)
    for r in (M.itertuples() if len(M) else []):
        if r.model == H4M_MODELS[0] or not ((M.dataset == r.dataset) & (M.block_s == r.block_s) & (M.seed == r.seed) & (M.model == H4M_MODELS[0])).any():
            d_ = pd.read_parquet(r.path, columns=["y", "fam"]); vc = d_[d_.y == 1].fam.astype(str).value_counts()
            fams += [dict(dataset=r.dataset, seed=r.seed, block_s=r.block_s, family=k, n_win=int(v)) for k, v in vc.items()]
    SUP = h4m_family_support(pd.DataFrame(fams, columns=["dataset", "seed", "block_s", "family", "n_win"])) if fams else pd.DataFrame(columns=["dataset", "seed", "valid", "families_support"])
    fstar = {(r.dataset, r.seed): [f for f in r.families_support.split(";") if f] for r in SUP.itertuples()}
    rows = []
    for r in (M.itertuples() if len(M) else []):
        d_ = pd.read_parquet(r.path, columns=["y", "p1", "fam"]); bidx = sorted(M[M.dataset == r.dataset].block_s.unique()).index(r.block_s)
        e = h4m_experiment(d_.y.values, d_.p1.values, d_.fam.values, fstar.get((r.dataset, r.seed), []), H4M["RNG_BASE"] + 1000 * H4M_MODELS.index(r.model) + 100 * r.seed + bidx)
        rows.append(dict(dataset=r.dataset, model=r.model, seed=r.seed, block_s=r.block_s, median_gap_s=r.median_gap_s, log10_median_gap=float(np.log10(r.median_gap_s)), **e))
    E = pd.DataFrame(rows).sort_values(["dataset", "model", "seed", "block_s"]) if rows else pd.DataFrame(columns=["dataset", "model", "seed", "block_s", "log10_median_gap"])
    SLm, GFm = h4m_fit(E, SUP) if len(E) else (pd.DataFrame(), pd.DataFrame())
    gm, Dm = h4m_gate(E, GFm, SUP) if len(E) else (dict(H="H4-M", question="H4-M (mix-controlled gap test, pre-declared 14 Nov)", value="no R2b* prediction files", verdict="N/A"), pd.DataFrame())
    save_csv(E, SUB["tables"] / "h4m_experiments.csv"); save_csv(SLm, SUB["tables"] / "h4m_slopes.csv"); save_csv(GFm, SUB["tables"] / "h4m_fit.csv")
    save_csv(SUP, SUB["tables"] / "h4m_family_support.csv"); save_csv(Dm, SUB["tables"] / "h4m_gate_by_dataset.csv")
    if LOCAL_DUMMY: gm["value"] = "(LOCAL_DUMMY plumbing only, FAM_MIN_WIN 2, R 20) " + gm["value"]
    return gm, Dm, GFm

if MODE in ("GAPSWEEP", "GAPSWEEP2"):
    _tb = time.time(); LIGHT = {"PASS": "🟢", "PARTIAL": "🟡", "FAIL": "🔴", "N/A": "⚪"}
    pre = SUB["config"] / "PREDECLARED_H4_GAPSWEEP.md"                    # written once, before the first sweep experiment (kept on resume)
    if not pre.exists():
        try: _sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        except Exception: _sha = "n/a (interactive)"
        save_text("\n".join(["# Pre-declared hypothesis H4 (Paper 17) - written before any GAPSWEEP result", f"written {time.ctime()} | {MODEL_VERSION} | script sha256 {_sha}", ""]
                            + [f"- {a} | {b} | {c} | {e}" for a, b, c, e in GATE_CHANGELOG if a == "2026-11-13" or (MODE == "GAPSWEEP2" and a == "2026-11-14")]
                            + ([f"", f"R2FS (v2.4 sweep assignment): {json.dumps(R2FS)}"] if FS_ON else []) + ["", f"GATES: H4_GAP_BLOCKS={GATES['H4_GAP_BLOCKS']}, H4_GAP_MIN_DATASETS={GATES['H4_GAP_MIN_DATASETS']}, H4_MIN_SEEDS={GATES['H4_MIN_SEEDS']}, H1_TOST_MARGIN={GATES['H1_TOST_MARGIN']}"]), pre)
    status(f"GAPSWEEP: {len(P['block_sweep'])} block sizes x {len(P['sweep_ds'])} datasets x {len(P['seeds'])} seeds x {len(P['models'])} models")
    SW = gap_sweep(P["sweep_ds"], P["seeds"], P["models"], P["block_sweep"]); save_csv(SW, SUB["tables"] / "gap_sweep.csv")
    SL, GF = gap_fit(SW); save_csv(SL, SUB["tables"] / "gap_sweep_slopes.csv"); save_csv(GF, SUB["tables"] / "gap_sweep_fit.csv")
    MIX = SW.groupby(["dataset", "block_s", "model"])[[c for c in ["median_gap_s", "p10_gap_s", "shared_flow_frac", "test_attack_frac", "test_families", "test_families_unseen", "r2_max_share_dev", "r2fs_violations", "n_test_win", "n_train_win"] if c in SW]].mean().reset_index() if len(SW) else pd.DataFrame()
    save_csv(MIX, SUB["tables"] / "gap_sweep_mix.csv")
    g4 = h4_gate(SW, GF); g4m, D4M, GF4M = h4m_run(SW)                  # v2.3: H4-M beside H4
    GG = pd.DataFrame([g4, g4m]); GG["light"] = GG.verdict.map(LIGHT); save_csv(GG, SUB["tables"] / "gates_gapsweep.csv")
    if len(SW) and "macro_f1" in SW:
        fig, axs = plt.subplots(1, SW.dataset.nunique(), figsize=(4.2 * SW.dataset.nunique(), 3.4), squeeze=False)
        for ax, (ds, g) in zip(axs[0], SW.groupby("dataset")):
            for arch, h in g.groupby("model"):
                m_ = h.groupby("block_s")[["median_gap_s", "macro_f1"]].agg(["mean", "std"])
                ax.errorbar(m_[("median_gap_s", "mean")], m_[("macro_f1", "mean")], yerr=m_[("macro_f1", "std")].fillna(0), marker="o", capsize=2, label=arch)
            ax.set_xscale("log"); ax.set_title(ds); ax.set_xlabel("Median train-test time gap (s)"); ax.set_ylabel("Macro-F1"); ax.legend(frameon=False, fontsize=7)
        fig.tight_layout(); fig.savefig(SUB["figures"] / "fig_gap_sweep.png", dpi=300); fig.savefig(SUB["figures"] / "fig_gap_sweep.pdf"); plt.close(fig)
    head_ = f"{LIGHT[g4['verdict']]} H4 {g4['verdict']} | {LIGHT[g4m['verdict']]} H4-M {g4m['verdict']}" + ("" if not LOCAL_DUMMY else " (LOCAL_DUMMY plumbing only)")
    print("\n" + "=" * 90 + f"\n{head_}\n     {g4['value'][:600]}\n" + "=" * 90)
    aud = ["# GAPSWEEP_AUDIT - Paper 17 (temporal-gap dose-response, user-approved 13 Nov 2026)", f"Mode **{MODE}** | {MODEL_VERSION} | {time.ctime()} | account {RUN_ACCOUNT} | sweep assignment **{'R2FS (family-stratified, design change 14 Nov 2026)' if FS_ON else 'R2 (v2.2)'}**",
           "**LOCAL_DUMMY: synthetic plumbing test. No number here is a result.**" if LOCAL_DUMMY else "**Not confirmatory: FULL_PAPER_RUN repeats this sweep; GAPSWEEP numbers are a pilot for the new pre-declared H4.**", "",
           "## Traffic-light verdict", "| Question | Light | Why (one line) |", "|---|---|---|", f"| {g4['question']} | {LIGHT[g4['verdict']]} | {g4['value'][:600]} |",
           f"| {g4m['question']} | {LIGHT[g4m['verdict']]} | {g4m['value'][:700]} |", "",
           f"**Overall: {head_}**", "", "Pre-declaration: config/PREDECLARED_H4_GAPSWEEP.md (written before the first sweep experiment).", "",
           *(["## FAMILY CHECK (R2FS, computed before any sweep training; tables/gap_sweep_family_counts.csv, data_audit/sweep_universe.csv)"] + [f"- {c_}" for c_ in (FS_CHECK or [])] + [""] if FS_ON else []),
           f"Rows flagged nonfinite_preds: {int(SW['nonfinite_preds'].fillna(False).astype(bool).sum()) if 'nonfinite_preds' in SW else 0} of {len(SW)} (flagged rows have NaN primary metrics and are dropped from slope fits; see fs_* columns in tables/gap_sweep.csv). Rows with fp32-fallback windows: {int((SW['fp32_fallback_rows'] > 0).sum()) if 'fp32_fallback_rows' in SW else 0}.", "",
           "## Slope fits (per decade of median gap; all metrics; secondary rows marked)", md_table(GF), "",
           "## Test mix per block size (large blocks can change the attack mix: read macro-F1 slopes with BA/AUC slopes)", md_table(MIX), "",
           "## H4-M (mix-controlled, pre-declared 14 Nov; config/PREDECLARED_H4M.md)", md_table(D4M) if len(D4M) else "_N/A_", "",
           md_table(GF4M[GF4M.metric.isin(H4M_METRICS)]) if len(GF4M) else "_none_", "",
           "## Gate changelog"] + [f"- {a} | {b} | {c} | {e}" for a, b, c, e in GATE_CHANGELOG]
    aud += ["", "## Plain-language summary", "- Each block size changes how far (in time) the test windows sit from the nearest training flow. H4 asks whether the CNN-LSTM's macro-F1 drops as that distance grows.",
            "- Balanced accuracy and AUC slopes are shown because macro-F1 also moves when the share of attacks in the test set changes.",
            "- Next action: review GAPSWEEP_AUDIT with the user; the confirmatory H4 test is the FULL_PAPER_RUN sweep (same 5 block sizes, both datasets, 5 seeds)."]
    save_text("\n".join(aud), OUT / "GAPSWEEP_AUDIT.md")
    TIMES["B6b_gapsweep"] = time.time() - _tb
    save_csv(pd.DataFrame([dict(block=k, seconds=round(v, 1), mode=MODE) for k, v in TIMES.items()]), SUB["tables"] / "compute_GAPSWEEP.csv")
    save_text(json.dumps(dict(MODE=MODE, MODEL_VERSION=MODEL_VERSION, P=P, GATES=GATES, R2FS=R2FS, FS_ON=FS_ON, GATE_CHANGELOG=GATE_CHANGELOG, datasets=DATASETS_CONFIRMED), indent=1, default=str), SUB["config"] / "run_config_GAPSWEEP.json")
    exp_g = ["tables/gap_sweep.csv", "tables/gap_sweep_slopes.csv", "tables/gap_sweep_fit.csv", "tables/gap_sweep_mix.csv", "tables/gates_gapsweep.csv", "GAPSWEEP_AUDIT.md",
             "tables/h4m_experiments.csv", "tables/h4m_fit.csv", "tables/h4m_family_support.csv", "config/PREDECLARED_H4M.md",
             "config/PREDECLARED_H4_GAPSWEEP.md", "config/run_config_GAPSWEEP.json", "figures/fig_gap_sweep.png", "data_audit/universe.csv"] + (["tables/gap_sweep_family_counts.csv", "data_audit/sweep_universe.csv"] if FS_ON else [])
    missing = [f for f in exp_g if not (OUT / f).exists()]
    if not LOCAL_DUMMY and set(P["sweep_ds"]) - set(DS): missing.append(f"datasets {sorted(set(P['sweep_ds']) - set(DS))}")
    zpath = ROOT / f"P17_outputs_{MODE}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in exp_g + ["tables/compute_GAPSWEEP.csv", "figures/fig_gap_sweep.pdf"]:
            if (OUT / f).exists(): zf.write(OUT / f, (OUT / f).relative_to(OUT.parent))
    status(f"DONE {MODE}: {head_} | missing outputs: {missing or 'none'} | ZIP {zpath.name} ({zpath.stat().st_size/1e6:.2f} MB)")
    raise SystemExit(0)

# %% [markdown]
# ## B7 · The ladder: every dataset × rung × headline model × seed (training-only preprocessing except R0g, SMOTE off, last-flow label); secondary models on R0 / R1_k1 / R2

# %%
_tb = time.time(); rows = []
def _log(r): print(f"  {r['dataset']} {r['rung']} {r['model']} {r['smote']} {r['rule']} s{r['seed']}: macroF1 {r.get('macro_f1', np.nan):.4f} PR-AUC {r.get('pr_auc', np.nan):.4f} shared {r.get('shared_flow_frac', np.nan):.3f} gap {r.get('median_gap_s', np.nan):.1f}s", flush=True)
for ds in DS:
    for rung in P["rungs"]:
        for arch in P["models"]:
            for seed in P["seeds"]:
                r = experiment(ds, rung, arch, seed)
                if r: rows.append(r); _log(r)
    for rung in P["sec_rungs"]:
        for arch in P["models2"]:
            for seed in P["seeds"]:
                r = experiment(ds, rung, arch, seed)
                if r: rows.append(r); _log(r)
    status(f"ladder done for {ds}")
LAD = pd.DataFrame(rows); save_csv(LAD, SUB["tables"] / "ladder.csv")
OVL = LAD[LAD.model == P["models"][0]].groupby(["dataset", "rung"])[[c for c in ["n_train_win", "n_test_win", "shared_flow_frac", "test_win_any_shared", "median_gap_s", "p10_gap_s",
                                                                                 "dup_window_rate", "dup_lastflow_rate", "test_attack_frac", "test_families", "test_families_unseen"] if c in LAD]].mean().reset_index()
save_csv(OVL, SUB["tables"] / "overlap.csv")
r2s = []
for ds in DS:
    for seed in P["seeds"]:
        _, sh, sc = r2_assignment(ds, seed, P["block_s"]); r2s.append(dict(dataset=ds, seed=seed, max_share_dev=sc, **{f"test_share::{k}": v for k, v in sh.items()}))
save_csv(pd.DataFrame(r2s), SUB["data_audit"] / "r2_family_shares.csv")
TIMES["B7_ladder"] = time.time() - _tb

# %% [markdown]
# ## B8 · Dose-response (H1), paired tests, TOST helper, time-block bootstrap CIs, secondary model comparison (H3)

# %%
_tb = time.time()
def paired(a, b):
    j = a.index.intersection(b.index)
    if len(j) == 0: return None
    dd = (a.loc[j] - b.loc[j]).values.astype(float); m = dd.mean(); sd = dd.std(ddof=1) if len(dd) > 1 else np.nan
    ok = len(dd) > 1 and sd == sd and sd > 0; h = st.t.ppf(0.975, len(dd) - 1) * sd / np.sqrt(len(dd)) if ok else np.nan
    return dict(diff=m, sd=sd, ci_lo=m - h if ok else np.nan, ci_hi=m + h if ok else np.nan, n_seeds=len(dd), p=st.ttest_1samp(dd, 0).pvalue if ok else np.nan, d_z=m / sd if ok else np.nan)
def tost(a, b, margin):
    """paired two one-sided tests: equivalent if the 90% CI of the mean difference lies inside (-margin, +margin)."""
    j = a.index.intersection(b.index); dd = (a.loc[j] - b.loc[j]).values.astype(float); n = len(dd)
    if n < 2: return dict(diff=float(dd.mean()) if n else np.nan, n_seeds=n, ci90_lo=np.nan, ci90_hi=np.nan, p_tost=np.nan, equivalent=False)
    m = dd.mean(); se = dd.std(ddof=1) / np.sqrt(n)
    if se == 0: se = 1e-12
    h = st.t.ppf(0.95, n - 1) * se; p_lo = 1 - st.t.cdf((m + margin) / se, n - 1); p_hi = st.t.cdf((m - margin) / se, n - 1)
    return dict(diff=m, n_seeds=n, ci90_lo=m - h, ci90_hi=m + h, p_tost=max(p_lo, p_hi), equivalent=bool((m - h > -margin) and (m + h < margin)))
# dose-response: per seed, OLS of macro-F1 on measured shared-flow fraction over R2 and the R1_k rungs (attack mix fixed by the universe)
DR_RUNGS = ["R2"] + [r for r in P["rungs"] if r.startswith("R1_k")]
DR = LAD[LAD.rung.isin(DR_RUNGS) & (LAD.smote == "off") & (LAD.rule == "last")].copy() if len(LAD) else pd.DataFrame()
save_csv(DR, SUB["tables"] / "dose_response.csv"); fits = []
for (ds, arch), g in (DR.groupby(["dataset", "model"]) if len(DR) else []):
    sl = []
    for seed, h in g.groupby("seed"):
        h = h.dropna(subset=["macro_f1", "shared_flow_frac"])
        if len(h) >= 3 and h.shared_flow_frac.nunique() > 1: sl.append(np.polyfit(h.shared_flow_frac, h.macro_f1, 1)[0])
    if not sl: continue
    sl = np.array(sl); m = sl.mean(); sd = sl.std(ddof=1) if len(sl) > 1 else np.nan; hci = st.t.ppf(0.975, len(sl) - 1) * sd / np.sqrt(len(sl)) if len(sl) > 1 and sd > 0 else np.nan
    xmax = g[g.rung == "R1_k1"].shared_flow_frac.mean() if (g.rung == "R1_k1").any() else g.shared_flow_frac.max()
    rho = st.spearmanr(g.shared_flow_frac, g.macro_f1).correlation if g.shared_flow_frac.nunique() > 1 else np.nan
    gains = pd.Series(sl * xmax); tt_ = tost(gains, pd.Series(np.zeros(len(gains))), GATES["H1_TOST_MARGIN"])     # v2.1: H1 as a TOST equivalence null (+/-0.02 predicted gain)
    fits.append(dict(dataset=ds, model=arch, slope=m, slope_ci_lo=m - hci if hci == hci else np.nan, slope_ci_hi=m + hci if hci == hci else np.nan, n_seeds=len(sl),
                     overlap_R1=xmax, predicted_gain=m * xmax, spearman=rho, gain_ci90_lo=tt_["ci90_lo"], gain_ci90_hi=tt_["ci90_hi"], gain_p_tost=tt_["p_tost"], gain_equivalent=tt_["equivalent"]))
DRF = pd.DataFrame(fits); save_csv(DRF, SUB["tables"] / "dose_response_fit.csv")
# paired contrasts against R2 (macro-F1 and PR-AUC), Holm per metric
it = []
for (ds, arch), g in LAD[(LAD.smote == "off") & (LAD.rule == "last")].groupby(["dataset", "model"]):
    s = {r: g[g.rung == r].set_index("seed") for r in g.rung.unique()}
    for metric in ("macro_f1", "pr_auc"):
        for a in [r for r in s if r != "R2"]:
            if "R2" in s and metric in s[a] and metric in s["R2"]:
                r = paired(s[a][metric], s["R2"][metric])
                if r: it.append(dict(dataset=ds, model=arch, metric=metric, contrast=f"{a}-R2", mean_a=s[a][metric].mean(), mean_R2=s["R2"][metric].mean(), **r))
IT = pd.DataFrame(it)
if len(IT) and IT.p.notna().any():
    for metric in IT.metric.unique():
        ok = (IT.metric == metric) & IT.p.notna(); IT.loc[ok, "p_holm"] = multipletests(IT.p[ok], method="holm")[1]
save_csv(IT, SUB["tables"] / "inflation_tests.csv")
# secondary model comparison (H3): every model vs the base CNN-LSTM, per rung; TOST at R2 vs the best gradient-boosting model
mc = []
for (ds, rung), g in LAD[(LAD.smote == "off") & (LAD.rule == "last") & LAD.rung.isin(P["sec_rungs"])].groupby(["dataset", "rung"]):
    piv = g.pivot_table(index="seed", columns="model", values="macro_f1")
    if "cnn_lstm" not in piv: continue
    gb = [m for m in ("lgbm_flow", "xgb_window") if m in piv]; best_gb = max(gb, key=lambda m: piv[m].mean()) if gb else None
    for m in piv.columns:
        row = dict(dataset=ds, rung=rung, model=m, macro_f1_mean=piv[m].mean(), macro_f1_sd=piv[m].std(ddof=1), n_seeds=int(piv[m].notna().sum()))
        if m != "cnn_lstm":
            r = paired(piv["cnn_lstm"].dropna(), piv[m].dropna()); row.update({f"cnnlstm_minus_{k}": v for k, v in (r or {}).items()})
        if m == best_gb:
            t_ = tost(piv["cnn_lstm"].dropna(), piv[m].dropna(), GATES["H3_MARGIN"]); row.update({f"tost_{k}": v for k, v in t_.items()}); row["best_gbdt"] = True
        mc.append(row)
MC = pd.DataFrame(mc); save_csv(MC, SUB["tables"] / "model_comparison.csv")
# time-block bootstrap CIs (seed 0 predictions): resample whole test time blocks, macro-F1 and PR-AUC
bc = []
for f_ in sorted(SUB["predictions"].glob(f"*_off_last_s0_{MODE}_{MODEL_VERSION}.parquet")):
    meta = json.loads(f_.with_suffix(".json").read_text()); q = pd.read_parquet(f_)
    if q.y.nunique() < 2: continue
    blk = np.floor((q.t.values - q.t.values.min()) / P["block_s"]).astype(int); ub = np.unique(blk); groups = [np.where(blk == b)[0] for b in ub]
    rng = np.random.default_rng(0); vals = []
    for _ in range(P["boot"]):
        ii = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))]); yy, pp_ = q.y.values[ii], q.p1.values[ii]
        if len(np.unique(yy)) > 1: vals.append((f1_score(yy, pp_ >= 0.5, average="macro"), average_precision_score(yy, pp_)))
    if len(vals) < 10: continue
    v = np.array(vals); bc.append(dict(dataset=meta["dataset"], rung=meta["rung"], model=meta["model"], n_blocks=len(ub), macro_f1=meta.get("macro_f1"), f1_lo=np.percentile(v[:, 0], 2.5),
                                       f1_hi=np.percentile(v[:, 0], 97.5), pr_auc=meta.get("pr_auc"), pr_lo=np.percentile(v[:, 1], 2.5), pr_hi=np.percentile(v[:, 1], 97.5)))
BC = pd.DataFrame(bc); save_csv(BC, SUB["tables"] / "bootstrap_ci.csv")
TIMES["B8_tests"] = time.time() - _tb

# %% [markdown]
# ## B9 · SMOTE placement (H2, TOST): off vs SMOTE on flows before windowing (base) vs SMOTE on windows, on the profile's rungs and models

# %%
_tb = time.time(); fr = []
for ds in [x for x in P["fact_ds"] if x in DS]:
    for rung in P["fact_rungs"]:
        for arch in P["fact_models"]:
            for seed in P["seeds"]:
                for sm in P["smote"]:
                    if sm == "window" and arch not in DL_MODELS: continue
                    r = experiment(ds, rung, arch, seed, smote=sm)
                    if r: fr.append(r)
FAC = pd.DataFrame(fr); save_csv(FAC, SUB["tables"] / "factorial.csv")
fe = []
if len(FAC):
    for (ds, rung, arch), g in FAC.groupby(["dataset", "rung", "model"]):
        ref = g[g.smote == "off"].set_index("seed").macro_f1
        for sm, h in g[g.smote != "off"].groupby("smote"):
            a = h.set_index("seed").macro_f1; r = paired(a, ref) or {}; t_ = tost(a, ref, GATES["H2_MARGIN"])
            fe.append(dict(dataset=ds, rung=rung, model=arch, smote=sm, synth_window_frac=h.synth_window_frac.mean(), **r, **{f"tost_{k}": v for k, v in t_.items()}))
FE = pd.DataFrame(fe); save_csv(FE, SUB["tables"] / "factorial_effects.csv")
TIMES["B9_smote"] = time.time() - _tb

# %% [markdown]
# ## B10 · Window-label rule (D1), block-length sweep, day-held-out families (D5), label correction (D3)

# %%
_tb = time.time(); lr = []
for ds in DS:
    for rung in P["rule_rungs"]:
        for arch in P["models"]:
            for seed in P["seeds"]:
                for rule in LABEL_RULES:
                    r = experiment(ds, rung, arch, seed, rule=rule)
                    if r: lr.append(r)
LR = pd.DataFrame(lr); save_csv(LR, SUB["tables"] / "label_rule.csv")
SW = gap_sweep(P.get("sweep_ds", ["cic17"]), P["seeds"] if P.get("sweep_all_seeds") else [0], P["models"], P["block_sweep"])     # v2.1: FULL = 5 sizes x 2 datasets x all seeds
save_csv(SW, SUB["tables"] / "block_sweep.csv"); SWL, GF = gap_fit(SW); save_csv(SWL, SUB["tables"] / "gap_sweep_slopes.csv"); save_csv(GF, SUB["tables"] / "gap_sweep_fit.csv")
dh = []
for ds in DS:
    for arch in P["models"]:
        fs = {r: SUB["predictions"] / f"{ds}_{r}_{arch}_off_last_s0_{MODE}_{MODEL_VERSION}.parquet" for r in ("R2", "R3")}
        if not all(f.exists() for f in fs.values()): continue
        Wtr3, _ = make_rung(ds, "R3", 0); fam_tr = set(DS[ds]["fam"][Wtr3[:, -1]])
        for rung, f_ in fs.items():
            for fam_, h in pd.read_parquet(f_).groupby("fam"):
                dh.append(dict(dataset=ds, model=arch, rung=rung, family=fam_, n=len(h), benign=bool(h.y.iloc[0] == 0), seen_in_R3_train=fam_ in fam_tr,
                               rate=float(((h.p1 >= 0.5) == (h.y == 1)).mean()), metric="specificity" if h.y.iloc[0] == 0 else "recall"))
DH = pd.DataFrame(dh); save_csv(DH, SUB["tables"] / "day_heldout_families.csv")
lc = []
if "cic17" in DS and "cic17c" in DS:
    for (rung, arch), g in LAD[LAD.dataset.isin(["cic17", "cic17c"]) & (LAD.smote == "off") & (LAD.rule == "last")].groupby(["rung", "model"]):
        r = paired(g[g.dataset == "cic17c"].set_index("seed").macro_f1, g[g.dataset == "cic17"].set_index("seed").macro_f1)
        if r: lc.append(dict(rung=rung, model=arch, contrast="corrected minus original", **r))
LC = pd.DataFrame(lc); save_csv(LC, SUB["tables"] / "label_correction.csv")
TIMES["B10_rules_sweep_days_labels"] = time.time() - _tb

# %% [markdown]
# ## B11 · CPU latency (D4): model-only (base-paper definition) vs end-to-end (imputation + scaling + window construction + model), batch 1 streaming and batch 64

# %%
_tb = time.time(); lat = []
ds0 = next(iter(DS)); d0 = DS[ds0]; nL = min(P["lat_n"], len(d0["t"]) - WIN_LEN)
raw = d0["X"][:nL + WIN_LEN]
for arch, (model, pp) in KEEP.items():
    for threads in ([1] if LOCAL_DUMMY else [1, os.cpu_count() or 2]):
        torch.set_num_threads(threads)
        if arch in DL_MODELS:
            mc = DL_MODELS[arch](int(pp["keep"].sum()), small=LOCAL_DUMMY); mc.load_state_dict({k: v.cpu() for k, v in model.state_dict().items()}); mc.eval()
            f_model = lambda xw: torch.softmax(mc(torch.from_numpy(xw)), 1)[:, 1].numpy()
        else:
            if arch == "xgb_window":
                try: model.set_params(device="cpu")
                except Exception: pass
            f_model = lambda xw, a=arch, m=model: m.predict_proba(gbdt_view(a, xw))[:, 1]
        Z = apply_prep(pp, raw); Wl = windows_of(np.arange(len(Z)))[:nL]
        with torch.no_grad():
            for bs in (1, 64):
                t0 = time.perf_counter()
                for s0 in range(0, nL, bs): f_model(Z[Wl[s0:s0 + bs]])
                t_model = (time.perf_counter() - t0) / nL
                t0 = time.perf_counter(); buf = []                          # end-to-end: raw flow arrives -> impute/scale -> ring buffer -> model
                pend = []
                for i in range(len(raw)):
                    z = apply_prep(pp, raw[i:i + 1])[0]; buf.append(z)
                    if len(buf) > WIN_LEN: buf.pop(0)
                    if len(buf) == WIN_LEN: pend.append(np.stack(buf))
                    if len(pend) == bs: f_model(np.stack(pend)); pend = []
                if pend: f_model(np.stack(pend))
                t_e2e = (time.perf_counter() - t0) / len(raw)
                lat.append(dict(dataset=ds0, model=arch, threads=threads, batch=bs, model_only_ms=1e3 * t_model, end_to_end_ms=1e3 * t_e2e, ratio=t_e2e / max(t_model, 1e-12),
                                cpu=platform.processor() or platform.machine()))
torch.set_num_threads(os.cpu_count() or 1)
LAT = pd.DataFrame(lat); save_csv(LAT, SUB["tables"] / "latency.csv")
if len(LAT): print(LAT.round(4).to_string(index=False))
TIMES["B11_latency"] = time.time() - _tb


# %% [markdown]
# ## B12 · Gates (H1 dose-response, H2 SMOTE TOST, H3 secondary TOST, D1–D5), traffic lights, RESULTS_AUDIT.md (PHASE0 also writes PHASE0_EFFECT_SIZES.md)

# %%
_tb = time.time(); LIGHT = {"PASS": "🟢", "PARTIAL": "🟡", "FAIL": "🔴", "N/A": "⚪"}; gate = []
def verdict(passed, partial): return "PASS" if passed else ("PARTIAL" if partial else "FAIL")
h1 = DRF[DRF.model == "cnn_lstm"] if len(DRF) else pd.DataFrame()
if len(h1):
    sig = h1[(h1.slope_ci_lo > 0) & (h1.predicted_gain >= GATES["H1_GAIN_MIN"])]
    gate.append(dict(H="H1", question="Does CNN-LSTM macro-F1 rise with measured train/test window overlap (attack mix fixed)?",
                     value="; ".join(f"{r.dataset}: slope {r.slope:+.3f} (CI {r.slope_ci_lo:+.3f} to {r.slope_ci_hi:+.3f}), gain at R1 overlap {r.overlap_R1:.2f} = {r.predicted_gain:+.4f}, rho {r.spearman:.2f}" for _, r in h1.iterrows()),
                     verdict=verdict(sig.dataset.nunique() >= min(GATES["H1_MIN_DATASETS"], h1.dataset.nunique()), (h1.slope > 0).any())))
else: gate.append(dict(H="H1", question="Dose-response of macro-F1 on window overlap", value="not enough rungs", verdict="N/A"))
f2 = FE[(FE.rung == "R2") & (FE.smote == "flow") & (FE.model == "cnn_lstm")] if len(FE) else pd.DataFrame()
if len(f2):
    few = (f2.tost_n_seeds < GATES["MIN_SEEDS_TOST"]).any()
    gate.append(dict(H="H2", question=f"Under within-day time blocks, is the base SMOTE effect on CNN-LSTM macro-F1 inside ±{GATES['H2_MARGIN']} (TOST)?",
                     value="; ".join(f"{r.dataset}: {r.tost_diff:+.4f} (90% CI {r.tost_ci90_lo:+.4f} to {r.tost_ci90_hi:+.4f}, n={int(r.tost_n_seeds)})" for _, r in f2.iterrows()) + (" | fewer than 5 seeds: exploratory" if few else ""),
                     verdict=verdict(bool(f2.tost_equivalent.all()) and not few, bool(f2.tost_equivalent.any()))))
else: gate.append(dict(H="H2", question="SMOTE TOST under R2", value="not run in this mode", verdict="N/A"))
h3 = MC[(MC.rung == "R2") & MC.get("best_gbdt", pd.Series(False, index=MC.index)).fillna(False).astype(bool)] if len(MC) and "best_gbdt" in MC else pd.DataFrame()
if len(h3):
    few = (h3.tost_n_seeds < GATES["MIN_SEEDS_TOST"]).any()
    gate.append(dict(H="H3", question=f"(secondary) Under R2, are CNN-LSTM and the best gradient-boosting model equivalent within ±{GATES['H3_MARGIN']}?",
                     value="; ".join(f"{r.dataset} vs {r.model}: {r.tost_diff:+.4f} (90% CI {r.tost_ci90_lo:+.4f} to {r.tost_ci90_hi:+.4f})" for _, r in h3.iterrows()) + (" | fewer than 5 seeds: exploratory" if few else ""),
                     verdict=verdict(bool(h3.tost_equivalent.all()) and not few, bool(h3.tost_equivalent.any()))))
else: gate.append(dict(H="H3", question="(secondary) CNN-LSTM vs gradient boosting", value="secondary models not run in this mode", verdict="N/A"))
if len(LR) and "macro_f1" in LR:
    o = LR[LR.model == "cnn_lstm"].groupby(["dataset", "rule", "rung"]).macro_f1.mean().unstack("rung")
    same = [list(o.loc[(ds, "last")].sort_values().index) == list(o.loc[(ds, "any")].sort_values().index) for ds in LR.dataset.unique() if (ds, "last") in o.index and (ds, "any") in o.index]
    gate.append(dict(H="D1", question="Is the ladder ordering the same under both window-label rules?", value=f"same ordering in {sum(same)}/{len(same)} datasets", verdict=verdict(len(same) > 0 and all(same), any(same))))
else: gate.append(dict(H="D1", question="Window-label rule", value="not run", verdict="N/A"))
d2 = IT[(IT.contrast == "R0g-R2") & (IT.metric == "macro_f1") & (IT.model == "cnn_lstm")] if len(IT) else pd.DataFrame()
d2b = LAD[LAD.rung.isin(["R0g", "R0"]) & (LAD.model == "cnn_lstm")].pivot_table(index=["dataset", "seed"], columns="rung", values="macro_f1") if len(LAD) else pd.DataFrame()
if {"R0g", "R0"} <= set(getattr(d2b, "columns", [])):
    dd = (d2b["R0g"] - d2b["R0"]).groupby("dataset").mean()
    gate.append(dict(H="D2", question="Does fitting preprocessing before the split (base E2) change macro-F1?", value="; ".join(f"{k}: R0g-R0 {v:+.4f}" for k, v in dd.items()),
                     verdict=verdict((dd.abs() >= GATES["D2_EFFECT_MIN"]).all(), (dd.abs() >= GATES["D2_EFFECT_MIN"]).any())))
else: gate.append(dict(H="D2", question="Fit-before-split", value="R0g/R0 missing", verdict="N/A"))
if len(LC):
    o = LAD[LAD.dataset.isin(["cic17", "cic17c"]) & (LAD.model == "cnn_lstm") & (LAD.smote == "off") & (LAD.rule == "last")].groupby(["dataset", "rung"]).macro_f1.mean().unstack()
    same = list(o.loc["cic17"].sort_values().index) == list(o.loc["cic17c"].sort_values().index) if {"cic17", "cic17c"} <= set(o.index) else False
    r2 = LC[(LC.rung == "R2") & (LC.model == "cnn_lstm")]
    gate.append(dict(H="D3", question="Corrected vs original CICIDS-2017 labels: ladder ordering kept?", value=f"ordering kept: {same}; R2 corrected minus original {r2['diff'].mean() if len(r2) else np.nan:+.4f}", verdict="PASS" if same else "PARTIAL"))
else: gate.append(dict(H="D3", question="Label correction", value="corrected CICIDS-2017 unavailable", verdict="N/A"))
if len(LAT):
    l1 = LAT[(LAT.batch == 1) & (LAT.threads == 1)]; rmin = l1.ratio.min()
    gate.append(dict(H="D4", question="Is end-to-end CPU latency (batch 1) materially above model-only latency?", value="; ".join(f"{r.model}: model {r.model_only_ms:.3f} ms, e2e {r.end_to_end_ms:.3f} ms (x{r.ratio:.2f})" for _, r in l1.iterrows()),
                     verdict=verdict(rmin >= GATES["D4_E2E_FACTOR"], (l1.ratio >= GATES["D4_E2E_FACTOR"]).any())))
else: gate.append(dict(H="D4", question="Latency", value="not measured", verdict="N/A"))
c5 = LAD[(LAD.dataset == "cic17") & (LAD.model == "cnn_lstm") & (LAD.smote == "off") & (LAD.rule == "last")].groupby("rung").fpr.mean() if len(LAD) else pd.Series(dtype=float)
if {"R2", "R3"} <= set(c5.index):
    fac = c5["R3"] / max(c5["R2"], 1e-6)
    gate.append(dict(H="D5", question="(time + novel attacks) Does day-held-out raise the benign false-positive rate on CICIDS-2017?", value=f"FPR R2 {c5['R2']:.4f}, R3 {c5['R3']:.4f} (x{fac:.1f}); unseen-family recall is descriptive only (Paper 18 scope)",
                     verdict=verdict(fac >= GATES["D5_FPR_FACTOR"], fac > 1)))
else: gate.append(dict(H="D5", question="Day-held-out FPR", value="CICIDS-2017 R2/R3 missing", verdict="N/A"))
if len(h1) and "gain_equivalent" in h1:                              # v2.1 (user-approved 13 Nov): overlap H1 reported as a TOST null (+/-0.02 predicted gain)
    few = (h1.n_seeds < GATES["MIN_SEEDS_TOST"]).any()
    gate.append(dict(H="H1-TOST", question=f"(approved 13 Nov) Is the overlap effect equivalent to zero within ±{GATES['H1_TOST_MARGIN']} macro-F1 (predicted gain at R1 overlap, TOST)?",
                     value="; ".join(f"{r.dataset}: gain {r.predicted_gain:+.4f} (90% CI {r.gain_ci90_lo:+.4f} to {r.gain_ci90_hi:+.4f}, p_TOST {r.gain_p_tost:.3f}, n={int(r.n_seeds)})" for _, r in h1.iterrows()) + (" | fewer than 5 seeds: exploratory" if few else ""),
                     verdict=verdict(bool(h1.gain_equivalent.all()) and h1.dataset.nunique() >= GATES["H1_MIN_DATASETS"] and not few, bool(h1.gain_equivalent.any()))))
else: gate.append(dict(H="H1-TOST", question="Overlap effect as a TOST null", value="not enough rungs", verdict="N/A"))
gate.append(h4_gate(SW, GF))
_g4m, D4M, GF4M = h4m_run(SW); gate.append(_g4m)                       # v2.3 (pre-declared 14 Nov): mix-controlled gap test beside H4
GATE = pd.DataFrame(gate); GATE["light"] = GATE.verdict.map(LIGHT); save_csv(GATE, SUB["tables"] / "gates.csv")
head = GATE.set_index("H").verdict.reindex(["H1", "H2"]).tolist()
overall = ("🟢 GO-Q1: headline claims supported" if head.count("PASS") == 2 else "🟡 IMPROVE/REFRAME: lead with the claim that holds" if "PASS" in head else "🔴 REDESIGN or report as a null result")
_hq = GATE.set_index("H").verdict.reindex(["H1-TOST", "H4"]).tolist()     # approved Q2 headline (13 Nov): overlap null (TOST) + temporal-gap slope
overall += " | approved Q2 headline (H1-TOST + H4): " + ("🟡 GO-Q2 supported" if _hq == ["PASS", "PASS"] else "🟡 partly supported" if "PASS" in _hq else "🔴 not supported" if "FAIL" in _hq else "⚪ not testable in this mode")
overall += f" | H4-M (mix-controlled, 14 Nov): {LIGHT[_g4m['verdict']]} {_g4m['verdict']}"
if MODE != "FULL_PAPER_RUN": overall += f" (from {MODE}; confirmatory only after FULL_PAPER_RUN)"
print("\n" + "=" * 90 + f"\n{overall}\n" + "=" * 90)
for g_ in gate: print(f"{LIGHT[g_['verdict']]} {g_['H']}: {g_['question']}\n     {g_['value'][:300]}")
audit = ["# RESULTS_AUDIT — Paper 17 (leakage ladder for windowed CNN-LSTM intrusion detection)", f"Mode **{MODE}** | {MODEL_VERSION} | {time.ctime()} | account {RUN_ACCOUNT}",
         "**LOCAL_DUMMY: synthetic plumbing test. No number here is a result.**" if LOCAL_DUMMY else "", "", "## Traffic-light verdict",
         "| Question | Light | Why (one line) |", "|---|---|---|"] + [f"| {g_['H']}: {g_['question']} | {LIGHT[g_['verdict']]} | {g_['value'][:400]} |" for g_ in gate]
cols = [c for c in ["macro_f1", "pr_auc", "auc", "fpr", "attack_recall", "shared_flow_frac", "median_gap_s"] if c in LAD]
audit += ["", f"**Overall: {overall}**", "", "## Ladder (mean over seeds, headline models, SMOTE off, last-flow label)",
          md_table(LAD[(LAD.smote == "off") & (LAD.rule == "last") & LAD.model.isin(P["models"])].groupby(["dataset", "rung", "model"])[cols].mean().reset_index()) if len(LAD) else "_none_",
          "", "## Dose-response fit", md_table(DRF), "", "## Measured overlap", md_table(OVL), "", "## Contrasts vs R2", md_table(IT[IT.metric == "macro_f1"]) if len(IT) else "_none_",
          "", "## SMOTE placement", md_table(FE), "", "## Secondary model comparison", md_table(MC), "", "## Window-label rule", md_table(LR.groupby(["dataset", "rule", "rung", "model"])[["macro_f1"]].mean().reset_index()) if len(LR) and "macro_f1" in LR else "_none_",
          "", "## Block sweep", md_table(SW[[c for c in ["dataset", "block_s", "model", "seed", "macro_f1", "ba", "median_gap_s", "test_attack_frac", "dup_window_rate"] if c in SW]]) if len(SW) else "_none_",
          "", f"## Block-sweep assignment: {'R2FS family-stratified (v2.4 design change 14 Nov 2026)' if FS_ON else 'R2 (v2.2)'}; FAMILY CHECK (before any sweep training)", *[f"- {c_}" for c_ in (FS_CHECK or ["n/a"])],
          "", "## Temporal-gap slope fits (H4)", md_table(GF) if len(GF) else "_none_",
          "", "## H4-M mix-controlled gap test (pre-declared 14 Nov; config/PREDECLARED_H4M.md)", md_table(D4M) if len(D4M) else "_N/A in this mode_",
          "", md_table(GF4M[GF4M.metric.isin(H4M_METRICS)]) if len(GF4M) else "_none_",
          "", "## Bootstrap CIs (time blocks, seed 0)", md_table(BC), "", "## Label correction", md_table(LC), "", "## Latency", md_table(LAT), "", "## Gate changelog"] + [f"- {a} | {b} | {c} | {e}" for a, b, c, e in GATE_CHANGELOG]
audit += ["", "## Plain-language summary", "- Macro-F1 averages the F1 score of the benign and the attack class, so a detector cannot look good by labelling everything benign; PR-AUC measures how well attacks are ranked above benign traffic.",
          "- The ladder keeps the same kinds of attack in training and test and only changes how close the test windows sit to the training windows; H1 asks whether the score rises as more test flows also appear in training windows.",
          "- H2 asks whether creating synthetic attack flows (SMOTE) still matters once training and test are kept apart in time; H3 (secondary) whether the deep sequence model then beats a tree model; D4 whether the advertised speed holds once data cleaning and window building are timed.",
          "- Next action: " + ("fix gates from PHASE0_EFFECT_SIZES.md, then create run_logs/GATES_FIXED" if MODE == "PHASE0" else "review RESULTS_AUDIT with the user before the manuscript")]
save_text("\n".join(audit), OUT / "RESULTS_AUDIT.md")
if MODE == "PHASE0":
    eff = ["# PHASE0_EFFECT_SIZES (Paper 17)", "", "Headroom = R1_k1 (most overlap) minus R2 (no shared flows); slope SD across seeds sizes H1; SMOTE diff SD sizes the H2 margin; block sweep gives the overlap decay curve.", "",
           "## Dose-response", md_table(DRF), "", "## Contrasts vs R2", md_table(IT[IT.metric == "macro_f1"]) if len(IT) else "_none_", "", "## Overlap", md_table(OVL), "", "## SMOTE", md_table(FE),
           "", "## Block sweep", md_table(SW[[c for c in ["block_s", "model", "macro_f1", "median_gap_s"] if c in SW]]) if len(SW) else "", "", "## Latency", md_table(LAT), "",
           "Compute per block (s): " + json.dumps({k: round(v) for k, v in TIMES.items()})]
    save_text("\n".join(eff), OUT / "PHASE0_EFFECT_SIZES.md")
TIMES["B12_gates"] = time.time() - _tb

# %% [markdown]
# ## B13 · Figures from saved tables, compute, environment lock, manifest, ZIP

# %%
_tb = time.time()
def savefig(fig, name): fig.tight_layout(); fig.savefig(SUB["figures"] / f"{name}.png", dpi=300); fig.savefig(SUB["figures"] / f"{name}.pdf"); plt.close(fig)
t = pd.read_csv(SUB["tables"] / "ladder.csv")
if len(t) and "macro_f1" in t:
    order = [r for r in P["rungs"] if r in set(t.rung)]; dss = list(t.dataset.unique()); fig, axs = plt.subplots(1, len(dss), figsize=(3.6 * len(dss), 3.4), squeeze=False)
    for ax, ds in zip(axs[0], dss):
        g = t[(t.dataset == ds) & t.model.isin(P["models"])].groupby(["rung", "model"]).macro_f1.mean().unstack().reindex(order); g.plot(ax=ax, marker="o", legend=(ds == dss[0]))
        ax.set_title(ds); ax.set_ylabel("Macro-F1"); ax.set_xlabel(""); ax.tick_params(axis="x", rotation=60)
    savefig(fig, "fig_ladder")
t = pd.read_csv(SUB["tables"] / "dose_response.csv") if (SUB["tables"] / "dose_response.csv").stat().st_size > 2 else pd.DataFrame()
if len(t) and "macro_f1" in t:
    fig, ax = plt.subplots(figsize=(4.8, 3.6))
    for (ds, m), g in t.groupby(["dataset", "model"]):
        gm = g.groupby("rung")[["shared_flow_frac", "macro_f1"]].mean().sort_values("shared_flow_frac"); ax.plot(gm.shared_flow_frac, gm.macro_f1, marker="o", label=f"{ds} {m}")
    ax.set_xlabel("Measured share of test-window flows also in training windows"); ax.set_ylabel("Macro-F1"); ax.legend(frameon=False, fontsize=7); savefig(fig, "fig_dose_response")
t = pd.read_csv(SUB["tables"] / "block_sweep.csv") if (SUB["tables"] / "block_sweep.csv").stat().st_size > 2 else pd.DataFrame()
if len(t) and "macro_f1" in t:
    fig, ax = plt.subplots(figsize=(4.5, 3.2)); t.groupby(["block_s", "model"]).macro_f1.mean().unstack().plot(ax=ax, marker="o"); ax.set_xscale("log"); ax.set_xlabel("Block length (s)"); ax.set_ylabel("Macro-F1"); savefig(fig, "fig_block_sweep")
t = pd.read_csv(SUB["tables"] / "latency.csv") if (SUB["tables"] / "latency.csv").stat().st_size > 2 else pd.DataFrame()
if len(t):
    fig, ax = plt.subplots(figsize=(5, 3.2)); t[(t.threads == 1)].set_index(["model", "batch"])[["model_only_ms", "end_to_end_ms"]].plot.bar(ax=ax); ax.set_ylabel("ms per flow (CPU, 1 thread)"); savefig(fig, "fig_latency")
gpu = torch.cuda.get_device_name(0) if DEVICE == "cuda" else "CPU"
save_csv(pd.DataFrame([dict(block=k, seconds=round(v, 1), device=gpu, mode=MODE) for k, v in TIMES.items()]), SUB["tables"] / "compute.csv")
import lightgbm, xgboost, sklearn
save_text(json.dumps({"python": sys.version, "torch": torch.__version__, "numpy": np.__version__, "pandas": pd.__version__, "sklearn": sklearn.__version__, "lightgbm": lightgbm.__version__,
                      "xgboost": xgboost.__version__, "device": gpu, "cpu": platform.processor() or platform.machine(), "cpu_count": os.cpu_count()}, indent=1), SUB["config"] / "env_lock.json")
save_text(json.dumps(dict(MODE=MODE, MODEL_VERSION=MODEL_VERSION, P=P, GATES=GATES, R2FS=R2FS, FS_ON=FS_ON, GATE_CHANGELOG=GATE_CHANGELOG, datasets=DATASETS_CONFIRMED, WIN_LEN=WIN_LEN, STRIDE=STRIDE,
                          TEST_FRAC=TEST_FRAC, ATTEMPTED_AS=ATTEMPTED_AS, LABEL_RULES=LABEL_RULES), indent=1, default=str), SUB["config"] / "run_config.json")
expected = ["tables/ladder.csv", "tables/overlap.csv", "tables/dose_response.csv", "tables/dose_response_fit.csv", "tables/inflation_tests.csv", "tables/model_comparison.csv",
            "tables/bootstrap_ci.csv", "tables/factorial.csv", "tables/factorial_effects.csv", "tables/label_rule.csv", "tables/block_sweep.csv", "tables/day_heldout_families.csv",
            "tables/latency.csv", "tables/gates.csv", "tables/gap_sweep_fit.csv", *(["tables/gap_sweep_family_counts.csv", "data_audit/sweep_universe.csv"] if FS_ON and P.get("block_sweep") else []), "tables/h4m_experiments.csv", "tables/h4m_fit.csv", "tables/h4m_family_support.csv", "config/PREDECLARED_H4M.md", "data_audit/prep_report.csv", "data_audit/DATA_PROVENANCE.md", "data_audit/universe.csv", "data_audit/r2_family_shares.csv",
            "RESULTS_AUDIT.md", "figures/fig_ladder.png", "figures/fig_dose_response.png"]
if "cic17c" in DS and "cic17" in DS: expected.append("tables/label_correction.csv")
if MODE == "PHASE0": expected.append("PHASE0_EFFECT_SIZES.md")
missing = [f for f in expected if not (OUT / f).exists()]
save_csv(pd.DataFrame([dict(file=str(f.relative_to(OUT)), bytes=f.stat().st_size) for f in sorted(OUT.rglob("*")) if f.is_file() and "checkpoints" not in f.parts]), OUT / "RUN_MANIFEST.csv")
zpath = ROOT / f"P17_outputs_{MODE}.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
    for f in OUT.rglob("*"):
        if f.is_file() and "checkpoints" not in f.parts and "predictions" not in f.parts: zf.write(f, f.relative_to(OUT.parent))
TIMES["B13"] = time.time() - _tb
status(f"DONE {MODE}: {overall} | missing outputs: {missing or 'none'} | ZIP {zpath.name} ({zpath.stat().st_size/1e6:.1f} MB)")
