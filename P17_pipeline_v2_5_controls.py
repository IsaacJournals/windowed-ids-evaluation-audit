# P17_pipeline_v2_5_controls.py  (NEW versioned entry file, 20 Nov 2026; version p17-v2.5-controls; EXPLORATORY post-look C5 modes only)
# This file does NOT contain a copy of the pipeline. It reads the unmodified p17-v2.4 pipeline (MI10_P17/P17_pipeline.py, read-only; size and SHA-256 are checked), keeps its lines 1-889
# (configuration, data loading, rungs, models, experiment()), applies the dated patches below (each asserted to match exactly once), appends MI10_P17/P17_c5_body_v1.0.py (the C5 control arms and the slice-coverage check)
# and executes the result. The generated source is saved to MI10_P17/project_outputs_C5/config/P17_pipeline_v2_5_controls_GENERATED.py before it runs, so the executed code is on record.
# Modes (exported by the runner as P17_MODE; never defaulted, never inherited from another variable, lesson R26): CONTROLS_C5_COVERAGE (CPU), CONTROLS_C5_CIC17 (GPU), CONTROLS_C5_UNSW (GPU).
# Neither P17_pipeline.py (p17-v2.4) nor any file of project_outputs/ is written.
import os, sys, hashlib
from pathlib import Path
V24_SIZE = 139277; V24_SHA256 = "421609524ff4ba0ffc0a8c9e42c4283514865220fab8432a41cbe82edbfaa7fb"
if os.environ.get("P17_LOCAL_DUMMY") == "1": _D = Path(os.environ["P17_V24_DIR"]); _R = Path("./MI10_P17_local")
else:
    if not os.path.exists("/content/drive/MyDrive"):
        from google.colab import drive; drive.mount("/content/drive")
    _D = Path("/content/drive/MyDrive/MI10_P17"); _R = _D
_raw = (_D / "P17_pipeline.py").read_bytes()
if len(_raw) != V24_SIZE or hashlib.sha256(_raw).hexdigest() != V24_SHA256:
    raise RuntimeError(f"P17_pipeline.py is not the p17-v2.4 file this wrapper was written for (size {len(_raw)}, sha256 {hashlib.sha256(_raw).hexdigest()}); stop and ask for a new wrapper version.")
src = _raw.decode("utf-8").split("\n"); head = src[:889]
txt = "\n".join(head)
def rep(old, new, count=1):
    global txt
    assert txt.count(old) == count, (txt.count(old), old[:80])
    txt = txt.replace(old, new)
# 1 header note
rep("# %% [markdown]\n# # MI-10 Paper 17", "# %% [markdown]\n# **P17 pipeline v2.5-controls (NEW FILE, 20 Nov 2026).** Derived from P17_pipeline.py p17-v2.4 (Drive id REMOVED, modified 14 Nov 2026 06:32 UTC; that file is NOT modified). "
    "Only the exploratory post-look C5 modes exist here (CONTROLS_C5_COVERAGE, CONTROLS_C5_CIC17, CONTROLS_C5_UNSW); the FULL, STANDARD, PHASE0 and sweep modes of v2.4 are not available in this file. Outputs go to MI10_P17/project_outputs_C5/, never to project_outputs/.\n#\n# # MI-10 Paper 17")
