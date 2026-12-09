# GAPSWEEP_AUDIT - Paper 17 (temporal-gap dose-response, user-approved 13 Nov 2026)
Mode **GAPSWEEP2** | p17-v2.4 | Sat Nov 14 09:23:06 2026 | account ACCOUNT_REMOVED | sweep assignment **R2FS (family-stratified, design change 14 Nov 2026)**
**Not confirmatory: FULL_PAPER_RUN repeats this sweep; GAPSWEEP numbers are a pilot for the new pre-declared H4.**

## Traffic-light verdict
| Question | Light | Why (one line) |
|---|---|---|
| H4 (pre-declared 13 Nov; declared, expected not supported - see H4-M): does CNN-LSTM macro-F1 fall as the median train-test time gap grows (slope on log10 gap, 95% CI < 0)? | 🟡 | cic17: CNN-LSTM slope -0.0970 per decade (CI -0.1298 to -0.0643, n=5), LightGBM -0.2142, difference +0.1172 (CI +0.0208 to +0.2136); unsw: CNN-LSTM slope +0.0053 per decade (CI +0.0019 to +0.0088, n=5), LightGBM +0.0041, difference +0.0012 (CI -0.0007 to +0.0031) |
| H4-M (pre-declared 14 Nov): with the test attack mix held fixed, does CNN-LSTM performance fall as the median train-test gap grows? (M1 AUC+BA slopes; M2 family-stratified prevalence-matched macro-F1 slope; 95% CI < 0) | 🔴 | cic17: AUC -0.0222 (-0.0491 to +0.0047), BA -0.1425 (-0.1921 to -0.0929), M2 F1 +0.0046 (-0.0169 to +0.0261, valid seeds 5) -> M1 not met, M2 not met; unsw: AUC +0.0002 (+0.0000 to +0.0005), BA +0.0016 (+0.0008 to +0.0025), M2 F1 +0.0057 (+0.0028 to +0.0087, valid seeds 5) -> M1 not met, M2 not met |

**Overall: 🟡 H4 PARTIAL | 🔴 H4-M FAIL**

Pre-declaration: config/PREDECLARED_H4_GAPSWEEP.md (written before the first sweep experiment).

## FAMILY CHECK (R2FS, computed before any sweep training; tables/gap_sweep_family_counts.csv, data_audit/sweep_universe.csv)
- cic17: PASS | kept families 5 [np.str_('Bot'), np.str_('DDoS'), np.str_('FTP-Patator'), np.str_('PortScan'), np.str_('SSH-Patator')] | dropped from the sweep (not splittable at every block size) [np.str_('DoS Hulk'), np.str_('DoS Slowhttptest'), np.str_('DoS slowloris'), np.str_('Web Attack - Brute Force'), np.str_('Web Attack - XSS')] | min expected capped test windows per family over seeds: Bot: 135/125/97/78/76; DDoS: 8268/9090/7208/7416/7161; FTP-Patator: 542/564/597/141/1070; PortScan: 11278/13289/3729/6296/6076; SSH-Patator: 456/397/434/406/502 (blocks [60, 300, 900, 1800, 3600]) | rows below 30 windows: 0; assignment violations: 0
- unsw: PASS | kept families 8 [np.str_('Analysis'), np.str_('Backdoor'), np.str_('DoS'), np.str_('Exploits'), np.str_('Fuzzers'), np.str_('Generic'), np.str_('Reconnaissance'), np.str_('Shellcode')] | dropped from the sweep (not splittable at every block size) [np.str_('Worms')] | min expected capped test windows per family over seeds: Analysis: 171/173/188/174/184; Backdoor: 154/163/199/188/182; DoS: 1211/1116/1460/1329/1332; Exploits: 3444/3261/3511/3133/3027; Fuzzers: 1853/1733/1570/1573/1560; Generic: 15054/15781/14774/14970/17384; Reconnaissance: 1106/1081/1081/964/915; Shellcode: 117/109/114/101/96 (blocks [60, 300, 900, 1800, 3600]) | rows below 30 windows: 0; assignment violations: 0

Rows flagged nonfinite_preds: 0 of 100 (flagged rows have NaN primary metrics and are dropped from slope fits; see fs_* columns in tables/gap_sweep.csv). Rows with fp32-fallback windows: 6.

