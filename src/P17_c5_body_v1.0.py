
# %% [markdown]
# ## C5 · v2.5 (20 Nov 2026) EXPLORATORY post-look control arms and slice-coverage check for the flow-level resampling arm (P17 job_177 coverage, job_178 cic17, job_179 unsw)
# Why: in p17-v2.4 the flow arm ("SMOTE plus undersampling on training flows before windowing") differs from the SMOTE-off arm in more than SMOTE: (a) it trains on a contiguous slice of at most smote_cap = 300,000 sorted training flows, the off arm on
# windows drawn at random over the whole training period; (b) SMOTE to a minority share of 1:2 and random undersampling to 1:1; (c) synthetic flows have no timestamp and are dropped at random stream positions; (d) the SMOTE arms drop the class weights of the off arm.
# These control arms separate the pieces. They are post-look (specified after the FULL and remedial C1-C3 results were seen), EXPLORATORY, descriptive, without multiplicity adjustment; no gate, hypothesis, margin, seed or verdict is changed.
# Test windows are drawn with the same rng stream as experiment() (default_rng(seed + 17), same call order), so every arm of one (dataset, rung, seed) has the same test windows as the saved FULL arms.
# Arms (CNN-LSTM and LightGBM; rule = last flow; seeds 0-4; rungs R0 and R2; flow_full on R2 only):
#   off_unw       SMOTE off, windows as in the off arm, class weights DROPPED                      -> effect of the missing class weights alone
#   off_slice     SMOTE off, class weights kept, windows built only from the contiguous 300,000-flow slice  -> effect of the slice (coverage) alone
#   us_slice      slice, random undersampling to 1:1 on flows, NO SMOTE, no class weights, windows over the undersampled stream  -> effect of undersampling alone
#   flow_ownrand  slice, own SMOTE (same algorithm as imblearn, own random draws) to 1:2, undersampling to 1:1, synthetic flows at random stream positions  -> as the base-protocol flow arm with an own SMOTE
#   flow_seedpos  as flow_ownrand, but each synthetic flow is placed directly after its seed flow  -> effect of random insertion positions (flow_seedpos minus flow_ownrand)
#   flow_full     as flow_ownrand without the 300,000 cap (all training flows)  -> effect of the slice under SMOTE (R2 only)
#   off_repro, flow_repro  (cic17 R2 seed 0 CNN-LSTM only) replicas of the saved FULL off arm and flow arm with the original smote_flows(); reproduction check, not an analysis
C5_READOUT = """# C5 pre-declared readout (written before any control result; descriptive, exploratory, no multiplicity adjustment)
Reference values come from the saved FULL arms (p17-v2.4) of the same dataset, rung, model and seed: M_off and M_flow (macro-F1, last-flow rule, threshold 0.5).
For every control arm A the descriptive quantity is the share of the flow-versus-off gap that the arm reproduces: share(A) = (M_A - M_off) / (M_flow - M_off), mean over seeds, with the seed range.
Reading bands (chosen before the run, descriptive only): share >= 0.5 'large part of the gap', 0.2 to 0.5 'moderate part', < 0.2 'small part'. A band is not a test and not a decision rule.
Sequential contrasts: off_unw - off (class weights); off_slice - off (slice); us_slice - off_slice (undersampling, given the slice); flow_ownrand - us_slice (synthetic flows with random positions); flow_seedpos - flow_ownrand (insertion position); flow_full - flow_ownrand (slice under SMOTE).
Reproduction check: off_repro and flow_repro against the saved FULL values of the same seed; differences are reported, not tested (GPU non-determinism is possible).
Interpretation limits: one architecture pair, two datasets, five seeds, two rungs; arms differ from the base protocol in the way stated; no claim is made about SMOTE in general. A coverage explanation is supported only if a dataset-level slice coverage table (job_177) shows families missing from the slice and the per-family recall of C4a shows the loss concentrated there.
"""
import copy
from sklearn.neighbors import NearestNeighbors

