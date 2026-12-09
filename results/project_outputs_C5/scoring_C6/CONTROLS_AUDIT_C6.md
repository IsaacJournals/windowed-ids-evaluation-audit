# CONTROLS_AUDIT_C6 - P17 (p17-remedial-C6-v1.0)
Run Sat Nov 21 06:53:36 2026 | recorded P17_MODE REMEDIAL_C6 | local dummy False
**EXPLORATORY, post-look, descriptive. CPU only; saved FULL predictions and C5 control predictions only. No gate, margin or verdict changed; no multiplicity adjustment.**

## 0. Integrity
- FULL reference files 100; control files 222; same test windows as FULL off for 222 of 222 control files
- Reproduction check (replicas of the FULL off and flow arms built with the original code path; GPU non-determinism is possible, differences are reported not tested):
| dataset   | rung   | model    | arm        |   seed | same_windows   |   max_abs_p1_diff |   macro_f1_control |   macro_f1_full |
|:----------|:-------|:---------|:-----------|-------:|:---------------|------------------:|-------------------:|----------------:|
| cic17     | R2     | cnn_lstm | flow_repro |      0 | True           |          0.929105 |           0.451296 |         0.44353 |
| cic17     | R2     | cnn_lstm | off_repro  |      0 | True           |          0        |           0.95306  |         0.95306 |