## Slope fits (per decade of median gap; all metrics; secondary rows marked)
| dataset | model | metric | kind | slope | slope_sd | ci_lo | ci_hi | n_seeds | p | blocks |
|---|---|---|---|---|---|---|---|---|---|---|
| cic17 | cnn_lstm | auc | slope | -0.0222 | 0.0217 | -0.0491 | 0.0047 | 5 | 0.0836 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | ba | slope | -0.1425 | 0.0400 | -0.1921 | -0.0929 | 5 | 0.0013 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | macro_f1 | slope | -0.0970 | 0.0264 | -0.1298 | -0.0643 | 5 | 0.0012 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | pr_auc | slope | -0.1620 | 0.0798 | -0.2611 | -0.0629 | 5 | 0.0105 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | auc | slope | -0.0454 | 0.0370 | -0.0913 | 0.0005 | 5 | 0.0516 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | ba | slope | -0.2201 | 0.0900 | -0.3319 | -0.1083 | 5 | 0.0054 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | macro_f1 | slope | -0.2142 | 0.0934 | -0.3302 | -0.0983 | 5 | 0.0068 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | pr_auc | slope | -0.0943 | 0.0540 | -0.1613 | -0.0273 | 5 | 0.0175 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | auc | slope | 0.0002 | 0.0002 | 0.0000 | 0.0005 | 5 | 0.0478 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | ba | slope | 0.0016 | 0.0007 | 0.0008 | 0.0025 | 5 | 0.0050 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | macro_f1 | slope | 0.0053 | 0.0028 | 0.0019 | 0.0088 | 5 | 0.0126 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | pr_auc | slope | 0.0017 | 0.0017 | -0.0003 | 0.0038 | 5 | 0.0807 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | auc | slope | 0.0001 | 0.0001 | -0.0000 | 0.0002 | 5 | 0.0514 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | ba | slope | 0.0021 | 0.0022 | -0.0006 | 0.0048 | 5 | 0.0968 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | macro_f1 | slope | 0.0041 | 0.0019 | 0.0018 | 0.0064 | 5 | 0.0077 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | pr_auc | slope | 0.0007 | 0.0007 | -0.0001 | 0.0015 | 5 | 0.0730 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | auc | slope difference (secondary) | 0.0232 | 0.0283 | -0.0120 | 0.0584 | 5 | 0.1413 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | ba | slope difference (secondary) | 0.0776 | 0.0560 | 0.0080 | 0.1472 | 5 | 0.0363 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | macro_f1 | slope difference (secondary) | 0.1172 | 0.0776 | 0.0208 | 0.2136 | 5 | 0.0279 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | pr_auc | slope difference (secondary) | -0.0677 | 0.0712 | -0.1561 | 0.0207 | 5 | 0.1007 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | auc | slope difference (secondary) | 0.0001 | 0.0001 | -0.0000 | 0.0003 | 5 | 0.0647 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | ba | slope difference (secondary) | -0.0004 | 0.0015 | -0.0024 | 0.0015 | 5 | 0.5522 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | macro_f1 | slope difference (secondary) | 0.0012 | 0.0015 | -0.0007 | 0.0031 | 5 | 0.1523 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | pr_auc | slope difference (secondary) | 0.0010 | 0.0011 | -0.0003 | 0.0023 | 5 | 0.1002 | 60;300;900;1800;3600 |