# %%
ARMS = {
    "off_repro":    dict(kind="windows", weighted=True, scope=dict(rungs=["R2"], seeds=[0], models=["cnn_lstm"])),
    "flow_repro":   dict(kind="flow_orig", weighted=False, scope=dict(rungs=["R2"], seeds=[0], models=["cnn_lstm"])),
    "off_unw":      dict(kind="windows", weighted=False),
    "off_slice":    dict(kind="slice_windows", weighted=True),
    "us_slice":     dict(kind="flow", smote=False, under=True, cap=True, insertion="random", weighted=False),
    "flow_ownrand": dict(kind="flow", smote=True, under=True, cap=True, insertion="random", weighted=False),
    "flow_seedpos": dict(kind="flow", smote=True, under=True, cap=True, insertion="seed", weighted=False),
    "flow_full":    dict(kind="flow", smote=True, under=True, cap=False, insertion="random", weighted=False, scope=dict(rungs=["R2"])),
}
C5 = P["c5"]; KIND = P["kind"]
def arm_scope_ok(arm, rung, seed, arch=None, ds=None):
    sc = ARMS[arm].get("scope", {})
    return (not sc.get("rungs") or rung in sc["rungs"]) and (not sc.get("seeds") or seed in sc["seeds"]) and (arch is None or not sc.get("models") or arch in sc["models"]) and (not sc.get("datasets") or ds in sc["datasets"])
def c5_slice(seed, n, cap):
    """the same first draw as smote_flows(): rng = default_rng(seed); s0 = rng.integers(0, n - cap) when n > cap."""
    if cap is None or n <= cap: return 0, slice(0, n)
    s0 = int(np.random.default_rng(seed).integers(0, n - cap)); return s0, slice(s0, s0 + cap)
