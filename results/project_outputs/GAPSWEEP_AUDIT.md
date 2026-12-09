# GAPSWEEP_AUDIT - Paper 17 (temporal-gap dose-response, user-approved 13 Nov 2026)
Mode **GAPSWEEP** | p17-v2.2 | Fri Nov 13 17:50:57 2026 | account ACCOUNT_REMOVED
**Not confirmatory: FULL_PAPER_RUN repeats this sweep; GAPSWEEP numbers are a pilot for the new pre-declared H4.**

## Traffic-light verdict
| Question | Light | Why (one line) |
|---|---|---|
| H4 (new, pre-declared 13 Nov): does CNN-LSTM macro-F1 fall as the median train-test time gap grows (slope on log10 gap, 95% CI < 0)? | 🟡 | cic17: CNN-LSTM slope -0.2508 per decade (CI -0.3979 to -0.1038, n=5), LightGBM -0.1224, difference -0.1284 (CI -0.2200 to -0.0368); unsw: CNN-LSTM slope +0.0062 per decade (CI +0.0028 to +0.0095, n=5), LightGBM +0.0042, difference +0.0020 (CI +0.0004 to +0.0036) |

**Overall: 🟡 H4 PARTIAL**

Pre-declaration: config/PREDECLARED_H4_GAPSWEEP.md (written before the first sweep experiment).

Rows flagged nonfinite_preds: 0 of 100 (flagged rows have NaN primary metrics and are dropped from slope fits; see fs_* columns in tables/gap_sweep.csv). Rows with fp32-fallback windows: 2.

## Slope fits (per decade of median gap; all metrics; secondary rows marked)
| dataset | model | metric | kind | slope | slope_sd | ci_lo | ci_hi | n_seeds | p | blocks |
|---|---|---|---|---|---|---|---|---|---|---|
| cic17 | cnn_lstm | auc | slope | -0.0442 | 0.0412 | -0.0954 | 0.0070 | 5 | 0.0744 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | ba | slope | -0.1239 | 0.0994 | -0.2473 | -0.0004 | 5 | 0.0495 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | macro_f1 | slope | -0.2508 | 0.1184 | -0.3979 | -0.1038 | 5 | 0.0091 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | pr_auc | slope | -0.5168 | 0.2394 | -0.8141 | -0.2195 | 5 | 0.0085 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | auc | slope | 0.0186 | 0.0256 | -0.0132 | 0.0503 | 5 | 0.1797 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | ba | slope | -0.0252 | 0.0601 | -0.0999 | 0.0494 | 5 | 0.4009 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | macro_f1 | slope | -0.1224 | 0.0711 | -0.2107 | -0.0341 | 5 | 0.0183 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | pr_auc | slope | -0.2016 | 0.1753 | -0.4193 | 0.0161 | 5 | 0.0619 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | auc | slope | 0.0002 | 0.0002 | -0.0000 | 0.0004 | 5 | 0.0639 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | ba | slope | 0.0011 | 0.0012 | -0.0004 | 0.0026 | 5 | 0.1171 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | macro_f1 | slope | 0.0062 | 0.0027 | 0.0028 | 0.0095 | 5 | 0.0071 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | pr_auc | slope | 0.0017 | 0.0012 | 0.0002 | 0.0031 | 5 | 0.0330 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | auc | slope | 0.0001 | 0.0001 | 0.0000 | 0.0002 | 5 | 0.0161 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | ba | slope | 0.0018 | 0.0011 | 0.0005 | 0.0032 | 5 | 0.0197 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | macro_f1 | slope | 0.0042 | 0.0020 | 0.0016 | 0.0067 | 5 | 0.0102 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | pr_auc | slope | 0.0008 | 0.0004 | 0.0003 | 0.0012 | 5 | 0.0089 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | auc | slope difference (secondary) | -0.0628 | 0.0516 | -0.1269 | 0.0013 | 5 | 0.0530 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | ba | slope difference (secondary) | -0.0986 | 0.1209 | -0.2488 | 0.0515 | 5 | 0.1423 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | macro_f1 | slope difference (secondary) | -0.1284 | 0.0738 | -0.2200 | -0.0368 | 5 | 0.0177 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | pr_auc | slope difference (secondary) | -0.3152 | 0.2365 | -0.6089 | -0.0215 | 5 | 0.0408 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | auc | slope difference (secondary) | 0.0001 | 0.0001 | -0.0001 | 0.0002 | 5 | 0.1797 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | ba | slope difference (secondary) | -0.0008 | 0.0009 | -0.0019 | 0.0004 | 5 | 0.1410 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | macro_f1 | slope difference (secondary) | 0.0020 | 0.0013 | 0.0004 | 0.0036 | 5 | 0.0256 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | pr_auc | slope difference (secondary) | 0.0009 | 0.0009 | -0.0002 | 0.0020 | 5 | 0.0771 | 60;300;900;1800;3600 |