## Test mix per block size (large blocks can change the attack mix: read macro-F1 slopes with BA/AUC slopes)
| dataset | block_s | model | median_gap_s | p10_gap_s | shared_flow_frac | test_attack_frac | test_families | test_families_unseen | r2_max_share_dev | r2fs_violations | n_test_win | n_train_win |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cic17 | 60 | cnn_lstm | 60.0167 | 60.0002 | 0.0000 | 0.1167 | 5.0000 | 0.0000 | 0.0362 | 0.0000 | 645103.6000 | 1492368.4000 |
| cic17 | 60 | lgbm_flow | 60.0167 | 60.0002 | 0.0000 | 0.1167 | 5.0000 | 0.0000 | 0.0362 | 0.0000 | 645103.6000 | 1492368.4000 |
| cic17 | 300 | cnn_lstm | 120.0186 | 60.0013 | 0.0000 | 0.1271 | 5.0000 | 0.0000 | 0.0412 | 0.0000 | 641451.6000 | 1835907.0000 |
| cic17 | 300 | lgbm_flow | 120.0186 | 60.0013 | 0.0000 | 0.1271 | 5.0000 | 0.0000 | 0.0412 | 0.0000 | 641451.6000 | 1835907.0000 |
| cic17 | 900 | cnn_lstm | 323.8382 | 104.9563 | 0.0000 | 0.0755 | 5.0000 | 0.0000 | 0.1360 | 0.0000 | 633145.0000 | 1908574.8000 |
| cic17 | 900 | lgbm_flow | 323.8382 | 104.9563 | 0.0000 | 0.0755 | 5.0000 | 0.0000 | 0.1360 | 0.0000 | 633145.0000 | 1908574.8000 |
| cic17 | 1800 | cnn_lstm | 604.2639 | 132.0634 | 0.0000 | 0.0766 | 5.0000 | 0.0000 | 0.1926 | 0.0000 | 604694.0000 | 1956668.4000 |
| cic17 | 1800 | lgbm_flow | 604.2639 | 132.0634 | 0.0000 | 0.0766 | 5.0000 | 0.0000 | 0.1926 | 0.0000 | 604694.0000 | 1956668.4000 |
| cic17 | 3600 | cnn_lstm | 1059.2916 | 180.0068 | 0.0000 | 0.0888 | 5.0000 | 0.0000 | 0.1994 | 0.0000 | 565277.6000 | 2001861.0000 |
| cic17 | 3600 | lgbm_flow | 1059.2916 | 180.0068 | 0.0000 | 0.0888 | 5.0000 | 0.0000 | 0.1994 | 0.0000 | 565277.6000 | 2001861.0000 |
| unsw | 60 | cnn_lstm | 86.6023 | 65.0016 | 0.0000 | 0.1271 | 8.0000 | 0.0000 | 0.0389 | 0.0000 | 635029.6000 | 1080875.8000 |
| unsw | 60 | lgbm_flow | 86.6023 | 65.0016 | 0.0000 | 0.1271 | 8.0000 | 0.0000 | 0.0389 | 0.0000 | 635029.6000 | 1080875.8000 |
| unsw | 300 | cnn_lstm | 163.4045 | 80.0029 | 0.0000 | 0.1294 | 8.0000 | 0.0000 | 0.0347 | 0.0000 | 634573.0000 | 1723389.8000 |
| unsw | 300 | lgbm_flow | 163.4045 | 80.0029 | 0.0000 | 0.1294 | 8.0000 | 0.0000 | 0.0347 | 0.0000 | 634573.0000 | 1723389.8000 |
| unsw | 900 | cnn_lstm | 372.8151 | 122.8031 | 0.0000 | 0.1273 | 8.0000 | 0.0000 | 0.0457 | 0.0000 | 634162.0000 | 1845943.4000 |
| unsw | 900 | lgbm_flow | 372.8151 | 122.8031 | 0.0000 | 0.1273 | 8.0000 | 0.0000 | 0.0457 | 0.0000 | 634162.0000 | 1845943.4000 |
| unsw | 1800 | cnn_lstm | 706.0257 | 192.4070 | 0.0000 | 0.1244 | 8.0000 | 0.0000 | 0.0358 | 0.0000 | 656005.0000 | 1852949.0000 |
| unsw | 1800 | lgbm_flow | 706.0257 | 192.4070 | 0.0000 | 0.1244 | 8.0000 | 0.0000 | 0.0358 | 0.0000 | 656005.0000 | 1852949.0000 |
| unsw | 3600 | cnn_lstm | 1725.4526 | 322.1896 | 0.0000 | 0.1351 | 8.0000 | 0.0000 | 0.0467 | 0.0000 | 654981.0000 | 1869464.2000 |
| unsw | 3600 | lgbm_flow | 1725.4526 | 322.1896 | 0.0000 | 0.1351 | 8.0000 | 0.0000 | 0.0467 | 0.0000 | 654981.0000 | 1869464.2000 |

## H4-M (mix-controlled, pre-declared 14 Nov; config/PREDECLARED_H4M.md)
| dataset | M1_met | M2_evaluable | M2_met | H4M_holds | auc_slope | auc_ci | ba_slope | ba_ci | m2_f1_slope | m2_ci | m2_valid_seeds | n_seeds_m1 | families_support |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cic17 | False | True | False | False | -0.0222 | -0.0491 to +0.0047 | -0.1425 | -0.1921 to -0.0929 | 0.0046 | -0.0169 to +0.0261 | 5.0000 | 5.0000 | Bot;DDoS;FTP-Patator;PortScan;SSH-Patator |
| unsw | False | True | False | False | 0.0002 | +0.0000 to +0.0005 | 0.0016 | +0.0008 to +0.0025 | 0.0057 | +0.0028 to +0.0087 | 5.0000 | 5.0000 | Analysis;Backdoor;DoS;Exploits;Fuzzers;Generic;Reconnaissance;Shellcode |