## 1. Arm means by cell (macro-F1, attack recall, FPR, alarm rate; seeds)
| dataset   | rung   | model     | arm          |   seeds |   macro_f1 |   macro_f1_min |   macro_f1_max |   attack_recall |    fpr |   alarm |
|:----------|:-------|:----------|:-------------|--------:|-----------:|---------------:|---------------:|----------------:|-------:|--------:|
| cic17     | R0     | cnn_lstm  | FULL_flow    |       5 |     0.6658 |         0.4462 |         0.8734 |          0.3218 | 0.0218 |  0.0803 |
| cic17     | R0     | cnn_lstm  | FULL_off     |       5 |     0.9793 |         0.9765 |         0.9803 |          0.9805 | 0.0116 |  0.2002 |
| cic17     | R0     | cnn_lstm  | FULL_window  |       5 |     0.9794 |         0.9781 |         0.9801 |          0.9773 | 0.0107 |  0.199  |
| cic17     | R0     | cnn_lstm  | flow_ownrand |       5 |     0.6602 |         0.4462 |         0.8741 |          0.328  | 0.0348 |  0.092  |
| cic17     | R0     | cnn_lstm  | flow_seedpos |       5 |     0.6518 |         0.4462 |         0.8708 |          0.2854 | 0.0095 |  0.0633 |
| cic17     | R0     | cnn_lstm  | off_slice    |       5 |     0.6127 |         0.4143 |         0.8749 |          0.2659 | 0.064  |  0.1034 |
| cic17     | R0     | cnn_lstm  | off_unw      |       5 |     0.9809 |         0.9806 |         0.981  |          0.9779 | 0.0096 |  0.1982 |
| cic17     | R0     | cnn_lstm  | us_slice     |       5 |     0.6423 |         0.4462 |         0.8754 |          0.2911 | 0.0295 |  0.0805 |
| cic17     | R0     | lgbm_flow | FULL_flow    |       5 |     0.7335 |         0.4462 |         0.837  |          0.4055 | 0.0013 |  0.0801 |
| cic17     | R0     | lgbm_flow | FULL_off     |       5 |     0.9984 |         0.9982 |         0.9986 |          0.9989 | 0.001  |  0.1953 |
| cic17     | R0     | lgbm_flow | flow_ownrand |       5 |     0.7579 |         0.4462 |         0.8918 |          0.4587 | 0.0016 |  0.0907 |
| cic17     | R0     | lgbm_flow | flow_seedpos |       5 |     0.7745 |         0.4462 |         0.8809 |          0.4933 | 0.0014 |  0.0973 |
| cic17     | R0     | lgbm_flow | off_slice    |       5 |     0.7073 |         0.445  |         0.8374 |          0.3574 | 0.003  |  0.0721 |
| cic17     | R0     | lgbm_flow | off_unw      |       5 |     0.9985 |         0.9984 |         0.9986 |          0.9984 | 0.0008 |  0.195  |
| cic17     | R0     | lgbm_flow | us_slice     |       5 |     0.7762 |         0.4462 |         0.8934 |          0.5027 | 0.0034 |  0.1007 |
| cic17     | R2     | cnn_lstm  | FULL_flow    |       5 |     0.5525 |         0.4435 |         0.9552 |          0.2062 | 0.0646 |  0.095  |
| cic17     | R2     | cnn_lstm  | FULL_off     |       5 |     0.96   |         0.9503 |         0.9696 |          0.9735 | 0.0236 |  0.1967 |
| cic17     | R2     | cnn_lstm  | FULL_window  |       5 |     0.962  |         0.953  |         0.9713 |          0.959  | 0.0189 |  0.1901 |
| cic17     | R2     | cnn_lstm  | flow_full    |       5 |     0.9179 |         0.8762 |         0.9519 |          0.9876 | 0.0622 |  0.2309 |
| cic17     | R2     | cnn_lstm  | flow_ownrand |       5 |     0.5563 |         0.4418 |         0.9522 |          0.2135 | 0.0602 |  0.0927 |
| cic17     | R2     | cnn_lstm  | flow_repro   |       1 |     0.4513 |         0.4513 |         0.4513 |          0.0737 | 0.1663 |  0.1507 |
| cic17     | R2     | cnn_lstm  | flow_seedpos |       5 |     0.5938 |         0.4596 |         0.9473 |          0.228  | 0.0106 |  0.0535 |
| cic17     | R2     | cnn_lstm  | off_repro    |       1 |     0.9531 |         0.9531 |         0.9531 |          0.9881 | 0.031  |  0.1926 |
| cic17     | R2     | cnn_lstm  | off_slice    |       5 |     0.5547 |         0.4419 |         0.9335 |          0.2474 | 0.1149 |  0.1433 |
| cic17     | R2     | cnn_lstm  | off_unw      |       5 |     0.9704 |         0.9598 |         0.9773 |          0.9667 | 0.0143 |  0.1879 |
| cic17     | R2     | cnn_lstm  | us_slice     |       5 |     0.3672 |         0.1162 |         0.9497 |          0.7242 | 0.6002 |  0.6282 |
| cic17     | R2     | lgbm_flow | FULL_flow    |       5 |     0.5429 |         0.4459 |         0.8399 |          0.1312 | 0.0035 |  0.0291 |
| cic17     | R2     | lgbm_flow | FULL_off     |       5 |     0.9558 |         0.9452 |         0.9616 |          0.8701 | 0.0017 |  0.1601 |
| cic17     | R2     | lgbm_flow | flow_full    |       5 |     0.9598 |         0.9449 |         0.9692 |          0.8868 | 0.0029 |  0.1643 |
| cic17     | R2     | lgbm_flow | flow_ownrand |       5 |     0.5396 |         0.4459 |         0.8397 |          0.1276 | 0.0031 |  0.0283 |
| cic17     | R2     | lgbm_flow | flow_seedpos |       5 |     0.5412 |         0.4447 |         0.8398 |          0.1294 | 0.0034 |  0.0287 |
| cic17     | R2     | lgbm_flow | off_slice    |       5 |     0.5558 |         0.4419 |         0.8397 |          0.1472 | 0.0031 |  0.0313 |
| cic17     | R2     | lgbm_flow | off_unw      |       5 |     0.9431 |         0.9241 |         0.962  |          0.8285 | 0.0003 |  0.1512 |
| cic17     | R2     | lgbm_flow | us_slice     |       5 |     0.5287 |         0.4419 |         0.84   |          0.1221 | 0.0223 |  0.0434 |
| unsw      | R0     | cnn_lstm  | FULL_flow    |       5 |     0.9743 |         0.9733 |         0.976  |          0.9959 | 0.0129 |  0.1379 |
| unsw      | R0     | cnn_lstm  | FULL_off     |       5 |     0.9745 |         0.9738 |         0.9755 |          0.995  | 0.0127 |  0.1376 |
| unsw      | R0     | cnn_lstm  | FULL_window  |       5 |     0.973  |         0.9725 |         0.9743 |          0.9542 | 0.0071 |  0.1275 |
| unsw      | R0     | cnn_lstm  | flow_ownrand |       5 |     0.9727 |         0.9695 |         0.9746 |          0.9945 | 0.0136 |  0.1383 |
| unsw      | R0     | cnn_lstm  | flow_seedpos |       5 |     0.976  |         0.974  |         0.9775 |          0.9718 | 0.0082 |  0.1308 |
| unsw      | R0     | cnn_lstm  | off_slice    |       5 |     0.9752 |         0.9742 |         0.9763 |          0.9885 | 0.0113 |  0.1355 |
| unsw      | R0     | cnn_lstm  | off_unw      |       5 |     0.9752 |         0.9742 |         0.9759 |          0.9503 | 0.0053 |  0.1254 |
| unsw      | R0     | cnn_lstm  | us_slice     |       5 |     0.9741 |         0.9728 |         0.9751 |          0.9967 | 0.0132 |  0.1382 |
| unsw      | R0     | lgbm_flow | FULL_flow    |       5 |     0.9825 |         0.9814 |         0.983  |          0.984  | 0.0067 |  0.131  |
| unsw      | R0     | lgbm_flow | FULL_off     |       5 |     0.9832 |         0.9827 |         0.9836 |          0.9864 | 0.0067 |  0.1313 |
| unsw      | R0     | lgbm_flow | flow_ownrand |       5 |     0.9824 |         0.9812 |         0.9831 |          0.9838 | 0.0067 |  0.1309 |
| unsw      | R0     | lgbm_flow | flow_seedpos |       5 |     0.9824 |         0.9813 |         0.983  |          0.9843 | 0.0068 |  0.1311 |
| unsw      | R0     | lgbm_flow | off_slice    |       5 |     0.9825 |         0.9817 |         0.983  |          0.9834 | 0.0066 |  0.1308 |
| unsw      | R0     | lgbm_flow | off_unw      |       5 |     0.9855 |         0.985  |         0.9858 |          0.9723 | 0.0033 |  0.1265 |
| unsw      | R0     | lgbm_flow | us_slice     |       5 |     0.979  |         0.9764 |         0.981  |          0.9923 | 0.0098 |  0.1347 |
| unsw      | R2     | cnn_lstm  | FULL_flow    |       5 |     0.9708 |         0.9627 |         0.9806 |          0.9958 | 0.0147 |  0.1382 |
| unsw      | R2     | cnn_lstm  | FULL_off     |       5 |     0.9713 |         0.9679 |         0.9775 |          0.9988 | 0.0148 |  0.1387 |
| unsw      | R2     | cnn_lstm  | FULL_window  |       5 |     0.9762 |         0.9729 |         0.9824 |          0.9843 | 0.0099 |  0.1325 |
| unsw      | R2     | cnn_lstm  | flow_full    |       5 |     0.9705 |         0.9673 |         0.9766 |          0.9987 | 0.0153 |  0.1391 |
| unsw      | R2     | cnn_lstm  | flow_ownrand |       5 |     0.9701 |         0.9621 |         0.9807 |          0.9933 | 0.0147 |  0.1378 |
| unsw      | R2     | cnn_lstm  | flow_seedpos |       5 |     0.974  |         0.9652 |         0.9825 |          0.9846 | 0.0112 |  0.1337 |
| unsw      | R2     | cnn_lstm  | off_slice    |       5 |     0.9719 |         0.9608 |         0.9816 |          0.9906 | 0.0134 |  0.1364 |
| unsw      | R2     | cnn_lstm  | off_unw      |       5 |     0.9774 |         0.9759 |         0.9812 |          0.9717 | 0.0074 |  0.1287 |
| unsw      | R2     | cnn_lstm  | us_slice     |       5 |     0.9699 |         0.9617 |         0.9794 |          0.9962 | 0.0153 |  0.1387 |
| unsw      | R2     | lgbm_flow | FULL_flow    |       5 |     0.9768 |         0.9671 |         0.9849 |          0.983  | 0.0095 |  0.132  |
| unsw      | R2     | lgbm_flow | FULL_off     |       5 |     0.9783 |         0.9748 |         0.9832 |          0.9863 | 0.0091 |  0.1321 |
| unsw      | R2     | lgbm_flow | flow_full    |       5 |     0.9775 |         0.9742 |         0.9828 |          0.9889 | 0.01   |  0.1332 |
| unsw      | R2     | lgbm_flow | flow_ownrand |       5 |     0.9768 |         0.9679 |         0.9848 |          0.9832 | 0.0095 |  0.1321 |
| unsw      | R2     | lgbm_flow | flow_seedpos |       5 |     0.977  |         0.968  |         0.9849 |          0.9832 | 0.0095 |  0.132  |
| unsw      | R2     | lgbm_flow | off_slice    |       5 |     0.9777 |         0.971  |         0.985  |          0.9814 | 0.0088 |  0.1312 |
| unsw      | R2     | lgbm_flow | off_unw      |       5 |     0.982  |         0.98   |         0.9856 |          0.9687 | 0.0045 |  0.1259 |
| unsw      | R2     | lgbm_flow | us_slice     |       5 |     0.9742 |         0.9625 |         0.9836 |          0.9897 | 0.012  |  0.135  |