## Test mix per block size (large blocks can change the attack mix: read macro-F1 slopes with BA/AUC slopes)
| dataset | block_s | model | median_gap_s | p10_gap_s | shared_flow_frac | test_attack_frac | test_families | test_families_unseen | r2_max_share_dev | n_test_win | n_train_win |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cic17 | 60 | cnn_lstm | 60.0217 | 60.0002 | 0.0000 | 0.2045 | 10.0000 | 0.0000 | 0.0539 | 717485.8000 | 1577171.4000 |
| cic17 | 60 | lgbm_flow | 60.0217 | 60.0002 | 0.0000 | 0.2045 | 10.0000 | 0.0000 | 0.0539 | 717485.8000 | 1577171.4000 |
| cic17 | 300 | cnn_lstm | 122.4771 | 60.0016 | 0.0000 | 0.1823 | 10.0000 | 0.0000 | 0.1569 | 700359.6000 | 2000570.8000 |
| cic17 | 300 | lgbm_flow | 122.4771 | 60.0016 | 0.0000 | 0.1823 | 10.0000 | 0.0000 | 0.1569 | 700359.6000 | 2000570.8000 |
| cic17 | 900 | cnn_lstm | 336.0000 | 108.0104 | 0.0000 | 0.0354 | 5.8000 | 0.0000 | 0.2500 | 510699.6000 | 2280632.8000 |
| cic17 | 900 | lgbm_flow | 336.0000 | 108.0104 | 0.0000 | 0.0354 | 5.8000 | 0.0000 | 0.2500 | 510699.6000 | 2280632.8000 |
| cic17 | 1800 | cnn_lstm | 616.7963 | 167.9444 | 0.0000 | 0.0121 | 4.2000 | 0.0000 | 0.2500 | 515364.0000 | 2289277.0000 |
| cic17 | 1800 | lgbm_flow | 616.7963 | 167.9444 | 0.0000 | 0.0121 | 4.2000 | 0.0000 | 0.2500 | 515364.0000 | 2289277.0000 |
| cic17 | 3600 | cnn_lstm | 1124.3830 | 228.0191 | 0.0000 | 0.0347 | 3.2000 | 0.0000 | 0.2500 | 486596.0000 | 2327372.8000 |
| cic17 | 3600 | lgbm_flow | 1124.3830 | 228.0191 | 0.0000 | 0.0347 | 3.2000 | 0.0000 | 0.2500 | 486596.0000 | 2327372.8000 |
| unsw | 60 | cnn_lstm | 86.6024 | 65.0019 | 0.0000 | 0.1268 | 9.0000 | 0.0000 | 0.0422 | 639541.6000 | 1085880.0000 |
| unsw | 60 | lgbm_flow | 86.6024 | 65.0019 | 0.0000 | 0.1268 | 9.0000 | 0.0000 | 0.0422 | 639541.6000 | 1085880.0000 |
| unsw | 300 | cnn_lstm | 157.0044 | 78.6031 | 0.0000 | 0.1263 | 9.0000 | 0.0000 | 0.0396 | 628790.8000 | 1720581.4000 |
| unsw | 300 | lgbm_flow | 157.0044 | 78.6031 | 0.0000 | 0.1263 | 9.0000 | 0.0000 | 0.0396 | 628790.8000 | 1720581.4000 |
| unsw | 900 | cnn_lstm | 354.8111 | 119.2047 | 0.0000 | 0.1298 | 9.0000 | 0.0000 | 0.0399 | 616589.8000 | 1862496.8000 |
| unsw | 900 | lgbm_flow | 354.8111 | 119.2047 | 0.0000 | 0.1298 | 9.0000 | 0.0000 | 0.0399 | 616589.8000 | 1862496.8000 |
| unsw | 1800 | cnn_lstm | 722.2301 | 188.8069 | 0.0000 | 0.1247 | 9.0000 | 0.0000 | 0.0435 | 643537.8000 | 1865055.2000 |
| unsw | 1800 | lgbm_flow | 722.2301 | 188.8069 | 0.0000 | 0.1247 | 9.0000 | 0.0000 | 0.0435 | 643537.8000 | 1865055.2000 |
| unsw | 3600 | cnn_lstm | 1222.7315 | 269.8093 | 0.0000 | 0.1416 | 9.0000 | 0.0000 | 0.0483 | 623441.2000 | 1899626.8000 |
| unsw | 3600 | lgbm_flow | 1222.7315 | 269.8093 | 0.0000 | 0.1416 | 9.0000 | 0.0000 | 0.0483 | 623441.2000 | 1899626.8000 |