| dataset | model | metric | kind | slope | slope_sd | ci_lo | ci_hi | n_seeds | p | blocks |
|---|---|---|---|---|---|---|---|---|---|---|
| cic17 | cnn_lstm | m1_auc | slope | -0.0222 | 0.0217 | -0.0491 | 0.0047 | 5 | 0.0836 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | m1_ba | slope | -0.1425 | 0.0400 | -0.1921 | -0.0929 | 5 | 0.0013 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | m1_macro_f1 | slope | -0.0970 | 0.0264 | -0.1298 | -0.0643 | 5 | 0.0012 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | m2_auc | slope | 0.0028 | 0.0121 | -0.0122 | 0.0179 | 5 | 0.6305 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | m2_ba | slope | -0.0199 | 0.0236 | -0.0493 | 0.0094 | 5 | 0.1323 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | m2_macro_f1 | slope | 0.0046 | 0.0173 | -0.0169 | 0.0261 | 5 | 0.5829 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | m2_pi05_macro_f1 | slope | 0.0222 | 0.0191 | -0.0015 | 0.0459 | 5 | 0.0602 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | m2_pi20_macro_f1 | slope | -0.0072 | 0.0180 | -0.0295 | 0.0152 | 5 | 0.4230 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm | m2p_macro_f1 | slope | -0.0892 | 0.0280 | -0.1239 | -0.0544 | 5 | 0.0021 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m1_auc | slope | -0.0454 | 0.0370 | -0.0913 | 0.0005 | 5 | 0.0516 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m1_ba | slope | -0.2201 | 0.0900 | -0.3319 | -0.1083 | 5 | 0.0054 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m1_macro_f1 | slope | -0.2142 | 0.0934 | -0.3302 | -0.0983 | 5 | 0.0068 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m2_auc | slope | -0.0147 | 0.0166 | -0.0353 | 0.0059 | 5 | 0.1189 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m2_ba | slope | -0.2102 | 0.0798 | -0.3094 | -0.1111 | 5 | 0.0042 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m2_macro_f1 | slope | -0.2131 | 0.0939 | -0.3298 | -0.0965 | 5 | 0.0071 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m2_pi05_macro_f1 | slope | -0.2069 | 0.0897 | -0.3183 | -0.0956 | 5 | 0.0067 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m2_pi20_macro_f1 | slope | -0.2258 | 0.0993 | -0.3491 | -0.1025 | 5 | 0.0071 | 60;300;900;1800;3600 |
| cic17 | lgbm_flow | m2p_macro_f1 | slope | -0.2204 | 0.0942 | -0.3374 | -0.1035 | 5 | 0.0064 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m1_auc | slope | 0.0002 | 0.0002 | 0.0000 | 0.0005 | 5 | 0.0478 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m1_ba | slope | 0.0016 | 0.0007 | 0.0008 | 0.0025 | 5 | 0.0050 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m1_macro_f1 | slope | 0.0053 | 0.0028 | 0.0019 | 0.0088 | 5 | 0.0126 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m2_auc | slope | 0.0004 | 0.0003 | 0.0001 | 0.0008 | 5 | 0.0325 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m2_ba | slope | 0.0019 | 0.0013 | 0.0004 | 0.0035 | 5 | 0.0272 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m2_macro_f1 | slope | 0.0057 | 0.0024 | 0.0028 | 0.0087 | 5 | 0.0057 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m2_pi05_macro_f1 | slope | 0.0101 | 0.0046 | 0.0044 | 0.0159 | 5 | 0.0080 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m2_pi20_macro_f1 | slope | 0.0033 | 0.0010 | 0.0020 | 0.0046 | 5 | 0.0020 | 60;300;900;1800;3600 |
| unsw | cnn_lstm | m2p_macro_f1 | slope | 0.0057 | 0.0026 | 0.0025 | 0.0090 | 5 | 0.0083 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m1_auc | slope | 0.0001 | 0.0001 | -0.0000 | 0.0002 | 5 | 0.0514 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m1_ba | slope | 0.0021 | 0.0022 | -0.0006 | 0.0048 | 5 | 0.0968 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m1_macro_f1 | slope | 0.0041 | 0.0019 | 0.0018 | 0.0064 | 5 | 0.0077 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m2_auc | slope | 0.0002 | 0.0001 | 0.0001 | 0.0002 | 5 | 0.0051 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m2_ba | slope | 0.0005 | 0.0015 | -0.0013 | 0.0024 | 5 | 0.4559 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m2_macro_f1 | slope | 0.0036 | 0.0016 | 0.0016 | 0.0055 | 5 | 0.0071 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m2_pi05_macro_f1 | slope | 0.0071 | 0.0024 | 0.0041 | 0.0101 | 5 | 0.0029 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m2_pi20_macro_f1 | slope | 0.0018 | 0.0011 | 0.0004 | 0.0032 | 5 | 0.0235 | 60;300;900;1800;3600 |
| unsw | lgbm_flow | m2p_macro_f1 | slope | 0.0045 | 0.0010 | 0.0032 | 0.0058 | 5 | 0.0006 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m1_auc | slope difference (secondary) | 0.0232 | 0.0283 | -0.0120 | 0.0584 | 5 | 0.1413 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m1_ba | slope difference (secondary) | 0.0776 | 0.0560 | 0.0080 | 0.1472 | 5 | 0.0363 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m1_macro_f1 | slope difference (secondary) | 0.1172 | 0.0776 | 0.0208 | 0.2136 | 5 | 0.0279 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m2_auc | slope difference (secondary) | 0.0175 | 0.0240 | -0.0123 | 0.0474 | 5 | 0.1782 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m2_ba | slope difference (secondary) | 0.1903 | 0.0615 | 0.1139 | 0.2667 | 5 | 0.0023 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m2_macro_f1 | slope difference (secondary) | 0.2178 | 0.0809 | 0.1173 | 0.3182 | 5 | 0.0038 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m2_pi05_macro_f1 | slope difference (secondary) | 0.2291 | 0.0790 | 0.1311 | 0.3272 | 5 | 0.0029 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m2_pi20_macro_f1 | slope difference (secondary) | 0.2186 | 0.0842 | 0.1141 | 0.3232 | 5 | 0.0044 | 60;300;900;1800;3600 |
| cic17 | cnn_lstm - lgbm_flow | m2p_macro_f1 | slope difference (secondary) | 0.1313 | 0.0772 | 0.0354 | 0.2271 | 5 | 0.0191 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m1_auc | slope difference (secondary) | 0.0001 | 0.0001 | -0.0000 | 0.0003 | 5 | 0.0647 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m1_ba | slope difference (secondary) | -0.0004 | 0.0015 | -0.0024 | 0.0015 | 5 | 0.5522 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m1_macro_f1 | slope difference (secondary) | 0.0012 | 0.0015 | -0.0007 | 0.0031 | 5 | 0.1523 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m2_auc | slope difference (secondary) | 0.0003 | 0.0003 | -0.0000 | 0.0006 | 5 | 0.0778 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m2_ba | slope difference (secondary) | 0.0014 | 0.0019 | -0.0010 | 0.0037 | 5 | 0.1776 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m2_macro_f1 | slope difference (secondary) | 0.0022 | 0.0009 | 0.0011 | 0.0032 | 5 | 0.0050 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m2_pi05_macro_f1 | slope difference (secondary) | 0.0030 | 0.0024 | 0.0001 | 0.0060 | 5 | 0.0476 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m2_pi20_macro_f1 | slope difference (secondary) | 0.0015 | 0.0006 | 0.0008 | 0.0022 | 5 | 0.0046 | 60;300;900;1800;3600 |
| unsw | cnn_lstm - lgbm_flow | m2p_macro_f1 | slope difference (secondary) | 0.0012 | 0.0018 | -0.0010 | 0.0035 | 5 | 0.2035 | 60;300;900;1800;3600 |