## 2. Share of the flow-versus-off gap reproduced by each arm (pre-declared descriptive readout; bands are not tests)
| dataset   | rung   | model     | arm          |   n_seeds |   mean_gap_flow_minus_off |   mean_arm_minus_off |   share_of_gap_mean |   share_min |   share_max |   n_seeds_with_gap_ge_0p02 | band                     |
|:----------|:-------|:----------|:-------------|----------:|--------------------------:|---------------------:|--------------------:|------------:|------------:|---------------------------:|:-------------------------|
| cic17     | R0     | cnn_lstm  | off_unw      |         5 |                    -0.313 |                0.002 |              -0.006 |      -0.015 |      -0.002 |                          5 | small (<0.2)             |
| cic17     | R0     | cnn_lstm  | off_slice    |         5 |                    -0.313 |               -0.367 |               1.157 |       0.986 |       1.601 |                          5 | large (>=0.5)            |
| cic17     | R0     | cnn_lstm  | us_slice     |         5 |                    -0.313 |               -0.337 |               1.075 |       0.982 |       1.183 |                          5 | large (>=0.5)            |
| cic17     | R0     | cnn_lstm  | flow_ownrand |         5 |                    -0.313 |               -0.319 |               1.012 |       0.943 |       1.142 |                          5 | large (>=0.5)            |
| cic17     | R0     | cnn_lstm  | flow_seedpos |         5 |                    -0.313 |               -0.328 |               1.047 |       0.916 |       1.149 |                          5 | large (>=0.5)            |
| cic17     | R0     | lgbm_flow | off_unw      |         5 |                    -0.265 |                0     |              -0     |      -0.001 |       0     |                          5 | small (<0.2)             |
| cic17     | R0     | lgbm_flow | off_slice    |         5 |                    -0.265 |               -0.291 |               1.142 |       0.997 |       1.451 |                          5 | large (>=0.5)            |
| cic17     | R0     | lgbm_flow | us_slice     |         5 |                    -0.265 |               -0.222 |               0.803 |       0.491 |       1     |                          5 | large (>=0.5)            |
| cic17     | R0     | lgbm_flow | flow_ownrand |         5 |                    -0.265 |               -0.241 |               0.872 |       0.65  |       1     |                          5 | large (>=0.5)            |
| cic17     | R0     | lgbm_flow | flow_seedpos |         5 |                    -0.265 |               -0.224 |               0.802 |       0.549 |       1     |                          5 | large (>=0.5)            |
| cic17     | R2     | cnn_lstm  | off_repro    |         1 |                    -0.51  |                0     |               0     |      -0     |      -0     |                          1 | small (<0.2)             |
| cic17     | R2     | cnn_lstm  | flow_repro   |         1 |                    -0.51  |               -0.502 |               0.985 |       0.985 |       0.985 |                          1 | large (>=0.5)            |
| cic17     | R2     | cnn_lstm  | off_unw      |         5 |                    -0.408 |                0.01  |              -0.023 |      -0.041 |      -0.013 |                          4 | small (<0.2)             |
| cic17     | R2     | cnn_lstm  | off_slice    |         5 |                    -0.408 |               -0.405 |               0.984 |       0.931 |       1.032 |                          4 | large (>=0.5)            |
| cic17     | R2     | cnn_lstm  | us_slice     |         5 |                    -0.408 |               -0.593 |               1.46  |       0.984 |       1.738 |                          4 | large (>=0.5)            |
| cic17     | R2     | cnn_lstm  | flow_ownrand |         5 |                    -0.408 |               -0.404 |               0.989 |       0.966 |       1.003 |                          4 | large (>=0.5)            |
| cic17     | R2     | cnn_lstm  | flow_seedpos |         5 |                    -0.408 |               -0.366 |               0.891 |       0.721 |       0.971 |                          4 | large (>=0.5)            |
| cic17     | R2     | cnn_lstm  | flow_full    |         5 |                    -0.408 |               -0.042 |               0.088 |       0.032 |       0.161 |                          4 | small (<0.2)             |
| cic17     | R2     | lgbm_flow | off_unw      |         5 |                    -0.413 |               -0.013 |               0.023 |      -0.013 |       0.073 |                          5 | small (<0.2)             |
| cic17     | R2     | lgbm_flow | off_slice    |         5 |                    -0.413 |               -0.4   |               0.97  |       0.844 |       1.008 |                          5 | large (>=0.5)            |
| cic17     | R2     | lgbm_flow | us_slice     |         5 |                    -0.413 |               -0.427 |               1.031 |       1     |       1.103 |                          5 | large (>=0.5)            |
| cic17     | R2     | lgbm_flow | flow_ownrand |         5 |                    -0.413 |               -0.416 |               1.008 |       0.999 |       1.039 |                          5 | large (>=0.5)            |
| cic17     | R2     | lgbm_flow | flow_seedpos |         5 |                    -0.413 |               -0.415 |               1.004 |       1     |       1.016 |                          5 | large (>=0.5)            |
| cic17     | R2     | lgbm_flow | flow_full    |         5 |                    -0.413 |                0.004 |              -0.012 |      -0.025 |       0.001 |                          5 | small (<0.2)             |
| unsw      | R0     | cnn_lstm  | off_unw      |         5 |                    -0     |                0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | cnn_lstm  | off_slice    |         5 |                    -0     |                0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | cnn_lstm  | us_slice     |         5 |                    -0     |               -0     |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | cnn_lstm  | flow_ownrand |         5 |                    -0     |               -0.002 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | cnn_lstm  | flow_seedpos |         5 |                    -0     |                0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | lgbm_flow | off_unw      |         5 |                    -0.001 |                0.002 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | lgbm_flow | off_slice    |         5 |                    -0.001 |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | lgbm_flow | us_slice     |         5 |                    -0.001 |               -0.004 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | lgbm_flow | flow_ownrand |         5 |                    -0.001 |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R0     | lgbm_flow | flow_seedpos |         5 |                    -0.001 |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | cnn_lstm  | off_unw      |         5 |                    -0     |                0.006 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | cnn_lstm  | off_slice    |         5 |                    -0     |                0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | cnn_lstm  | us_slice     |         5 |                    -0     |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | cnn_lstm  | flow_ownrand |         5 |                    -0     |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | cnn_lstm  | flow_seedpos |         5 |                    -0     |                0.003 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | cnn_lstm  | flow_full    |         5 |                    -0     |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | lgbm_flow | off_unw      |         5 |                    -0.001 |                0.004 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | lgbm_flow | off_slice    |         5 |                    -0.001 |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | lgbm_flow | us_slice     |         5 |                    -0.001 |               -0.004 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | lgbm_flow | flow_ownrand |         5 |                    -0.001 |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | lgbm_flow | flow_seedpos |         5 |                    -0.001 |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |
| unsw      | R2     | lgbm_flow | flow_full    |         5 |                    -0.001 |               -0.001 |             nan     |     nan     |     nan     |                          0 | not defined (gap < 0.02) |