## Gate changelog
- 2026-11-12 | Stage 1 design approved by user | design | H1 R1-R3 >= 0.10; H2/H3 'CI includes 0'; NetFlow-v2 cross-dataset
- 2026-11-12 | red-team MUST-FIX (binding brief update 09:50 IST) | red team | H1 -> dose-response slope with attack mix fixed; H2/H3 -> TOST, >= 5 seeds; day-held-out -> separate descriptive rung (P18 scope); NetFlow cross-dataset dropped; two window-labelling rules; fit-before-split rung R0g
- 2026-11-12 | notebook build | build agent | all gates provisional; PHASE0 pending
- 2026-11-13 | USER-APPROVED 13 Nov 2026 12:05 IST (Phase 0 review, decision 5); written BEFORE any GAPSWEEP/FULL result | reframe to honest null on overlap + temporal-gap dose-response; target Q2 (JNCA / Computer Networks) | H1 (overlap) kept as pre-declared and additionally reported as a TOST equivalence null: per-seed predicted gain (slope x R1_k1 overlap) within +/-0.02 (90% CI). NEW pre-declared H4 (temporal gap): per (dataset, model) and seed, OLS slope of macro-F1 on log10(median train-test gap, s) across R2 block sizes {60, 300, 900, 1800, 3600} s; PASS if the CNN-LSTM mean slope has a 95% t-CI entirely < 0 on >= 2 datasets (CICIDS-2017, UNSW-NB15), 5 seeds; LightGBM slope and the CNN-LSTM - LightGBM slope difference are secondary/descriptive. Median gap = median over test windows of the time from the window's last flow to the nearest training flow (overlap_stats). New mode GAPSWEEP; FULL block_sweep set to the same 5 sizes, both datasets, all seeds.
- 2026-11-13 | v2.1 build note | implementation | universe for every block size = the block_s=300 universe (same as the ladder); test prevalence, test families and R2 family-share deviation are logged per block size because large blocks can change the test attack mix
- 2026-11-13 | v2.2 bug-fix note (NO gate, hypothesis, threshold, seed, block size or design change) | implementation / FAILED_PATHS | job_76 GAPSWEEP crashed (roc_auc_score: Input contains NaN) because test windows outside the training min-max range are scaled far beyond fp16 range and overflow under CUDA autocast; predict_dl now recomputes non-finite rows in fp32 (finite rows unchanged); metrics() no longer crashes on residual non-finite predictions: it logs the count, sets the primary metrics to NaN, keeps finite-subset values as fs_* columns and flags the row (nonfinite_preds). Diagnostics added per row: fp32_fallback_rows, test_absmax_scaled, test_nonfinite_inputs. See P17_FAILED_PATHS.md.

## Plain-language summary
- Each block size changes how far (in time) the test windows sit from the nearest training flow. H4 asks whether the CNN-LSTM's macro-F1 drops as that distance grows.
- Balanced accuracy and AUC slopes are shown because macro-F1 also moves when the share of attacks in the test set changes.
- Next action: review GAPSWEEP_AUDIT with the user; the confirmatory H4 test is the FULL_PAPER_RUN sweep (same 5 block sizes, both datasets, 5 seeds).