def c5_split(ds, rung, seed, light=False):
    """identical to the first part of experiment(): rung split, validation windows, preprocessing on training flows, overlap, caps drawn with default_rng(seed + 17) in the same order."""
    d = DS[ds]; rng = np.random.default_rng(seed + 17)
    Wtr, Wte = make_rung(ds, rung, seed, None)
    if len(Wtr) < 50 or len(Wte) < 20: return None
    if rung in ("R0", "R0g") or rung.startswith("R1"): va_m = rng.random(len(Wtr)) < 0.10
    else: va_m = np.zeros(len(Wtr), bool); va_m[np.argsort(d["t"][Wtr[:, -1]])[int(0.9 * len(Wtr)):]] = True
    Wva, Wtr2 = Wtr[va_m], Wtr[~va_m]
    if light: return dict(Wtr=Wtr, Wte=Wte, Wtr2=Wtr2)
    trf = np.unique(Wtr); pp = fit_prep(d["X"][trf]); Xs = apply_prep(pp, d["X"])
    ov = overlap_stats(ds, Wtr, Wte, Xs, seed=seed)
    Wva = Wva[cap_idx(len(Wva), max(2000, P["cap_train"] // 5), rng)]; Wte_c = Wte[cap_idx(len(Wte), P["cap_test"], rng)]
    return dict(Wtr=Wtr, Wte=Wte, Wtr2=Wtr2, Wva=Wva, Wte_c=Wte_c, Xs=Xs, ov=ov, rng=rng)
def smote_flows_ctrl(Xtr_flows, ytr, seed, cap, smote, under, insertion):
    """own base-protocol flow arm with switches: slice cap, SMOTE (own implementation of the imblearn algorithm), undersampling to 1:1, insertion of synthetic flows at random stream positions or directly after the seed flow."""
    from imblearn.under_sampling import RandomUnderSampler
    n = len(ytr); rng = np.random.default_rng(seed); s0 = 0
    if cap is not None and n > cap: s0 = int(rng.integers(0, n - cap)); Xtr_flows, ytr = Xtr_flows[s0:s0 + cap], ytr[s0:s0 + cap]; n = cap
    cnt = np.bincount(ytr, minlength=2)
    if len(np.unique(ytr)) < 2 or cnt.min() < 6: return Xtr_flows.astype(np.float32), ytr.astype(np.int64), np.zeros(n, bool), s0
    Xs_, ys_ = Xtr_flows, ytr; pos = np.arange(n, dtype=np.float64); syn = np.zeros(n, bool)
    if smote and cnt.min() / cnt.max() < 1.0:
        mn = int(np.argmin(cnt)); target = int(max(cnt[mn] + 1, np.ceil(0.5 * cnt.max()))); n_new = int(target - cnt[mn])
        idx = np.where(ytr == mn)[0]; Xm = Xtr_flows[idx]; k = int(min(5, len(idx) - 1))
        nbr = NearestNeighbors(n_neighbors=k + 1).fit(Xm).kneighbors(Xm, return_distance=False)[:, 1:]
        base = rng.integers(0, len(idx), n_new); pick = rng.integers(0, k, n_new); gap = rng.random(n_new).astype(np.float32)[:, None]
        Xnew = (Xm[base] + gap * (Xm[nbr[base, pick]] - Xm[base])).astype(np.float32)
        Xs_ = np.vstack([Xtr_flows, Xnew]); ys_ = np.r_[ytr, np.full(n_new, mn)]; syn = np.r_[syn, np.ones(n_new, bool)]
        pos = np.r_[pos, (idx[base].astype(np.float64) + 0.5) if insertion == "seed" else rng.uniform(0, n, n_new)]
    bc = np.bincount(ys_, minlength=2)
    if under and bc.min() < bc.max():
        rus = RandomUnderSampler(sampling_strategy=1.0, random_state=seed); Xs_, ys_ = rus.fit_resample(Xs_, ys_); ix = rus.sample_indices_; pos = pos[ix]; syn = syn[ix]
    o = np.argsort(pos, kind="stable"); return np.asarray(Xs_)[o].astype(np.float32), np.asarray(ys_)[o].astype(np.int64), syn[o], s0
def c5_fam_counts(ds, flows):
    d = DS[ds]; m = d["y"][flows] == 1
    return {str(k): int(v) for k, v in pd.Series(d["fam"][flows][m]).value_counts().items()}
def c5_build(arm, ds, rung, seed, sp, rule="last"):
    cfg = ARMS[arm]; d = DS[ds]; y = d["y"]; Xs = sp["Xs"]; rng = copy.deepcopy(sp["rng"]); tr_all = np.unique(sp["Wtr2"]); n_all = len(tr_all); cap = P["smote_cap"]; syn_frac = 0.0
    info = dict(arm=arm, weighted=bool(cfg["weighted"]), n_train_flows_all=int(n_all), train_attack_flow_frac_all=float(y[tr_all].mean()) if n_all else np.nan)
    if cfg["kind"] == "windows":
        Wt = sp["Wtr2"][cap_idx(len(sp["Wtr2"]), P["cap_train"], rng)]; Xtr, ytr = Xs[Wt], win_label(ds, Wt, rule)
    elif cfg["kind"] == "slice_windows":
        s0, sl = c5_slice(seed, n_all, cap); fl = tr_all[sl]; Ws = windows_of(fl); Ws = Ws[cap_idx(len(Ws), P["cap_train"], rng)]; Xtr, ytr = Xs[Ws], win_label(ds, Ws, rule)
        info.update(slice_s0=s0, n_slice_flows=int(len(fl)), slice_attack_flow_counts=json.dumps(c5_fam_counts(ds, fl)))
    else:
        if cfg["kind"] == "flow_orig":
            Xf, yf, is_syn = smote_flows(Xs[tr_all], y[tr_all], seed, cap); s0 = c5_slice(seed, n_all, cap)[0]
        else:
            Xf, yf, is_syn, s0 = smote_flows_ctrl(Xs[tr_all], y[tr_all], seed, cap if cfg["cap"] else None, cfg["smote"], cfg["under"], cfg["insertion"])
        used = tr_all[c5_slice(seed, n_all, cap if (cfg["kind"] == "flow_orig" or cfg["cap"]) else None)[1]]
        Wf = windows_of(np.arange(len(yf))); Wf = Wf[cap_idx(len(Wf), P["cap_train"], rng)]
        Xtr = Xf[Wf]; ytr = yf[Wf[:, -1]] if rule == "last" else yf[Wf].max(1); syn_frac = float(is_syn[Wf].any(1).mean()) if len(Wf) else 0.0
        info.update(slice_s0=s0, n_slice_flows=int(len(used)), slice_attack_flow_counts=json.dumps(c5_fam_counts(ds, used)), n_flows_after_resampling=int(len(yf)), synth_flow_frac_after_resampling=float(is_syn.mean()) if len(is_syn) else 0.0)
    info.update(synth_window_frac=syn_frac, n_train_used=int(len(ytr)), train_window_attack_frac=float(np.mean(ytr)) if len(ytr) else np.nan)
    return Xtr, ytr, info
def c5_fit(ds, rung, arch, seed, arm, rule, sp, Xtr, ytr, info):
    tag = f"{ds}_{rung}_{arch}_{arm}_{rule}_s{seed}_{MODE}_{MODEL_VERSION}"
    pf = SUB["predictions"] / f"{tag}.parquet"; mf = SUB["predictions"] / f"{tag}.json"
    d = DS[ds]; Xs = sp["Xs"]; Wva, Wte_c = sp["Wva"], sp["Wte_c"]
    Xva_w, yva = Xs[Wva], win_label(ds, Wva, rule); Xte_w, yte = Xs[Wte_c], win_label(ds, Wte_c, rule)
    if len(np.unique(ytr)) < 2: return None
    t0 = time.time(); fb0 = _PRED_STATS["fp32_fallback_rows"]; weighted = bool(ARMS[arm]["weighted"])
    if arch in DL_MODELS: model = train_dl(arch, Xtr, ytr, Xva_w, yva, seed, tag, weighted=weighted); p1 = predict_dl(model, Xte_w)
    else:
        model = fit_gbdt(arch, gbdt_view(arch, Xtr), ytr, gbdt_view(arch, Xva_w), yva, seed, weighted=weighted)
        if model is None: return None
        p1 = model.predict_proba(gbdt_view(arch, Xte_w))[:, 1]
    pd.DataFrame({"win_end": Wte_c[:, -1], "y": yte, "p1": p1, "fam": d["fam"][Wte_c[:, -1]], "day": d["day"][Wte_c[:, -1]], "t": d["t"][Wte_c[:, -1]]}).to_parquet(pf, index=False)
    res = dict(dataset=ds, rung=rung, model=arch, seed=seed, smote=arm, rule=rule, train_sec=round(time.time() - t0, 1), fp32_fallback_rows=_PRED_STATS["fp32_fallback_rows"] - fb0, **sp["ov"], **info, **metrics(yte, p1))
    mf.write_text(json.dumps(res, default=float)); return res
def c5_done(ds, rung, arch, seed, arm, rule="last"):
    tag = f"{ds}_{rung}_{arch}_{arm}_{rule}_s{seed}_{MODE}_{MODEL_VERSION}"; return (SUB["predictions"] / f"{tag}.parquet").exists() and (SUB["predictions"] / f"{tag}.json").exists()
def c5_expected():
    out = []
    for ds in P["datasets"]:
        for rung in C5["rungs"]:
            for seed in C5["seeds"]:
                for arm in C5["arms"]:
                    if not arm_scope_ok(arm, rung, seed, None, ds): continue
                    for arch in P["models"]:
                        if arm_scope_ok(arm, rung, seed, arch, ds): out.append((ds, rung, arch, seed, arm))
    return out
(SUB["config"] / "C5_READOUT_PREDECLARED.md").write_text(C5_READOUT, encoding="utf-8") if not (SUB["config"] / "C5_READOUT_PREDECLARED.md").exists() else None
GC_C5 = ("2026-11-20", "C5 control arms and slice-coverage check: EXPLORATORY post-look, written after the FULL (p17-v2.4) and remedial C1-C3 results were seen",
         "separates the confounded components of the base-protocol flow arm", "No pre-declared hypothesis, gate, margin, seed or verdict changed; no multiplicity adjustment; new file P17_pipeline_v2_5_controls.py (version p17-v2.5-controls); p17-v2.4 files untouched; arms and readout in config/C5_READOUT_PREDECLARED.md")
GATE_CHANGELOG.append(GC_C5)
(SUB["config"] / "GATE_CHANGELOG_ENTRY_C5.md").write_text(" | ".join(GC_C5) + "\n", encoding="utf-8")
(ROOT / "run_logs").mkdir(parents=True, exist_ok=True)

# %% [markdown]
# ## C5a · Slice coverage (CPU, no training): which attack families fall inside the contiguous 300,000-flow slice of the flow arm
# %%
def c5_coverage():
    rows, summ = [], []
    for ds in P["datasets"]:
        for rung in C5["rungs"]:
            for seed in C5["seeds"]:
                sp = c5_split(ds, rung, seed, light=True)
                if sp is None: continue
                d = DS[ds]; y = d["y"]; tr_all = np.unique(sp["Wtr2"]); n = len(tr_all); s0, sl = c5_slice(seed, n, P["smote_cap"]); fl = tr_all[sl]
                fa, fs = pd.Series(d["fam"][tr_all][y[tr_all] == 1]).value_counts(), pd.Series(d["fam"][fl][y[fl] == 1]).value_counts()
                lw = sp["Wte"][:, -1]; ft = pd.Series(d["fam"][lw][y[lw] == 1]).value_counts()
                for f_ in sorted(set(fa.index) | set(ft.index)):
                    rows.append(dict(dataset=ds, rung=rung, seed=seed, family=f_, train_flows_all=int(fa.get(f_, 0)), train_flows_slice=int(fs.get(f_, 0)), share_of_family_flows_in_slice=float(fs.get(f_, 0) / fa.get(f_, 1)) if fa.get(f_, 0) else np.nan,
                                     test_windows=int(ft.get(f_, 0)), absent_from_slice=bool(fs.get(f_, 0) == 0), under_100_in_slice=bool(fs.get(f_, 0) < 100)))
                tw = ft.sum(); absent = [f_ for f_ in ft.index if fs.get(f_, 0) == 0]; low = [f_ for f_ in ft.index if fs.get(f_, 0) < 100]
                summ.append(dict(dataset=ds, rung=rung, seed=seed, n_train_flows=int(n), n_slice_flows=int(len(fl)), slice_start_fraction=float(s0 / max(n, 1)), slice_t_start=float(d["t"][fl].min()) if len(fl) else np.nan, slice_t_end=float(d["t"][fl].max()) if len(fl) else np.nan,
                                 train_t_start=float(d["t"][tr_all].min()), train_t_end=float(d["t"][tr_all].max()), attack_frac_all=float(y[tr_all].mean()), attack_frac_slice=float(y[fl].mean()) if len(fl) else np.nan,
                                 test_attack_families=int(len(ft)), families_absent_from_slice=int(len(absent)), absent_list=";".join(map(str, absent)), share_test_attack_windows_in_absent=float(ft[absent].sum() / tw) if tw else np.nan,
                                 share_test_attack_windows_in_under100=float(ft[low].sum() / tw) if tw else np.nan))
                print(f"  coverage {ds} {rung} s{seed}: slice {len(fl):,}/{n:,} flows, families absent {len(absent)}/{len(ft)}", flush=True)
    A, S = pd.DataFrame(rows), pd.DataFrame(summ); save_csv(A, SUB["tables"] / "c5_slice_coverage_by_family.csv"); save_csv(S, SUB["tables"] / "c5_slice_coverage_summary.csv")
    g = S.groupby(["dataset", "rung"]).agg(seeds=("seed", "nunique"), mean_slice_start_fraction=("slice_start_fraction", "mean"), mean_attack_frac_all=("attack_frac_all", "mean"), mean_attack_frac_slice=("attack_frac_slice", "mean"),
                                           mean_families_absent=("families_absent_from_slice", "mean"), max_families_absent=("families_absent_from_slice", "max"), mean_share_test_windows_in_absent=("share_test_attack_windows_in_absent", "mean"),
                                           mean_share_test_windows_under100=("share_test_attack_windows_in_under100", "mean")).reset_index()
    save_csv(g, SUB["tables"] / "c5_slice_coverage_by_dataset_rung.csv")
    lines = [f"# COVERAGE_AUDIT_C5 ({MODEL_VERSION})", f"Run {time.ctime()} | mode {MODE} | LOCAL_DUMMY={LOCAL_DUMMY}", "**EXPLORATORY, post-look. CPU, no training. Same rung splits and slice draw as the flow arm of p17-v2.4 (seed, cap 300,000, first rng draw).**", "",
             "Slice = contiguous block of the sorted unique training flows (training windows minus validation windows), start s0 = default_rng(seed).integers(0, n - cap). `absent` = no attack flow of that family inside the slice.", "", g.round(4).to_markdown(index=False), "",
             "Per seed:", S.round(4).drop(columns=["slice_t_start", "slice_t_end", "train_t_start", "train_t_end"]).to_markdown(index=False), "", "Per family (see tables/c5_slice_coverage_by_family.csv).",
             "", "missing outputs: " + (", ".join(f for f in ["tables/c5_slice_coverage_by_family.csv", "tables/c5_slice_coverage_summary.csv", "tables/c5_slice_coverage_by_dataset_rung.csv"] if not (OUT / f).exists()) or "none")]
    save_text("\n".join(lines), OUT / "COVERAGE_AUDIT_C5.md")
    (ROOT / "run_logs" / "C5_COVERAGE.DONE").write_text(f"{MODEL_VERSION} {time.ctime()}\n"); status("DONE C5 coverage")

# %% [markdown]
# ## C5b · Control arms (GPU)
# %%
def c5_controls():
    exp = c5_expected(); rows = []; total = len(exp); t0 = time.time(); k = 0
    for ds in P["datasets"]:
        for rung in C5["rungs"]:
            for seed in C5["seeds"]:
                arms = [a for a in C5["arms"] if arm_scope_ok(a, rung, seed, None, ds)]
                todo = [(a, m) for a in arms for m in P["models"] if arm_scope_ok(a, rung, seed, m, ds) and not c5_done(ds, rung, m, seed, a)]
                sp = None
                for arm in arms:
                    tr = None
                    for arch in P["models"]:
                        if not arm_scope_ok(arm, rung, seed, arch, ds): continue
                        if (arm, arch) not in todo:
                            r = json.loads((SUB["predictions"] / f"{ds}_{rung}_{arch}_{arm}_last_s{seed}_{MODE}_{MODEL_VERSION}.json").read_text()); rows.append(r); k += 1; continue
                        if sp is None: sp = c5_split(ds, rung, seed)
                        if sp is None: break
                        if tr is None: tr = c5_build(arm, ds, rung, seed, sp)
                        r = c5_fit(ds, rung, arch, seed, arm, "last", sp, tr[0], tr[1], tr[2]); k += 1
                        if r: rows.append(r); print(f"  [{k}/{total}] {ds} {rung} {arch} {arm} s{seed}: macroF1 {r.get('macro_f1', np.nan):.4f} recall {r.get('attack_recall', np.nan):.3f} fpr {r.get('fpr', np.nan):.3f} synth {r.get('synth_window_frac', 0):.2f} ({(time.time() - t0) / 60:.0f} min)", flush=True)
                    tr = None
                status(f"C5 {ds} {rung} s{seed} done ({k}/{total})")
    R = pd.DataFrame(rows); save_csv(R, SUB["tables"] / f"c5_controls_{P['tag'].lower()}.csv")
    done_n = sum(1 for e in exp if c5_done(e[0], e[1], e[2], e[3], e[4])); miss = total - done_n
    g = R.groupby(["dataset", "rung", "model", "smote"]).agg(seeds=("seed", "nunique"), macro_f1=("macro_f1", "mean"), attack_recall=("attack_recall", "mean"), fpr=("fpr", "mean"), n_train_used=("n_train_used", "mean"), synth_window_frac=("synth_window_frac", "mean")).reset_index() if len(R) else R
    lines = [f"# CONTROLS_RUN_SUMMARY_C5_{P['tag']} ({MODEL_VERSION})", f"Run {time.ctime()} | mode {MODE} | LOCAL_DUMMY={LOCAL_DUMMY}", "**EXPLORATORY, post-look; descriptive means only. The comparison with the saved FULL arms is made by job_180 (P17_remedial_C6_v1.0.py).**", "",
             f"Experiments expected {total}, completed {done_n}, missing {miss}", "", g.round(4).to_markdown(index=False) if len(g) else "_none_", "", "missing outputs: " + (str(miss) if miss else "none")]
    save_text("\n".join(lines), OUT / f"CONTROLS_RUN_SUMMARY_C5_{P['tag']}.md")
    if miss == 0: (ROOT / "run_logs" / f"C5_{P['tag']}.DONE").write_text(f"{MODEL_VERSION} {time.ctime()} experiments={total}\n"); status(f"DONE C5 controls {P['tag']}: {total} experiments")
    else: status(f"C5 controls {P['tag']} INCOMPLETE: {miss} of {total} missing (marker not written)")
if KIND == "coverage": c5_coverage()
elif KIND == "controls": c5_controls()
else: raise RuntimeError(f"unknown profile kind {KIND}")