## 3. Sequential contrasts (macro-F1, A minus B; seed mean with min and max; 95% time-block bootstrap CI, 1-hour blocks, descriptive)
| dataset   | rung   | model     | contrast                        |   n_seeds |   mean_diff |   min_seed |   max_seed |   seed_sd |   boot_ci_lo |   boot_ci_hi |
|:----------|:-------|:----------|:--------------------------------|----------:|------------:|-----------:|-----------:|----------:|-------------:|-------------:|
| cic17     | R0     | cnn_lstm  | off_unw minus FULL_off          |         5 |      0.0016 |     0.0006 |     0.0045 |    0.0016 |      -0.0417 |       0.045  |
| cic17     | R0     | cnn_lstm  | off_slice minus FULL_off        |         5 |     -0.3666 |    -0.5659 |    -0.1051 |    0.188  |      -0.4637 |      -0.2813 |
| cic17     | R0     | cnn_lstm  | us_slice minus off_slice        |         5 |      0.0296 |    -0.0192 |     0.1687 |    0.0782 |      -0.1006 |       0.1671 |
| cic17     | R0     | cnn_lstm  | flow_ownrand minus us_slice     |         5 |      0.018  |    -0.0064 |     0.0659 |    0.0307 |      -0.1063 |       0.1405 |
| cic17     | R0     | cnn_lstm  | flow_seedpos minus flow_ownrand |         5 |     -0.0085 |    -0.0564 |     0.0193 |    0.0283 |      -0.1317 |       0.1173 |
| cic17     | R0     | cnn_lstm  | flow_ownrand minus FULL_flow    |         5 |     -0.0056 |    -0.0501 |     0.0155 |    0.0257 |      -0.123  |       0.1187 |
| cic17     | R0     | cnn_lstm  | FULL_flow minus FULL_off        |         5 |     -0.3135 |    -0.5333 |    -0.1066 |    0.1536 |      -0.4104 |      -0.2344 |
| cic17     | R0     | cnn_lstm  | FULL_window minus FULL_off      |         5 |      0.0001 |    -0.0014 |     0.003  |    0.0018 |      -0.0405 |       0.0418 |
| cic17     | R0     | lgbm_flow | off_unw minus FULL_off          |         5 |      0.0001 |    -0      |     0.0002 |    0.0001 |      -0.0045 |       0.0039 |
| cic17     | R0     | lgbm_flow | off_slice minus FULL_off        |         5 |     -0.2911 |    -0.5532 |    -0.1612 |    0.1514 |      -0.4057 |      -0.2095 |
| cic17     | R0     | lgbm_flow | us_slice minus off_slice        |         5 |      0.0689 |     0.0007 |     0.1579 |    0.0676 |      -0.0542 |       0.1837 |
| cic17     | R0     | lgbm_flow | flow_ownrand minus us_slice     |         5 |     -0.0182 |    -0.0744 |     0.0424 |    0.0476 |      -0.1196 |       0.0751 |
| cic17     | R0     | lgbm_flow | flow_seedpos minus flow_ownrand |         5 |      0.0166 |    -0.0176 |     0.0619 |    0.0323 |      -0.088  |       0.1141 |
| cic17     | R0     | lgbm_flow | flow_ownrand minus FULL_flow    |         5 |      0.0244 |     0      |     0.0575 |    0.0246 |      -0.0934 |       0.1332 |
| cic17     | R0     | lgbm_flow | FULL_flow minus FULL_off        |         5 |     -0.2649 |    -0.552  |    -0.1616 |    0.1634 |      -0.3669 |      -0.1968 |
| cic17     | R2     | cnn_lstm  | off_unw minus FULL_off          |         5 |      0.0104 |     0.0058 |     0.021  |    0.0061 |      -0.0714 |       0.0966 |
| cic17     | R2     | cnn_lstm  | off_slice minus FULL_off        |         5 |     -0.4053 |    -0.5264 |    -0.0361 |    0.2071 |      -0.4779 |      -0.3176 |
| cic17     | R2     | cnn_lstm  | us_slice minus off_slice        |         5 |     -0.1876 |    -0.3385 |     0.0162 |    0.1689 |      -0.2682 |      -0.1136 |
| cic17     | R2     | cnn_lstm  | flow_ownrand minus us_slice     |         5 |      0.1891 |     0.0025 |     0.3564 |    0.1697 |       0.1219 |       0.2793 |
| cic17     | R2     | cnn_lstm  | flow_seedpos minus flow_ownrand |         5 |      0.0375 |    -0.0049 |     0.1316 |    0.0559 |      -0.0383 |       0.1194 |
| cic17     | R2     | cnn_lstm  | flow_full minus flow_ownrand    |         5 |      0.3616 |    -0.0151 |     0.4992 |    0.2131 |       0.2562 |       0.4132 |
| cic17     | R2     | cnn_lstm  | flow_ownrand minus FULL_flow    |         5 |      0.0038 |    -0.003  |     0.0175 |    0.0082 |      -0.0745 |       0.0892 |
| cic17     | R2     | cnn_lstm  | FULL_flow minus FULL_off        |         5 |     -0.4075 |    -0.5196 |    -0.0144 |    0.2203 |      -0.4738 |      -0.3081 |
| cic17     | R2     | cnn_lstm  | FULL_window minus FULL_off      |         5 |      0.002  |    -0.0082 |     0.0144 |    0.0094 |      -0.0719 |       0.0861 |
| cic17     | R2     | lgbm_flow | off_unw minus FULL_off          |         5 |     -0.0127 |    -0.0375 |     0.0028 |    0.0171 |      -0.0795 |       0.0481 |
| cic17     | R2     | lgbm_flow | off_slice minus FULL_off        |         5 |     -0.4    |    -0.5197 |    -0.1206 |    0.168  |      -0.48   |      -0.3308 |
| cic17     | R2     | lgbm_flow | us_slice minus off_slice        |         5 |     -0.0271 |    -0.1115 |     0.0002 |    0.0476 |      -0.1263 |       0.0702 |
| cic17     | R2     | lgbm_flow | flow_ownrand minus us_slice     |         5 |      0.0108 |    -0.0003 |     0.0277 |    0.0107 |      -0.0699 |       0.0996 |
| cic17     | R2     | lgbm_flow | flow_seedpos minus flow_ownrand |         5 |      0.0016 |    -0.0012 |     0.0097 |    0.0046 |      -0.0948 |       0.0979 |
| cic17     | R2     | lgbm_flow | flow_full minus flow_ownrand    |         5 |      0.4203 |     0.1237 |     0.5233 |    0.1682 |       0.3496 |       0.4969 |
| cic17     | R2     | lgbm_flow | flow_ownrand minus FULL_flow    |         5 |     -0.0033 |    -0.0167 |     0.0005 |    0.0075 |      -0.1005 |       0.0902 |
| cic17     | R2     | lgbm_flow | FULL_flow minus FULL_off        |         5 |     -0.4129 |    -0.5158 |    -0.1204 |    0.1668 |      -0.4955 |      -0.3429 |
| unsw      | R0     | cnn_lstm  | off_unw minus FULL_off          |         5 |      0.0007 |    -0.0013 |     0.0021 |    0.0013 |      -0.0035 |       0.0048 |
| unsw      | R0     | cnn_lstm  | off_slice minus FULL_off        |         5 |      0.0007 |    -0.0004 |     0.0016 |    0.0009 |      -0.0034 |       0.0046 |
| unsw      | R0     | cnn_lstm  | us_slice minus off_slice        |         5 |     -0.0011 |    -0.0027 |     0.0007 |    0.0015 |      -0.0052 |       0.003  |
| unsw      | R0     | cnn_lstm  | flow_ownrand minus us_slice     |         5 |     -0.0014 |    -0.0046 |     0.0006 |    0.002  |      -0.0059 |       0.0027 |
| unsw      | R0     | cnn_lstm  | flow_seedpos minus flow_ownrand |         5 |      0.0033 |     0.0008 |     0.007  |    0.0025 |      -0.0006 |       0.0074 |
| unsw      | R0     | cnn_lstm  | flow_ownrand minus FULL_flow    |         5 |     -0.0016 |    -0.0049 |     0.0001 |    0.0019 |      -0.0055 |       0.0024 |
| unsw      | R0     | cnn_lstm  | FULL_flow minus FULL_off        |         5 |     -0.0002 |    -0.0014 |     0.0018 |    0.0012 |      -0.004  |       0.0038 |
| unsw      | R0     | cnn_lstm  | FULL_window minus FULL_off      |         5 |     -0.0016 |    -0.003  |    -0.0004 |    0.0009 |      -0.006  |       0.0025 |
| unsw      | R0     | lgbm_flow | off_unw minus FULL_off          |         5 |      0.0024 |     0.0021 |     0.0031 |    0.0004 |       0.0001 |       0.005  |
| unsw      | R0     | lgbm_flow | off_slice minus FULL_off        |         5 |     -0.0007 |    -0.0011 |     0.0004 |    0.0006 |      -0.004  |       0.0021 |
| unsw      | R0     | lgbm_flow | us_slice minus off_slice        |         5 |     -0.0035 |    -0.0053 |    -0.002  |    0.0012 |      -0.0069 |      -0.0001 |
| unsw      | R0     | lgbm_flow | flow_ownrand minus us_slice     |         5 |      0.0034 |     0.0015 |     0.0048 |    0.0013 |      -0.0001 |       0.0066 |
| unsw      | R0     | lgbm_flow | flow_seedpos minus flow_ownrand |         5 |      0      |    -0.0005 |     0.0004 |    0.0003 |      -0.0029 |       0.0033 |
| unsw      | R0     | lgbm_flow | flow_ownrand minus FULL_flow    |         5 |     -0.0001 |    -0.0003 |     0      |    0.0002 |      -0.0033 |       0.0031 |
| unsw      | R0     | lgbm_flow | FULL_flow minus FULL_off        |         5 |     -0.0007 |    -0.0013 |     0.0001 |    0.0005 |      -0.0036 |       0.0022 |
| unsw      | R2     | cnn_lstm  | off_unw minus FULL_off          |         5 |      0.0061 |     0.0037 |     0.0089 |    0.0021 |       0.0001 |       0.012  |
| unsw      | R2     | cnn_lstm  | off_slice minus FULL_off        |         5 |      0.0005 |    -0.0092 |     0.0057 |    0.006  |      -0.0072 |       0.0077 |
| unsw      | R2     | cnn_lstm  | us_slice minus off_slice        |         5 |     -0.0019 |    -0.0037 |     0.0009 |    0.0018 |      -0.0098 |       0.0052 |
| unsw      | R2     | cnn_lstm  | flow_ownrand minus us_slice     |         5 |      0.0002 |    -0.0024 |     0.003  |    0.0022 |      -0.0074 |       0.008  |
| unsw      | R2     | cnn_lstm  | flow_seedpos minus flow_ownrand |         5 |      0.0039 |     0.0013 |     0.0078 |    0.0028 |      -0.0033 |       0.0108 |
| unsw      | R2     | cnn_lstm  | flow_full minus flow_ownrand    |         5 |      0.0004 |    -0.0044 |     0.0078 |    0.0051 |      -0.0067 |       0.0081 |
| unsw      | R2     | cnn_lstm  | flow_ownrand minus FULL_flow    |         5 |     -0.0008 |    -0.0032 |     0.0019 |    0.002  |      -0.0082 |       0.0063 |
| unsw      | R2     | cnn_lstm  | FULL_flow minus FULL_off        |         5 |     -0.0005 |    -0.0073 |     0.0031 |    0.0041 |      -0.0073 |       0.0067 |
| unsw      | R2     | cnn_lstm  | FULL_window minus FULL_off      |         5 |      0.0049 |     0.0028 |     0.0062 |    0.0013 |      -0.0014 |       0.0115 |
| unsw      | R2     | lgbm_flow | off_unw minus FULL_off          |         5 |      0.0037 |     0.0025 |     0.0052 |    0.001  |      -0.0016 |       0.0091 |
| unsw      | R2     | lgbm_flow | off_slice minus FULL_off        |         5 |     -0.0006 |    -0.0062 |     0.0022 |    0.0033 |      -0.0064 |       0.0054 |
| unsw      | R2     | lgbm_flow | us_slice minus off_slice        |         5 |     -0.0035 |    -0.0085 |    -0.0014 |    0.0029 |      -0.0094 |       0.0031 |
| unsw      | R2     | lgbm_flow | flow_ownrand minus us_slice     |         5 |      0.0026 |     0.0012 |     0.0053 |    0.0016 |      -0.004  |       0.0085 |
| unsw      | R2     | lgbm_flow | flow_seedpos minus flow_ownrand |         5 |      0.0001 |     0.0001 |     0.0002 |    0.0001 |      -0.0058 |       0.0063 |
| unsw      | R2     | lgbm_flow | flow_full minus flow_ownrand    |         5 |      0.0007 |    -0.003  |     0.0091 |    0.0049 |      -0.0049 |       0.0069 |
| unsw      | R2     | lgbm_flow | flow_ownrand minus FULL_flow    |         5 |      0      |    -0.0004 |     0.0007 |    0.0005 |      -0.0062 |       0.0061 |
| unsw      | R2     | lgbm_flow | FULL_flow minus FULL_off        |         5 |     -0.0014 |    -0.01   |     0.0027 |    0.005  |      -0.0079 |       0.0044 |