# 2 MODE: no default (lesson R26); unknown mode is an error, never a fallback
rep('MODE = _os.environ.get("P17_MODE", "STANDARD_RUN")', 'MODE = _os.environ.get("P17_MODE", "")')
rep('MODEL_VERSION = "p17-v2.4"', 'MODEL_VERSION = "p17-v2.5-controls"')
# 3 profiles
a = txt.index("PROFILES = {"); b = txt.index("P = PROFILES[MODE]")
newprof = '''_C5BASE = dict(_COMMON, models=["cnn_lstm", "lgbm_flow"], seeds=[0, 1, 2, 3, 4], models2=[], rule_rungs=[], epochs=8, patience=3, cap_train=200_000, cap_test=300_000, block_s=300, block_sweep=[], gbdt_trees=400, lat_n=0, boot=0)
_C5ARMS = ["off_repro", "flow_repro", "off_unw", "off_slice", "us_slice", "flow_ownrand", "flow_seedpos", "flow_full"]
PROFILES = {
    "CONTROLS_C5_COVERAGE": dict(_C5BASE, datasets=["cic17", "unsw"], needs_gpu=False, kind="coverage", tag="COVERAGE", c5=dict(rungs=["R0", "R2"], seeds=[0, 1, 2, 3, 4], arms=[])),
    "CONTROLS_C5_CIC17":    dict(_C5BASE, datasets=["cic17"], needs_gpu=True, kind="controls", tag="CIC17", c5=dict(rungs=["R0", "R2"], seeds=[0, 1, 2, 3, 4], arms=_C5ARMS)),
    "CONTROLS_C5_UNSW":     dict(_C5BASE, datasets=["unsw"], needs_gpu=True, kind="controls", tag="UNSW", c5=dict(rungs=["R0", "R2"], seeds=[0, 1, 2, 3, 4], arms=[a_ for a_ in _C5ARMS if a_ not in ("off_repro", "flow_repro")])),
}
if MODE not in PROFILES: raise RuntimeError(f"P17_MODE={MODE!r} is not a mode of pipeline p17-v2.5-controls (known: {sorted(PROFILES)}). The mode is never defaulted (lesson R26).")
'''
txt = txt[:a] + newprof + txt[b:]
# 4 local dummy block
a = txt.index("if LOCAL_DUMMY:\n    MODE = os.environ.get(\"P17_DUMMY_MODE\""); b = txt.index("_FAULT = os.environ.get")
dummy = '''if LOCAL_DUMMY:                                           # dummy sizes only; the profile is chosen by P17_MODE exactly as on the runner (never by a separate dummy variable)
    P = dict(PROFILES[MODE]); USE_DRIVE = False
    P.update(block_s=1800, purge_s=0, purge_flows=1, gbdt_trees=20, lat_n=0, cap_train=4000, cap_test=4000, boot=0, smote_cap=int(os.environ.get("P17_DUMMY_SMOTE_CAP", "90")), epochs=1, patience=1, seeds=[0, 1])
    P["c5"] = dict(P["c5"], seeds=[0, 1]); P["datasets"] = P["datasets"]
    GATES.update(UNIV_MIN_FLOWS=6, UNIV_MIN_BLOCKS=2); R2FS.update(MIN_FLOWS=3, EXP_MIN_WIN=2)
'''
txt = txt[:a] + dummy + txt[b:]
# 5 GPU check
rep('if MODE not in ("SMOKE_TEST", "PREP") and DEVICE != "cuda" and not LOCAL_DUMMY:', 'if P.get("needs_gpu", True) and DEVICE != "cuda" and not LOCAL_DUMMY:')
rep('OUT = ROOT / ("project_outputs_GAPSWEEP2" if MODE == "GAPSWEEP2" else "project_outputs")     # v2.4: GAPSWEEP2 never overwrites the v2.2/v2.3 outputs',
    'OUT = ROOT / "project_outputs_C5"                                         # v2.5: control arms never write to project_outputs/ (FULL outputs of p17-v2.4)\nassert OUT.name == "project_outputs_C5"')
rep('print({"PREP": "Est. ~30-45 min', 'print({"CONTROLS_C5_COVERAGE": "Est. ~5-15 min CPU (no training)", "CONTROLS_C5_CIC17": "Est. not measured; about 4-8 h on T4 (112 experiments; resume = Run all)", "CONTROLS_C5_UNSW": "Est. not measured; about 4-8 h on T4 (110 experiments; resume = Run all)", "PREP": "Est. ~30-45 min')

_body = (_D / "P17_c5_body_v1.0.py").read_text(encoding="utf-8")
_gen = txt + "\n" + _body
_gp = _R / "project_outputs_C5" / "config" / "P17_pipeline_v2_5_controls_GENERATED.py"; _gp.parent.mkdir(parents=True, exist_ok=True); _gp.write_text(_gen, encoding="utf-8")
exec(compile(_gen, str(_gp), "exec"), globals())