## Gate changelog
- 2026-11-12 | Stage 1 design approved by user | design | H1 R1-R3 >= 0.10; H2/H3 'CI includes 0'; NetFlow-v2 cross-dataset
- 2026-11-12 | red-team MUST-FIX (binding brief update 09:50 IST) | red team | H1 -> dose-response slope with attack mix fixed; H2/H3 -> TOST, >= 5 seeds; day-held-out -> separate descriptive rung (P18 scope); NetFlow cross-dataset dropped; two window-labelling rules; fit-before-split rung R0g
- 2026-11-12 | notebook build | build agent | all gates provisional; PHASE0 pending
- 2026-11-13 | USER-APPROVED 13 Nov 2026 12:05 IST (Phase 0 review, decision 5); written BEFORE any GAPSWEEP/FULL result | reframe to honest null on overlap + temporal-gap dose-response; target Q2 (JNCA / Computer Networks) | H1 (overlap) kept as pre-declared and additionally reported as a TOST equivalence null: per-seed predicted gain (slope x R1_k1 overlap) within +/-0.02 (90% CI). NEW pre-declared H4 (temporal gap): per (dataset, model) and seed, OLS slope of macro-F1 on log10(median train-test gap, s) across R2 block sizes {60, 300, 900, 1800, 3600} s; PASS if the CNN-LSTM mean slope has a 95% t-CI entirely < 0 on >= 2 datasets (CICIDS-2017, UNSW-NB15), 5 seeds; LightGBM slope and the CNN-LSTM - LightGBM slope difference are secondary/descriptive. Median gap = median over test windows of the time from the window's last flow to the nearest training flow (overlap_stats). New mode GAPSWEEP; FULL block_sweep set to the same 5 sizes, both datasets, all seeds.
- 2026-11-13 | v2.1 build note | implementation | universe for every block size = the block_s=300 universe (same as the ladder); test prevalence, test families and R2 family-share deviation are logged per block size because large blocks can change the test attack mix
- 2026-11-13 | v2.2 bug-fix note (NO gate, hypothesis, threshold, seed, block size or design change) | implementation / FAILED_PATHS | job_76 GAPSWEEP crashed (roc_auc_score: Input contains NaN) because test windows outside the training min-max range are scaled far beyond fp16 range and overflow under CUDA autocast; predict_dl now recomputes non-finite rows in fp32 (finite rows unchanged); metrics() no longer crashes on residual non-finite predictions: it logs the count, sets the primary metrics to NaN, keeps finite-subset values as fs_* columns and flags the row (nonfinite_preds). Diagnostics added per row: fp32_fallback_rows, test_absmax_scaled, test_nonfinite_inputs. See P17_FAILED_PATHS.md.
- 2026-11-14 | USER-APPROVED 14 Nov 2026 10:12 IST (GAPSWEEP review, P17 weakness 1, option b); written BEFORE FULL_PAPER_RUN and before any prediction-level H4-M number. Disclosure: written AFTER the GAPSWEEP aggregate slopes and test-mix table were seen | add pre-declared mix-controlled gap test H4-M; H4 kept unchanged, status 'declared; expected not supported' (GAPSWEEP: 1 of 2 datasets) | H4-M, CNN-LSTM primary, same R2 blocks {60, 300, 900, 1800, 3600} s, both datasets, 5 seeds, x = log10(median gap), per-seed OLS slope, mean slope 95% t-CI over seeds. M1: AUC and BA (thr 0.5) slopes on the full test set; met on a dataset if BOTH CIs are entirely < 0. M2: macro-F1 slope on family-stratified, prevalence-matched test subsets: F*(dataset, seed) = attack families with >= 30 test windows in every block of that seed (seeds with |F*| < 2 dropped; M2 evaluated if >= 3 seeds remain, else N/A = not met); per resample 2,000 attack windows split equally over F* + benign windows for prevalence pi = 0.10, with replacement within strata, R = 200 resamples, rng = default_rng(20261114 + 1000 x model_index + 100 x seed + block_index); experiment value = mean macro-F1 over resamples; met if CI entirely < 0. PASS if M1 and M2 are both met on >= 2 datasets (intersection-union, no multiplicity adjustment); PARTIAL if on exactly 1; FAIL otherwise; N/A without all H4 blocks and >= 2 seeds. Descriptive only: LightGBM, CNN-LSTM - LightGBM slope difference, pi = 0.05 / 0.20, M2p (prevalence-matched, family mix not controlled), per-family recall slopes, AUC/BA on M2 subsets. Approved Q2 headline formula (H1-TOST + H4) unchanged; H4-M reported beside it. Full text: config/PREDECLARED_H4M.md.
- 2026-11-14 | v2.3 build note | implementation | H4-M is computed after the block sweep from the saved prediction parquets (CPU, no retraining) by the same code as the standalone P17_h4m.py; outputs tables/h4m_*.csv and a gates.csv row 'H4-M'; GAPSWEEP mode computes it too. No change to experiment(), splits, preprocessing, models, seeds, block sizes or any existing gate.
- 2026-11-14 | USER-APPROVED 14 Nov 2026 11:50 IST ('P17 CHANGE THE DESIGN', option b); pre-declared DESIGN CHANGE of the temporal-gap sweep, written BEFORE GAPSWEEP2, STANDARD_RUN v2.4 and FULL_PAPER_RUN. Disclosure: written AFTER the GAPSWEEP v2.2 pilot (job_76 re-run) and its descriptive H4-M pilot were seen | gap sweep uses a family-stratified block assignment (R2FS); H4 and H4-M rules, thresholds, block sizes, seeds, models, caps and all other gates unchanged | Why: in the v2.2 pilot the R2 assignment (best of 500 draws minimising the max |family test share - 0.25|) put whole cic17 attack families in training at block sizes >= 900 s (r2_max_share_dev = 0.25 = share 0; DoS Hulk 0 test windows at 900-3600 s; seeds 1 and 4 had no family with >= 30 windows in every block), so time gap and test attack mix were confounded and the H4-M M2 test was N/A on cic17. R2FS (gap sweep only; the ladder rung R2 at block_s = 300 s used by H1/H2/H3 is unchanged): (1) sweep universe per dataset = the block_s = 300 s universe minus attack families that whole blocks cannot split at EVERY sweep block size {60, 300, 900, 1800, 3600} s; a family is splittable at a block size if some set of its blocks holds between R2FS MIN_FLOWS = 200 flows and (its flows - 200); dropped families are removed from the stream at every block size (fixed family set, listed in data_audit/sweep_universe.csv). (2) Per (dataset, seed, block size): R2FS DRAWS = 500 draws, rng = default_rng([20261114, seed, block_s]); each draw visits the kept families in random order and moves random blocks of a family to test until it has >= 200 test flows, never leaving any kept family with < 200 flows outside the test blocks; each day's test quota (round(0.25 x blocks of that day), >= 1) is then filled with random blocks under the same constraint. Score = (number of families violating the 200/200 rule, max |family test share - 0.25|); the lowest score is kept (stop early at 0 violations and max deviation <= 0.05). (3) Unchanged: block grid (day start + k x block_s), purge (WIN_LEN flows and purge_s seconds), window construction, training-only preprocessing, validation (last 10% in time), caps, models, seeds, median-gap definition (overlap_stats). Temporal gap keeps its meaning: test data are still whole contiguous blocks and the gap to the nearest training flow grows with block size; only WHICH blocks are test changes, by the same rule at every block size. Before any training, GAPSWEEP2 / STANDARD / FULL write tables/gap_sweep_family_counts.csv (per dataset, seed, block size and family: test and training flows, test windows before and expected after the cap, same-family median gap) and a FAMILY CHECK line (expected capped test windows >= 30 for every kept family at every block size). Alternative rejected: restricting cic17 to the block sizes where families survive (60-300/900 s) would change the pre-declared H4 / H4-M block set and leave < 1 decade of gap. GAPSWEEP (v2.2 assignment) stays available only to reproduce the pilot.
- 2026-11-14 | v2.4 build note | implementation | new rung R2FS used only by gap_sweep() (tag R2FSb<block_s>), new mode GAPSWEEP2 (outputs in project_outputs_GAPSWEEP2/, ZIP P17_outputs_GAPSWEEP2.zip, nothing of v2.2/v2.3 overwritten); GAPSWEEP and PHASE0 keep sweep_assign = 'r2'. experiment(), r2_assignment(), the ladder, H4/H4-M code and every gate unchanged.

## Plain-language summary
- Each block size changes how far (in time) the test windows sit from the nearest training flow. H4 asks whether the CNN-LSTM's macro-F1 drops as that distance grows.
- Balanced accuracy and AUC slopes are shown because macro-F1 also moves when the share of attacks in the test set changes.
- Next action: review GAPSWEEP_AUDIT with the user; the confirmatory H4 test is the FULL_PAPER_RUN sweep (same 5 block sizes, both datasets, 5 seeds).