## 4. Per-family attack recall by arm at R2 (mean over seeds)
| dataset   | model     | family                   |   FULL_flow |   FULL_off |   FULL_window |   flow_full |   flow_ownrand |   flow_repro |   flow_seedpos |   off_repro |   off_slice |   off_unw |   us_slice |
|:----------|:----------|:-------------------------|------------:|-----------:|--------------:|------------:|---------------:|-------------:|---------------:|------------:|------------:|----------:|-----------:|
| cic17     | cnn_lstm  | Bot                      |       0.407 |      0.088 |         0.152 |       0.556 |          0.424 |        1     |          0.049 |       0.251 |       0.444 |     0.02  |      0.599 |
| cic17     | cnn_lstm  | DDoS                     |       0.212 |      0.982 |         0.94  |       0.984 |          0.234 |        0.063 |          0.246 |       0.998 |       0.251 |     0.985 |      0.748 |
| cic17     | cnn_lstm  | DoS Hulk                 |       0.205 |      0.984 |         0.984 |       0.997 |          0.208 |        0.016 |          0.271 |       0.999 |       0.248 |     0.993 |      0.712 |
| cic17     | cnn_lstm  | DoS Slowhttptest         |       0.207 |      0.91  |         0.959 |       0.946 |          0.216 |        0.004 |          0.202 |       0.945 |       0.208 |     0.824 |      0.779 |
| cic17     | cnn_lstm  | DoS slowloris            |       0.458 |      0.892 |         0.951 |       0.987 |          0.393 |        0.236 |          0.291 |       0.901 |       0.233 |     0.907 |      0.787 |
| cic17     | cnn_lstm  | FTP-Patator              |       0.347 |      0.936 |         0.95  |       0.985 |          0.292 |        0.524 |          0.19  |       0.953 |       0.241 |     0.92  |      0.642 |
| cic17     | cnn_lstm  | PortScan                 |       0.167 |      0.983 |         0.937 |       0.997 |          0.178 |        0.112 |          0.142 |       0.99  |       0.299 |     0.938 |      0.752 |
| cic17     | cnn_lstm  | SSH-Patator              |       0.351 |      0.837 |         0.864 |       0.802 |          0.342 |        0.659 |          0.234 |       0.95  |       0.49  |     0.759 |      0.601 |
| cic17     | cnn_lstm  | Web Attack - Brute Force |       0.404 |      0.177 |         0.35  |       0.474 |          0.404 |        0.107 |          0.155 |       0.512 |       0.493 |     0.066 |      0.6   |
| cic17     | cnn_lstm  | Web Attack - XSS         |       0.376 |      0.194 |         0.464 |       0.672 |          0.381 |        0.014 |          0.177 |       0.535 |       0.502 |     0.083 |      0.6   |
| cic17     | lgbm_flow | Bot                      |       0.399 |      0.81  |       nan     |       0.892 |          0.455 |      nan     |          0.454 |     nan     |       0.398 |     0.285 |      0.391 |
| cic17     | lgbm_flow | DDoS                     |       0.128 |      0.53  |       nan     |       0.59  |          0.128 |      nan     |          0.128 |     nan     |       0.149 |     0.421 |      0.128 |
| cic17     | lgbm_flow | DoS Hulk                 |       0.224 |      0.993 |       nan     |       0.996 |          0.217 |      nan     |          0.22  |     nan     |       0.244 |     0.963 |      0.207 |
| cic17     | lgbm_flow | DoS Slowhttptest         |       0.228 |      0.901 |       nan     |       0.917 |          0.202 |      nan     |          0.222 |     nan     |       0.243 |     0.874 |      0.2   |
| cic17     | lgbm_flow | DoS slowloris            |       0.266 |      0.962 |       nan     |       0.992 |          0.246 |      nan     |          0.253 |     nan     |       0.277 |     0.934 |      0.2   |
| cic17     | lgbm_flow | FTP-Patator              |       0.039 |      0.995 |       nan     |       0.998 |          0.039 |      nan     |          0.041 |     nan     |       0.039 |     0.994 |      0.039 |
| cic17     | lgbm_flow | PortScan                 |       0.001 |      0.996 |       nan     |       0.998 |          0     |      nan     |          0     |     nan     |       0.001 |     0.994 |      0.001 |
| cic17     | lgbm_flow | SSH-Patator              |       0.004 |      0.989 |       nan     |       0.996 |          0.007 |      nan     |          0.007 |     nan     |       0     |     0.994 |      0     |
| cic17     | lgbm_flow | Web Attack - Brute Force |       0.383 |      0.872 |       nan     |       0.9   |          0.383 |      nan     |          0.373 |     nan     |       0.205 |     0.804 |      0.208 |
| cic17     | lgbm_flow | Web Attack - XSS         |       0.377 |      0.904 |       nan     |       0.953 |          0.374 |      nan     |          0.376 |     nan     |       0.192 |     0.86  |      0.192 |
| unsw      | cnn_lstm  | Analysis                 |       0.927 |      0.986 |         0.901 |       0.964 |          0.913 |      nan     |          0.914 |     nan     |       0.937 |     0.882 |      0.972 |
| unsw      | cnn_lstm  | Backdoor                 |       0.998 |      0.998 |         0.99  |       1     |          0.998 |      nan     |          0.994 |     nan     |       0.995 |     0.981 |      0.998 |
| unsw      | cnn_lstm  | DoS                      |       0.997 |      0.998 |         0.985 |       0.999 |          0.996 |      nan     |          0.992 |     nan     |       0.993 |     0.98  |      0.997 |
| unsw      | cnn_lstm  | Exploits                 |       0.997 |      0.998 |         0.981 |       0.998 |          0.995 |      nan     |          0.991 |     nan     |       0.991 |     0.98  |      0.996 |
| unsw      | cnn_lstm  | Fuzzers                  |       0.96  |      0.991 |         0.879 |       0.993 |          0.933 |      nan     |          0.838 |     nan     |       0.914 |     0.753 |      0.963 |
| unsw      | cnn_lstm  | Generic                  |       1     |      1     |         0.999 |       1     |          1     |      nan     |          0.999 |     nan     |       1     |     0.998 |      1     |
| unsw      | cnn_lstm  | Reconnaissance           |       0.998 |      0.998 |         0.957 |       0.999 |          0.997 |      nan     |          0.981 |     nan     |       0.988 |     0.931 |      0.998 |
| unsw      | cnn_lstm  | Shellcode                |       0.999 |      1     |         0.986 |       0.999 |          1     |      nan     |          0.996 |     nan     |       0.988 |     0.977 |      0.998 |
| unsw      | cnn_lstm  | Worms                    |       1     |      1     |         0.99  |       1     |          1     |      nan     |          1     |     nan     |       0.99  |     0.94  |      1     |
| unsw      | lgbm_flow | Analysis                 |       0.881 |      0.824 |       nan     |       0.863 |          0.872 |      nan     |          0.873 |     nan     |       0.853 |     0.75  |      0.908 |
| unsw      | lgbm_flow | Backdoor                 |       1     |      0.999 |       nan     |       0.998 |          1     |      nan     |          0.999 |     nan     |       1     |     0.999 |      1     |
| unsw      | lgbm_flow | DoS                      |       0.998 |      0.998 |       nan     |       0.999 |          0.998 |      nan     |          0.998 |     nan     |       0.998 |     0.994 |      0.999 |
| unsw      | lgbm_flow | Exploits                 |       0.996 |      0.995 |       nan     |       0.997 |          0.997 |      nan     |          0.996 |     nan     |       0.995 |     0.988 |      0.998 |
| unsw      | lgbm_flow | Fuzzers                  |       0.797 |      0.848 |       nan     |       0.875 |          0.8   |      nan     |          0.8   |     nan     |       0.78  |     0.642 |      0.879 |
| unsw      | lgbm_flow | Generic                  |       1     |      1     |       nan     |       1     |          1     |      nan     |          1     |     nan     |       1     |     1     |      1     |
| unsw      | lgbm_flow | Reconnaissance           |       0.999 |      0.999 |       nan     |       0.999 |          0.999 |      nan     |          0.999 |     nan     |       0.999 |     0.998 |      0.999 |
| unsw      | lgbm_flow | Shellcode                |       1     |      1     |       nan     |       1     |          1     |      nan     |          1     |     nan     |       1     |     0.999 |      1     |
| unsw      | lgbm_flow | Worms                    |       0.991 |      1     |       nan     |       1     |          0.991 |      nan     |          0.991 |     nan     |       0.991 |     0.981 |      1     |

## GATE_CHANGELOG entry (disclosed post-look note)
GATE_CHANGELOG (P17, disclosed post-look note, 20 Nov 2026): C6 scores the C5 control arms (job_178, job_179; pipeline p17-v2.5-controls) against the saved FULL arms. C5 and C6 were specified AFTER the FULL (p17-v2.4) and remedial C1-C3 results were seen; the arms, the share-of-gap readout and its descriptive bands were written to config/C5_READOUT_PREDECLARED.md before any control result. EXPLORATORY: no hypothesis, gate, margin, seed or verdict was changed; no multiplicity adjustment; no mechanism is declared by a test. Source: p17-remedial-C6-v1.0.

## Required outputs

- tables/c6_integrity.csv: present
- tables/c6_arm_by_seed.csv: present
- tables/c6_arm_summary.csv: present
- tables/c6_share_of_gap.csv: present
- tables/c6_sequential_contrasts.csv: present
- tables/c6_family_recall_by_arm_R2.csv: present
- tables/c6_repro_check.csv: present
- GATE_CHANGELOG_ENTRY_C6.md: present

missing outputs: none
