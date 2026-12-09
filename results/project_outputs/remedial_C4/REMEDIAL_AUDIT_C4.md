# REMEDIAL_AUDIT_C4 - P17 (p17-remedial-C4-v1.0)

Run: Fri Nov 20 14:29:58 2026 | recorded P17_MODE REMEDIAL_C4 | local dummy: False
**Status: EXPLORATORY, post-look. CPU only, saved FULL predictions only (source run p17-v2.4, FULL_PAPER_RUN). No gate, hypothesis, margin or verdict changed; FULL outputs untouched; no multiplicity adjustment.**

## 0. Integrity
- FULL prediction files found: 685 of 685 expected; missing 0; extra 0; unparsed FULL-tagged names 0; duplicate keys 0 (asserted)
- Recomputed macro-F1 vs the FULL sidecar value, max absolute difference: 0.00e+00 over 685 files
- Sidecar json read for 685 files
- C4c design balanced for the variance decomposition: True

## C4a. Per-family attack recall, flow-level SMOTE versus off (B2, partial answer)
Recall = share of the family's windows predicted attack at threshold 0.5; paired by seed; CI = time-block bootstrap (1-hour blocks, 95%). A family is `lost` in a seed if recall under the flow arm is below 0.05 while recall with SMOTE off is at least 0.5. If most of the recall deficit sits in lost families, the collapse resembles missing training coverage; if recall falls inside retained families too, it resembles a distribution or placement effect. The reading is descriptive; the control arms of job_178/179 test it.
Per-seed lost-family summary:
| dataset   | rung   | model     |   seed |   n_attack_families |   n_lost_families | lost_families                                                                                                               |   share_attack_windows_in_lost |   pooled_recall_off |   pooled_recall_flow |   recall_off_kept |   recall_flow_kept |   share_of_recall_deficit_from_lost |   alarm_off |   alarm_flow |   fpr_off |   fpr_flow |
|:----------|:-------|:----------|-------:|--------------------:|------------------:|:----------------------------------------------------------------------------------------------------------------------------|-------------------------------:|--------------------:|---------------------:|------------------:|-------------------:|------------------------------------:|------------:|-------------:|----------:|-----------:|
| cic17     | R0     | cnn_lstm  |      0 |                  10 |                 4 | DoS Hulk;DoS Slowhttptest;FTP-Patator;SSH-Patator                                                                           |                          0.457 |               0.981 |                0.378 |             0.977 |              0.677 |                               0.73  |       0.2   |        0.101 |     0.011 |      0.034 |
| cic17     | R0     | cnn_lstm  |      1 |                  10 |                 4 | DoS slowloris;FTP-Patator;PortScan;SSH-Patator                                                                              |                          0.325 |               0.983 |                0.653 |             0.99  |              0.967 |                               0.953 |       0.201 |        0.128 |     0.012 |      0.001 |
| cic17     | R0     | cnn_lstm  |      2 |                  10 |                 5 | DoS Hulk;DoS Slowhttptest;DoS slowloris;FTP-Patator;SSH-Patator                                                             |                          0.466 |               0.975 |                0.307 |             0.97  |              0.546 |                               0.661 |       0.201 |        0.076 |     0.012 |      0.02  |
| cic17     | R0     | cnn_lstm  |      3 |                  10 |                 1 | FTP-Patator                                                                                                                 |                          0.014 |               0.982 |                0.271 |             0.984 |              0.274 |                               0.017 |       0.2   |        0.096 |     0.011 |      0.054 |
| cic17     | R0     | cnn_lstm  |      4 |                  10 |                 7 | DDoS;DoS Hulk;DoS Slowhttptest;DoS slowloris;FTP-Patator;PortScan;SSH-Patator                                               |                          0.993 |               0.981 |                0     |             0.195 |              0     |                               0.999 |       0.2   |        0     |     0.012 |      0     |
| cic17     | R0     | lgbm_flow |      0 |                  10 |                 6 | DoS Slowhttptest;DoS slowloris;FTP-Patator;SSH-Patator;Web Attack - Brute Force;Web Attack - XSS                            |                          0.05  |               0.999 |                0.463 |             0.999 |              0.487 |                               0.092 |       0.196 |        0.091 |     0.001 |      0.001 |
| cic17     | R0     | lgbm_flow |      1 |                  10 |                 8 | Bot;DoS Slowhttptest;DoS slowloris;FTP-Patator;PortScan;SSH-Patator;Web Attack - Brute Force;Web Attack - XSS               |                          0.342 |               0.999 |                0.571 |             1     |              0.866 |                               0.795 |       0.196 |        0.113 |     0.001 |      0.001 |
| cic17     | R0     | lgbm_flow |      2 |                  10 |                 6 | DoS Slowhttptest;DoS slowloris;FTP-Patator;SSH-Patator;Web Attack - Brute Force;Web Attack - XSS                            |                          0.05  |               0.999 |                0.564 |             0.999 |              0.594 |                               0.115 |       0.196 |        0.111 |     0.001 |      0.001 |
| cic17     | R0     | lgbm_flow |      3 |                  10 |                 6 | DoS Slowhttptest;DoS slowloris;FTP-Patator;SSH-Patator;Web Attack - Brute Force;Web Attack - XSS                            |                          0.051 |               0.999 |                0.43  |             0.999 |              0.453 |                               0.089 |       0.195 |        0.085 |     0.001 |      0.002 |
| cic17     | R0     | lgbm_flow |      4 |                  10 |                10 | Bot;DDoS;DoS Hulk;DoS Slowhttptest;DoS slowloris;FTP-Patator;PortScan;SSH-Patator;Web Attack - Brute Force;Web Attack - XSS |                          1     |               0.999 |                0     |           nan     |            nan     |                               1     |       0.195 |        0     |     0.001 |      0     |
| cic17     | R2     | cnn_lstm  |      0 |                  10 |                 4 | DoS Hulk;DoS Slowhttptest;PortScan;Web Attack - XSS                                                                         |                          0.676 |               0.988 |                0.059 |             0.973 |              0.144 |                               0.711 |       0.193 |        0.147 |     0.031 |      0.165 |
| cic17     | R2     | cnn_lstm  |      1 |                  10 |                 1 | SSH-Patator                                                                                                                 |                          0.006 |               0.988 |                0.912 |             0.989 |              0.917 |                               0.071 |       0.22  |        0.198 |     0.023 |      0.013 |
| cic17     | R2     | cnn_lstm  |      2 |                  10 |                 4 | DDoS;DoS Hulk;DoS Slowhttptest;PortScan                                                                                     |                          0.943 |               0.981 |                0.032 |             0.777 |              0.439 |                               0.98  |       0.189 |        0.1   |     0.025 |      0.115 |
| cic17     | R2     | cnn_lstm  |      3 |                  10 |                 6 | DDoS;DoS Hulk;DoS Slowhttptest;FTP-Patator;PortScan;SSH-Patator                                                             |                          0.977 |               0.961 |                0.009 |             0.716 |              0.212 |                               0.988 |       0.213 |        0.009 |     0.016 |      0.009 |
| cic17     | R2     | cnn_lstm  |      4 |                  10 |                 4 | DDoS;DoS Hulk;DoS Slowhttptest;PortScan                                                                                     |                          0.959 |               0.949 |                0.02  |             0.682 |              0.469 |                               0.991 |       0.168 |        0.021 |     0.023 |      0.022 |
| cic17     | R2     | lgbm_flow |      0 |                  10 |                 9 | DDoS;DoS Hulk;DoS Slowhttptest;DoS slowloris;FTP-Patator;PortScan;SSH-Patator;Web Attack - Brute Force;Web Attack - XSS     |                          0.995 |               0.873 |                0.005 |             0.768 |              0.996 |                               1.001 |       0.149 |        0.004 |     0.002 |      0.003 |
| cic17     | R2     | lgbm_flow |      1 |                  10 |                 5 | Bot;PortScan;SSH-Patator;Web Attack - Brute Force;Web Attack - XSS                                                          |                          0.333 |               0.885 |                0.583 |             0.831 |              0.873 |                               1.092 |       0.183 |        0.121 |     0.002 |      0.002 |
| cic17     | R2     | lgbm_flow |      2 |                  10 |                 9 | DDoS;DoS Hulk;DoS Slowhttptest;DoS slowloris;FTP-Patator;PortScan;SSH-Patator;Web Attack - Brute Force;Web Attack - XSS     |                          0.995 |               0.87  |                0.005 |             0.909 |              1     |                               1     |       0.151 |        0.008 |     0.002 |      0.009 |
| cic17     | R2     | lgbm_flow |      3 |                  10 |                 8 | Bot;DDoS;DoS Hulk;DoS Slowhttptest;DoS slowloris;FTP-Patator;PortScan;SSH-Patator                                           |                          0.997 |               0.887 |                0.004 |             0.831 |              0.881 |                               1     |       0.185 |        0.001 |     0.001 |      0     |
| cic17     | R2     | lgbm_flow |      4 |                  10 |                 5 | Bot;DDoS;FTP-Patator;PortScan;SSH-Patator                                                                                   |                          0.544 |               0.834 |                0.06  |             0.979 |              0.13  |                               0.5   |       0.132 |        0.012 |     0.001 |      0.003 |
| unsw      | R0     | cnn_lstm  |      0 |                   9 |                 0 |                                                                                                                             |                          0     |               0.989 |                0.998 |             0.989 |              0.998 |                             nan     |       0.135 |        0.138 |     0.011 |      0.013 |
| unsw      | R0     | cnn_lstm  |      1 |                   9 |                 0 |                                                                                                                             |                          0     |               0.997 |                0.999 |             0.997 |              0.999 |                             nan     |       0.138 |        0.139 |     0.013 |      0.014 |
| unsw      | R0     | cnn_lstm  |      2 |                   9 |                 0 |                                                                                                                             |                          0     |               0.995 |                0.995 |             0.995 |              0.995 |                             nan     |       0.137 |        0.137 |     0.013 |      0.013 |
| unsw      | R0     | cnn_lstm  |      3 |                   9 |                 0 |                                                                                                                             |                          0     |               0.997 |                0.999 |             0.997 |              0.999 |                             nan     |       0.138 |        0.139 |     0.013 |      0.014 |
| unsw      | R0     | cnn_lstm  |      4 |                   9 |                 0 |                                                                                                                             |                          0     |               0.998 |                0.989 |             0.998 |              0.989 |                               0     |       0.14  |        0.136 |     0.013 |      0.011 |
| unsw      | R0     | lgbm_flow |      0 |                   9 |                 0 |                                                                                                                             |                          0     |               0.986 |                0.983 |             0.986 |              0.983 |                               0     |       0.131 |        0.13  |     0.007 |      0.006 |
| unsw      | R0     | lgbm_flow |      1 |                   9 |                 0 |                                                                                                                             |                          0     |               0.986 |                0.987 |             0.986 |              0.987 |                             nan     |       0.131 |        0.132 |     0.007 |      0.008 |
| unsw      | R0     | lgbm_flow |      2 |                   9 |                 0 |                                                                                                                             |                          0     |               0.985 |                0.983 |             0.985 |              0.983 |                               0     |       0.13  |        0.13  |     0.006 |      0.006 |
| unsw      | R0     | lgbm_flow |      3 |                   9 |                 0 |                                                                                                                             |                          0     |               0.987 |                0.984 |             0.987 |              0.984 |                               0     |       0.131 |        0.131 |     0.007 |      0.007 |
| unsw      | R0     | lgbm_flow |      4 |                   9 |                 0 |                                                                                                                             |                          0     |               0.987 |                0.983 |             0.987 |              0.983 |                               0     |       0.133 |        0.132 |     0.007 |      0.006 |
| unsw      | R2     | cnn_lstm  |      0 |                   9 |                 0 |                                                                                                                             |                          0     |               0.999 |                0.99  |             0.999 |              0.99  |                               0     |       0.142 |        0.138 |     0.012 |      0.009 |
| unsw      | R2     | cnn_lstm  |      1 |                   9 |                 0 |                                                                                                                             |                          0     |               0.999 |                0.999 |             0.999 |              0.999 |                               0     |       0.146 |        0.15  |     0.016 |      0.021 |
| unsw      | R2     | cnn_lstm  |      2 |                   9 |                 0 |                                                                                                                             |                          0     |               1     |                0.995 |             1     |              0.995 |                               0     |       0.124 |        0.122 |     0.015 |      0.013 |
| unsw      | R2     | cnn_lstm  |      3 |                   9 |                 0 |                                                                                                                             |                          0     |               0.998 |                0.998 |             0.998 |              0.998 |                               0     |       0.141 |        0.141 |     0.015 |      0.015 |
| unsw      | R2     | cnn_lstm  |      4 |                   9 |                 0 |                                                                                                                             |                          0     |               0.998 |                0.998 |             0.998 |              0.998 |                               0     |       0.139 |        0.139 |     0.016 |      0.015 |
| unsw      | R2     | lgbm_flow |      0 |                   9 |                 0 |                                                                                                                             |                          0     |               0.987 |                0.983 |             0.987 |              0.983 |                               0     |       0.136 |        0.135 |     0.007 |      0.005 |
| unsw      | R2     | lgbm_flow |      1 |                   9 |                 0 |                                                                                                                             |                          0     |               0.989 |                0.986 |             0.989 |              0.986 |                               0     |       0.14  |        0.144 |     0.011 |      0.016 |
| unsw      | R2     | lgbm_flow |      2 |                   9 |                 0 |                                                                                                                             |                          0     |               0.988 |                0.981 |             0.988 |              0.981 |                               0     |       0.119 |        0.116 |     0.01  |      0.008 |
| unsw      | R2     | lgbm_flow |      3 |                   9 |                 0 |                                                                                                                             |                          0     |               0.984 |                0.983 |             0.984 |              0.983 |                               0     |       0.134 |        0.134 |     0.009 |      0.009 |
| unsw      | R2     | lgbm_flow |      4 |                   9 |                 0 |                                                                                                                             |                          0     |               0.985 |                0.982 |             0.985 |              0.982 |                               0     |       0.132 |        0.132 |     0.009 |      0.009 |

Paired per-family difference (flow minus off), CNN-LSTM, R2:
| dataset   | rung   | model    | family                   |   n_seeds |   mean_n_windows |   recall_off |   recall_flow |   diff_flow_minus_off |   ci_lo |   ci_hi |   seeds_family_lost |
|:----------|:-------|:---------|:-------------------------|----------:|-----------------:|-------------:|--------------:|----------------------:|--------:|--------:|--------------------:|
| cic17     | R2     | cnn_lstm | Bot                      |         5 |            225.6 |        0.088 |         0.407 |                 0.319 |   0.081 |   0.359 |                   0 |
| cic17     | R2     | cnn_lstm | DDoS                     |         5 |          14268   |        0.982 |         0.212 |                -0.77  |  -0.969 |   0.012 |                   3 |
| cic17     | R2     | cnn_lstm | DoS Hulk                 |         5 |          24025   |        0.984 |         0.205 |                -0.779 |  -0.98  |   0.002 |                   4 |
| cic17     | R2     | cnn_lstm | DoS Slowhttptest         |         5 |            507.2 |        0.91  |         0.207 |                -0.703 |  -0.9   |   0.014 |                   4 |
| cic17     | R2     | cnn_lstm | DoS slowloris            |         5 |            722   |        0.892 |         0.458 |                -0.435 |  -0.696 |   0.108 |                   0 |
| cic17     | R2     | cnn_lstm | FTP-Patator              |         5 |            836.4 |        0.936 |         0.347 |                -0.589 |  -0.767 |  -0.106 |                   1 |
| cic17     | R2     | cnn_lstm | PortScan                 |         5 |          13349   |        0.983 |         0.167 |                -0.816 |  -0.932 |  -0.062 |                   4 |
| cic17     | R2     | cnn_lstm | SSH-Patator              |         5 |            521.4 |        0.837 |         0.351 |                -0.486 |  -0.617 |   0.033 |                   2 |
| cic17     | R2     | cnn_lstm | Web Attack - Brute Force |         5 |            102   |        0.177 |         0.404 |                 0.227 |  -0.049 |   0.392 |                   0 |
| cic17     | R2     | cnn_lstm | Web Attack - XSS         |         5 |             65.2 |        0.194 |         0.376 |                 0.182 |  -0.186 |   0.37  |                   1 |
| unsw      | R2     | cnn_lstm | Analysis                 |         5 |            304.4 |        0.986 |         0.927 |                -0.059 |  -0.134 |  -0.01  |                   0 |
| unsw      | R2     | cnn_lstm | Backdoor                 |         5 |            250.2 |        0.998 |         0.998 |                -0     |  -0.007 |   0.005 |                   0 |
| unsw      | R2     | cnn_lstm | DoS                      |         5 |           1849.2 |        0.998 |         0.997 |                -0.001 |  -0.005 |   0.002 |                   0 |
| unsw      | R2     | cnn_lstm | Exploits                 |         5 |           4963.4 |        0.998 |         0.997 |                -0.002 |  -0.003 |  -0.001 |                   0 |
| unsw      | R2     | cnn_lstm | Fuzzers                  |         5 |           2848.6 |        0.991 |         0.96  |                -0.03  |  -0.039 |  -0.021 |                   0 |
| unsw      | R2     | cnn_lstm | Generic                  |         5 |          25681.6 |        1     |         1     |                -0     |  -0     |   0     |                   0 |
| unsw      | R2     | cnn_lstm | Reconnaissance           |         5 |           1657.4 |        0.998 |         0.998 |                -0     |  -0.002 |   0.002 |                   0 |
| unsw      | R2     | cnn_lstm | Shellcode                |         5 |            181.2 |        1     |         0.999 |                -0.001 |  -0.003 |   0     |                   0 |
| unsw      | R2     | cnn_lstm | Worms                    |         5 |             19.6 |        1     |         1     |                 0     |   0     |   0     |                   0 |

## C4b. Seed-level contrasts and the R1-only fit (A1)
Contrasts are macro-F1 differences (A minus B) paired by seed index; the two rungs use different random splits or chunks, so the pairing is by seed value only. Intervals are t intervals over 5 seeds; TOST p is the larger of the two one-sided p values.
| dataset   | model     | contrast             |   n_seeds |   mean_diff |     sd |   ci95_lo |   ci95_hi |   ci90_lo |   ci90_hi |   p_tost_pm0p02 |   p_tost_pm0p01 | inside_pm0p02_90   | inside_pm0p01_90   | note                                                                           |
|:----------|:----------|:---------------------|----------:|------------:|-------:|----------:|----------:|----------:|----------:|----------------:|----------------:|:-------------------|:-------------------|:-------------------------------------------------------------------------------|
| cic17     | cnn_lstm  | R1_k1 minus R1_k1000 |         5 |      0.0021 | 0.0057 |   -0.005  |    0.0092 |   -0.0033 |    0.0076 |          0.0011 |          0.0183 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R1_k1 minus R1_k100  |         5 |     -0.0001 | 0.0021 |   -0.0028 |    0.0025 |   -0.0022 |    0.0019 |          0      |          0.0002 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R1_k1 minus R1_k20   |         5 |      0.0004 | 0.0048 |   -0.0055 |    0.0063 |   -0.0042 |    0.0049 |          0.0004 |          0.0054 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R1_k1 minus R1_k5    |         5 |     -0.0005 | 0.0015 |   -0.0023 |    0.0014 |   -0.0019 |    0.001  |          0      |          0.0001 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R0 minus R1_k1       |         5 |     -0.0006 | 0.0022 |   -0.0034 |    0.0022 |   -0.0027 |    0.0016 |          0      |          0.0004 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R0g minus R0         |         5 |      0.0003 | 0.0018 |   -0.0019 |    0.0025 |   -0.0014 |    0.002  |          0      |          0.0001 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R1_k1 minus R2       |         5 |      0.0198 | 0.0098 |    0.0076 |    0.0321 |    0.0105 |    0.0292 |          0.4864 |          0.9555 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R1_k1000 minus R2    |         5 |      0.0177 | 0.0065 |    0.0097 |    0.0257 |    0.0116 |    0.0239 |          0.2368 |          0.9722 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R0 minus R2          |         5 |      0.0193 | 0.0087 |    0.0085 |    0.03   |    0.011  |    0.0275 |          0.4295 |          0.9626 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | cnn_lstm  | R0 minus R1_k1000    |         5 |      0.0015 | 0.0051 |   -0.0048 |    0.0079 |   -0.0034 |    0.0064 |          0.0007 |          0.0106 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R1_k1 minus R1_k1000 |         5 |      0.0004 | 0.0009 |   -0.0008 |    0.0015 |   -0.0005 |    0.0013 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R1_k1 minus R1_k100  |         5 |      0      | 0.0001 |   -0.0001 |    0.0002 |   -0.0001 |    0.0001 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R1_k1 minus R1_k20   |         5 |     -0.0001 | 0.0001 |   -0.0002 |    0.0001 |   -0.0002 |    0.0001 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R1_k1 minus R1_k5    |         5 |     -0      | 0.0001 |   -0.0002 |    0.0001 |   -0.0001 |    0.0001 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R0 minus R1_k1       |         5 |     -0      | 0.0001 |   -0.0001 |    0.0001 |   -0.0001 |    0.0001 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R0g minus R0         |         5 |      0      | 0      |   -0      |    0      |   -0      |    0      |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R1_k1 minus R2       |         5 |      0.0426 | 0.0064 |    0.0347 |    0.0506 |    0.0365 |    0.0487 |          0.9993 |          0.9998 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R1_k1000 minus R2    |         5 |      0.0423 | 0.0071 |    0.0334 |    0.0511 |    0.0355 |    0.049  |          0.9989 |          0.9997 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R0 minus R2          |         5 |      0.0426 | 0.0063 |    0.0348 |    0.0505 |    0.0366 |    0.0486 |          0.9993 |          0.9998 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17     | lgbm_flow | R0 minus R1_k1000    |         5 |      0.0004 | 0.001  |   -0.0009 |    0.0016 |   -0.0006 |    0.0013 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R1_k1 minus R1_k1000 |         5 |      0.0014 | 0.0019 |   -0.001  |    0.0037 |   -0.0004 |    0.0031 |          0      |          0.0002 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R1_k1 minus R1_k100  |         5 |     -0.0001 | 0.0008 |   -0.0012 |    0.0009 |   -0.0009 |    0.0006 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R1_k1 minus R1_k20   |         5 |      0.0001 | 0.0007 |   -0.0007 |    0.001  |   -0.0005 |    0.0008 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R1_k1 minus R1_k5    |         5 |      0.0002 | 0.0007 |   -0.0006 |    0.0011 |   -0.0004 |    0.0009 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R0 minus R1_k1       |         5 |     -0.0007 | 0.001  |   -0.0019 |    0.0005 |   -0.0016 |    0.0002 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R0g minus R0         |         5 |      0.0003 | 0.0005 |   -0.0003 |    0.0009 |   -0.0001 |    0.0008 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R1_k1 minus R2       |         5 |      0.1237 | 0.0713 |    0.0352 |    0.2122 |    0.0558 |    0.1916 |          0.9844 |          0.9883 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R1_k1000 minus R2    |         5 |      0.1224 | 0.0696 |    0.0359 |    0.2088 |    0.056  |    0.1888 |          0.9848 |          0.9887 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R0 minus R2          |         5 |      0.123  | 0.0716 |    0.0341 |    0.2119 |    0.0547 |    0.1913 |          0.9838 |          0.9879 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | cnn_lstm  | R0 minus R1_k1000    |         5 |      0.0006 | 0.0026 |   -0.0026 |    0.0039 |   -0.0019 |    0.0031 |          0      |          0.0007 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R1_k1 minus R1_k1000 |         5 |      0.0001 | 0.0021 |   -0.0025 |    0.0028 |   -0.0019 |    0.0022 |          0      |          0.0002 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R1_k1 minus R1_k100  |         5 |      0      | 0.001  |   -0.0013 |    0.0013 |   -0.001  |    0.001  |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R1_k1 minus R1_k20   |         5 |     -0.0002 | 0.0004 |   -0.0008 |    0.0003 |   -0.0007 |    0.0002 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R1_k1 minus R1_k5    |         5 |     -0.0003 | 0.0006 |   -0.0011 |    0.0004 |   -0.0009 |    0.0003 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R0 minus R1_k1       |         5 |      0.0001 | 0.0003 |   -0.0002 |    0.0004 |   -0.0002 |    0.0003 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R0g minus R0         |         5 |      0      | 0      |    0      |    0      |    0      |    0      |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R1_k1 minus R2       |         5 |      0.058  | 0.0525 |   -0.0072 |    0.1231 |    0.0079 |    0.108  |          0.9095 |          0.9448 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R1_k1000 minus R2    |         5 |      0.0578 | 0.0532 |   -0.0083 |    0.1239 |    0.0071 |    0.1086 |          0.9064 |          0.9426 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R0 minus R2          |         5 |      0.0581 | 0.0526 |   -0.0073 |    0.1234 |    0.0079 |    0.1082 |          0.9095 |          0.9447 | False              | False              | paired by seed index only: the two rungs use different random splits or chunks |
| cic17c    | lgbm_flow | R0 minus R1_k1000    |         5 |      0.0002 | 0.002  |   -0.0022 |    0.0027 |   -0.0016 |    0.0021 |          0      |          0.0002 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R1_k1 minus R1_k1000 |         5 |     -0.0008 | 0.0023 |   -0.0037 |    0.002  |   -0.0031 |    0.0014 |          0      |          0.0005 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R1_k1 minus R1_k100  |         5 |      0.0011 | 0.0017 |   -0.001  |    0.0032 |   -0.0005 |    0.0027 |          0      |          0.0001 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R1_k1 minus R1_k20   |         5 |      0.0001 | 0.0014 |   -0.0017 |    0.0018 |   -0.0013 |    0.0014 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R1_k1 minus R1_k5    |         5 |      0.0025 | 0.0036 |   -0.002  |    0.0069 |   -0.001  |    0.0059 |          0.0002 |          0.0046 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R0 minus R1_k1       |         5 |     -0.0007 | 0.0006 |   -0.0015 |   -0      |   -0.0013 |   -0.0002 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R0g minus R0         |         5 |     -0.0003 | 0.0002 |   -0.0005 |   -0.0001 |   -0.0004 |   -0.0001 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R1_k1 minus R2       |         5 |      0.0039 | 0.0034 |   -0.0003 |    0.0081 |    0.0007 |    0.0072 |          0.0002 |          0.008  | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R1_k1000 minus R2    |         5 |      0.0048 | 0.0036 |    0.0003 |    0.0093 |    0.0013 |    0.0082 |          0.0004 |          0.0161 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R0 minus R2          |         5 |      0.0032 | 0.0033 |   -0.0009 |    0.0073 |    0.0001 |    0.0063 |          0.0002 |          0.0049 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | cnn_lstm  | R0 minus R1_k1000    |         5 |     -0.0016 | 0.0023 |   -0.0044 |    0.0013 |   -0.0038 |    0.0006 |          0      |          0.0006 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R1_k1 minus R1_k1000 |         5 |      0.0005 | 0.0013 |   -0.0011 |    0.0021 |   -0.0007 |    0.0017 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R1_k1 minus R1_k100  |         5 |      0.001  | 0.0006 |    0.0002 |    0.0017 |    0.0004 |    0.0015 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R1_k1 minus R1_k20   |         5 |      0.0006 | 0.0003 |    0.0001 |    0.001  |    0.0002 |    0.0009 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R1_k1 minus R1_k5    |         5 |      0.0001 | 0.0003 |   -0.0002 |    0.0005 |   -0.0001 |    0.0004 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R0 minus R1_k1       |         5 |      0.0001 | 0.0004 |   -0.0004 |    0.0005 |   -0.0003 |    0.0004 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R0g minus R0         |         5 |      0      | 0      |   -0      |    0.0001 |   -0      |    0.0001 |          0      |          0      | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R1_k1 minus R2       |         5 |      0.0048 | 0.003  |    0.0011 |    0.0085 |    0.002  |    0.0077 |          0.0002 |          0.0089 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R1_k1000 minus R2    |         5 |      0.0043 | 0.0036 |   -0.0002 |    0.0088 |    0.0009 |    0.0078 |          0.0003 |          0.0124 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R0 minus R2          |         5 |      0.0049 | 0.0031 |    0.001  |    0.0088 |    0.0019 |    0.0079 |          0.0002 |          0.011  | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |
| unsw      | lgbm_flow | R0 minus R1_k1000    |         5 |      0.0006 | 0.0015 |   -0.0013 |    0.0024 |   -0.0008 |    0.002  |          0      |          0.0001 | True               | True               | paired by seed index only: the two rungs use different random splits or chunks |

H1-type fit: gain = per-seed OLS slope of macro-F1 on measured shared-flow fraction times the R1_k1 overlap, 90% t interval over seeds. `R2_plus_R1` reproduces the FULL H1 construction; `R1_only` drops R2.
| dataset   | model     | fit                     |   n_seeds |   mean_slope |   overlap_R1_k1 |   predicted_gain |   gain_ci90_lo |   gain_ci90_hi |   p_tost_pm0p02 |   p_tost_pm0p01 | equivalent_pm0p02   | equivalent_pm0p01   |
|:----------|:----------|:------------------------|----------:|-------------:|----------------:|-----------------:|---------------:|---------------:|----------------:|----------------:|:--------------------|:--------------------|
| cic17     | cnn_lstm  | R1_only                 |         5 |       0.0014 |               1 |           0.0014 |        -0.0021 |         0.0048 |          0.0002 |          0.003  | True                | True                |
| cic17     | cnn_lstm  | R2_plus_R1 (as FULL H1) |         5 |       0.0083 |               1 |           0.0083 |         0.0029 |         0.0138 |          0.0052 |          0.2762 | True                | False               |
| cic17     | lgbm_flow | R1_only                 |         5 |       0.0002 |               1 |           0.0002 |        -0.0001 |         0.0006 |          0      |          0      | True                | True                |
| cic17     | lgbm_flow | R2_plus_R1 (as FULL H1) |         5 |       0.016  |               1 |           0.016  |         0.0139 |         0.0181 |          0.0077 |          0.9981 | True                | False               |
| cic17c    | cnn_lstm  | R1_only                 |         5 |       0.0005 |               1 |           0.0005 |        -0.0003 |         0.0014 |          0      |          0      | True                | True                |
| cic17c    | cnn_lstm  | R2_plus_R1 (as FULL H1) |         5 |       0.0462 |               1 |           0.0462 |         0.0205 |         0.0719 |          0.9524 |          0.9802 | False               | False               |
| cic17c    | lgbm_flow | R1_only                 |         5 |       0.0002 |               1 |           0.0002 |        -0.001  |         0.0014 |          0      |          0      | True                | True                |
| cic17c    | lgbm_flow | R2_plus_R1 (as FULL H1) |         5 |       0.0217 |               1 |           0.0217 |         0.0035 |         0.0399 |          0.5741 |          0.8791 | False               | False               |
| unsw      | cnn_lstm  | R1_only                 |         5 |      -0.0012 |               1 |          -0.0012 |        -0.0035 |         0.0012 |          0      |          0.0007 | True                | True                |
| unsw      | cnn_lstm  | R2_plus_R1 (as FULL H1) |         5 |       0.0003 |               1 |           0.0003 |        -0.0028 |         0.0034 |          0.0001 |          0.0013 | True                | True                |
| unsw      | lgbm_flow | R1_only                 |         5 |       0.0007 |               1 |           0.0007 |         0.0001 |         0.0013 |          0      |          0      | True                | True                |
| unsw      | lgbm_flow | R2_plus_R1 (as FULL H1) |         5 |       0.0022 |               1 |           0.0022 |         0.0013 |         0.0031 |          0      |          0      | True                | True                |

## C4c. Prevalence-standardised metrics (A5, B6)
Standardised macro-F1 recomputes the two class F1 values from the file's attack recall (TPR) and benign false-positive rate (FPR) at a common prevalence pi (0.10 or 0.20); balanced accuracy is prevalence free. Variance decomposition as in C3 (balanced fixed effects; rule, dataset, model, rung; 240 cell-seed rows).
Rule-involving share, seed residual and rung share by metric:
| metric            |   rule_share |   seed_residual |   rung_alone |
|:------------------|-------------:|----------------:|-------------:|
| balanced_accuracy |       0.4756 |          0.076  |       0.0802 |
| macro_f1          |       0.5101 |          0.0469 |       0.053  |
| std_f1_p10        |       0.5649 |          0.0223 |       0.0243 |
| std_f1_p20        |       0.5492 |          0.0338 |       0.0358 |

Rung ordering last vs any, and CNN-LSTM minus LightGBM per rung, on each metric:
| dataset   | model                    | metric            |   tau_last_vs_any | order_last                | order_any                 |   same_order | rung    |   diff_last |   diff_any |
|:----------|:-------------------------|:------------------|------------------:|:--------------------------|:--------------------------|-------------:|:--------|------------:|-----------:|
| cic17     | cnn_lstm                 | macro_f1          |             0.667 | R1_k100 > R1_k1 > R0 > R2 | R1_k1 > R1_k100 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17     | cnn_lstm                 | std_f1_p10        |             0.333 | R1_k100 > R0 > R1_k1 > R2 | R1_k1 > R1_k100 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17     | cnn_lstm                 | std_f1_p20        |             0.667 | R1_k100 > R1_k1 > R0 > R2 | R1_k1 > R1_k100 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17     | cnn_lstm                 | balanced_accuracy |             0.667 | R1_k1 > R1_k100 > R0 > R2 | R1_k100 > R1_k1 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17     | lgbm_flow                | macro_f1          |             0.333 | R1_k1 > R0 > R1_k100 > R2 | R1_k100 > R1_k1 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17     | lgbm_flow                | std_f1_p10        |             1     | R1_k100 > R1_k1 > R0 > R2 | R1_k100 > R1_k1 > R0 > R2 |            1 | nan     |     nan     |    nan     |
| cic17     | lgbm_flow                | std_f1_p20        |             0.333 | R1_k1 > R0 > R1_k100 > R2 | R1_k100 > R1_k1 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17     | lgbm_flow                | balanced_accuracy |             0.667 | R1_k1 > R0 > R1_k100 > R2 | R1_k1 > R1_k100 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17     | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R0      |      -0.019 |     -0.016 |
| cic17     | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R0      |      -0.03  |     -0.037 |
| cic17     | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R0      |      -0.015 |     -0.002 |
| cic17     | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R1_k1   |      -0.019 |     -0.015 |
| cic17     | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R1_k1   |      -0.031 |     -0.03  |
| cic17     | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R1_k1   |      -0.013 |     -0.005 |
| cic17     | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R1_k100 |      -0.018 |     -0.016 |
| cic17     | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R1_k100 |      -0.03  |     -0.034 |
| cic17     | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R1_k100 |      -0.013 |     -0.004 |
| cic17     | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R2      |       0.004 |     -0.006 |
| cic17     | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R2      |      -0.019 |     -0.034 |
| cic17     | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R2      |       0.041 |      0.028 |
| cic17c    | cnn_lstm                 | macro_f1          |             0.667 | R1_k100 > R1_k1 > R0 > R2 | R1_k1 > R1_k100 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17c    | cnn_lstm                 | std_f1_p10        |             0.667 | R1_k100 > R1_k1 > R0 > R2 | R1_k1 > R1_k100 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17c    | cnn_lstm                 | std_f1_p20        |             0.667 | R1_k100 > R1_k1 > R0 > R2 | R1_k1 > R1_k100 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| cic17c    | cnn_lstm                 | balanced_accuracy |             1     | R1_k1 > R1_k100 > R0 > R2 | R1_k1 > R1_k100 > R0 > R2 |            1 | nan     |     nan     |    nan     |
| cic17c    | lgbm_flow                | macro_f1          |             0     | R0 > R1_k1 > R1_k100 > R2 | R1_k1 > R1_k100 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| cic17c    | lgbm_flow                | std_f1_p10        |            -0.333 | R1_k100 > R0 > R1_k1 > R2 | R2 > R1_k100 > R1_k1 > R0 |            0 | nan     |     nan     |    nan     |
| cic17c    | lgbm_flow                | std_f1_p20        |             0     | R1_k100 > R0 > R1_k1 > R2 | R1_k1 > R1_k100 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| cic17c    | lgbm_flow                | balanced_accuracy |            -0.333 | R0 > R1_k100 > R1_k1 > R2 | R1_k1 > R1_k100 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| cic17c    | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R0      |       0.004 |      0.047 |
| cic17c    | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R0      |       0.009 |      0.053 |
| cic17c    | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R0      |       0     |      0.059 |
| cic17c    | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R1_k1   |       0.005 |      0.041 |
| cic17c    | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R1_k1   |       0.011 |      0.049 |
| cic17c    | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R1_k1   |       0.001 |      0.05  |
| cic17c    | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R1_k100 |       0.005 |      0.04  |
| cic17c    | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R1_k100 |       0.011 |      0.047 |
| cic17c    | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R1_k100 |       0.001 |      0.051 |
| cic17c    | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R2      |      -0.061 |     -0.085 |
| cic17c    | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R2      |      -0.054 |     -0.067 |
| cic17c    | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R2      |      -0.072 |     -0.105 |
| unsw      | cnn_lstm                 | macro_f1          |             0     | R1_k1 > R0 > R1_k100 > R2 | R1_k100 > R1_k1 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| unsw      | cnn_lstm                 | std_f1_p10        |             0.333 | R1_k1 > R0 > R1_k100 > R2 | R1_k100 > R1_k1 > R0 > R2 |            0 | nan     |     nan     |    nan     |
| unsw      | cnn_lstm                 | std_f1_p20        |             0.333 | R1_k1 > R1_k100 > R0 > R2 | R1_k100 > R1_k1 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| unsw      | cnn_lstm                 | balanced_accuracy |             0.667 | R1_k100 > R1_k1 > R2 > R0 | R1_k1 > R1_k100 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| unsw      | lgbm_flow                | macro_f1          |             1     | R0 > R1_k1 > R1_k100 > R2 | R0 > R1_k1 > R1_k100 > R2 |            1 | nan     |     nan     |    nan     |
| unsw      | lgbm_flow                | std_f1_p10        |            -0.333 | R0 > R1_k1 > R1_k100 > R2 | R1_k100 > R1_k1 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| unsw      | lgbm_flow                | std_f1_p20        |            -0.333 | R0 > R1_k1 > R1_k100 > R2 | R1_k100 > R1_k1 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| unsw      | lgbm_flow                | balanced_accuracy |             0     | R1_k100 > R0 > R1_k1 > R2 | R1_k1 > R1_k100 > R2 > R0 |            0 | nan     |     nan     |    nan     |
| unsw      | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R0      |      -0.009 |      0.212 |
| unsw      | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R0      |      -0.011 |      0.308 |
| unsw      | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R0      |       0.001 |      0.203 |
| unsw      | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R1_k1   |      -0.008 |      0.222 |
| unsw      | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R1_k1   |      -0.011 |      0.302 |
| unsw      | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R1_k1   |       0.003 |      0.201 |
| unsw      | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R1_k100 |      -0.008 |      0.224 |
| unsw      | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R1_k100 |      -0.011 |      0.308 |
| unsw      | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R1_k100 |       0.003 |      0.201 |
| unsw      | cnn_lstm minus lgbm_flow | macro_f1          |           nan     | nan                       | nan                       |          nan | R2      |      -0.007 |      0.225 |
| unsw      | cnn_lstm minus lgbm_flow | std_f1_p10        |           nan     | nan                       | nan                       |          nan | R2      |      -0.009 |      0.293 |
| unsw      | cnn_lstm minus lgbm_flow | balanced_accuracy |           nan     | nan                       | nan                       |          nan | R2      |       0.003 |      0.205 |

## C4d. LightGBM collapse check (A6)
Collapsed = balanced accuracy at threshold 0.5 of at most 0.51 (benign-only predictions). If AUC is high while the file is collapsed, the failure is the 0.5 threshold; if AUC is below 0.60 the model did not learn.
| group              | dataset   |   files |   n_ba_le_0p51 |   n_benign_only |   n_collapsed_auc_ge_0p90 |   n_collapsed_auc_lt_0p60 |   min_auc |   median_auc |
|:-------------------|:----------|--------:|---------------:|----------------:|--------------------------:|--------------------------:|----------:|-------------:|
| SMOTE arm          | cic17     |      10 |              4 |               1 |                         0 |                         4 |     0.472 |        0.71  |
| SMOTE arm          | unsw      |      10 |              0 |               0 |                         0 |                         0 |     0.999 |        1     |
| block sweep (R2FS) | cic17     |      25 |             16 |              16 |                         9 |                         0 |     0.731 |        0.927 |
| block sweep (R2FS) | unsw      |      25 |              0 |               0 |                         0 |                         0 |     1     |        1     |
| label rule any     | cic17     |      20 |              0 |               0 |                         0 |                         0 |     0.963 |        0.982 |
| label rule any     | cic17c    |      20 |              0 |               0 |                         0 |                         0 |     0.942 |        0.962 |
| label rule any     | unsw      |      20 |              0 |               0 |                         0 |                         0 |     0.852 |        0.876 |
| ladder             | cic17     |      45 |              0 |               0 |                         0 |                         0 |     0.766 |        1     |
| ladder             | cic17c    |      45 |              1 |               1 |                         1 |                         0 |     0.978 |        1     |
| ladder             | unsw      |      45 |              0 |               0 |                         0 |                         0 |     0.999 |        1     |

## C4e. cic17c coverage, block occupancy and per-family F1 by model at R2 (B3, A3)
Occupied one-hour blocks per file (all files), by dataset and rung:
| dataset   | rung      |   files |   min_blocks |   median_blocks |   max_blocks |
|:----------|:----------|--------:|-------------:|----------------:|-------------:|
| cic17     | R0        |      50 |           48 |              49 |           49 |
| cic17     | R0g       |      10 |           48 |              49 |           49 |
| cic17     | R1_k1     |      35 |           48 |              49 |           49 |
| cic17     | R1_k100   |      20 |           47 |              48 |           49 |
| cic17     | R1_k1000  |      10 |           44 |              45 |           48 |
| cic17     | R1_k20    |      10 |           48 |              49 |           50 |
| cic17     | R1_k5     |      10 |           48 |              49 |           50 |
| cic17     | R2        |      50 |           41 |              41 |           43 |
| cic17     | R2FSb1800 |      10 |           24 |              25 |           27 |
| cic17     | R2FSb300  |      10 |           42 |              44 |           46 |
| cic17     | R2FSb3600 |      10 |           17 |              18 |           21 |
| cic17     | R2FSb60   |      10 |           44 |              45 |           48 |
| cic17     | R2FSb900  |      10 |           32 |              34 |           35 |
| cic17     | R3        |      10 |           18 |              19 |           19 |
| cic17c    | R0        |      35 |           48 |              49 |           50 |
| cic17c    | R0g       |      10 |           48 |              49 |           50 |
| cic17c    | R1_k1     |      35 |           48 |              49 |           49 |
| cic17c    | R1_k100   |      20 |           47 |              48 |           49 |
| cic17c    | R1_k1000  |      10 |           42 |              44 |           47 |
| cic17c    | R1_k20    |      10 |           48 |              48 |           49 |
| cic17c    | R1_k5     |      10 |           48 |              48 |           49 |
| cic17c    | R2        |      35 |           41 |              42 |           44 |
| cic17c    | R3        |      10 |           18 |              19 |           19 |
| unsw      | R0        |      50 |           27 |              27 |           27 |
| unsw      | R0g       |      10 |           27 |              27 |           27 |
| unsw      | R1_k1     |      35 |           27 |              27 |           27 |
| unsw      | R1_k100   |      20 |           27 |              27 |           27 |
| unsw      | R1_k1000  |      10 |           27 |              27 |           27 |
| unsw      | R1_k20    |      10 |           27 |              27 |           27 |
| unsw      | R1_k5     |      10 |           27 |              27 |           27 |
| unsw      | R2        |      50 |           24 |              25 |           27 |
| unsw      | R2FSb1800 |      10 |           12 |              14 |           14 |
| unsw      | R2FSb300  |      10 |           22 |              24 |           27 |
| unsw      | R2FSb3600 |      10 |            8 |              10 |           11 |
| unsw      | R2FSb60   |      10 |           27 |              27 |           27 |
| unsw      | R2FSb900  |      10 |           17 |              19 |           22 |
| unsw      | R3        |      10 |           25 |              25 |           25 |

Per-family F1 by model at R2 (mean and sd over seeds, mean windows and mean occupied blocks):
| dataset   | model       | family                   |   seeds |   mean_windows |   mean_blocks_occupied |   f1_mean |   f1_sd |   recall_mean |
|:----------|:------------|:-------------------------|--------:|---------------:|-----------------------:|----------:|--------:|--------------:|
| cic17     | cnn_lstm    | Bot                      |       5 |          225.6 |                    3   |     0.006 |   0.006 |         0.088 |
| cic17     | cnn_lstm    | DDoS                     |       5 |        14268   |                    1   |     0.822 |   0.036 |         0.982 |
| cic17     | cnn_lstm    | DoS Hulk                 |       5 |        24025   |                    1.8 |     0.884 |   0.016 |         0.984 |
| cic17     | cnn_lstm    | DoS Slowhttptest         |       5 |          507.2 |                    1   |     0.138 |   0.047 |         0.91  |
| cic17     | cnn_lstm    | DoS slowloris            |       5 |          722   |                    1.8 |     0.185 |   0.099 |         0.892 |
| cic17     | cnn_lstm    | FTP-Patator              |       5 |          836.4 |                    1.8 |     0.208 |   0.039 |         0.936 |
| cic17     | cnn_lstm    | PortScan                 |       5 |        13349   |                    2.4 |     0.773 |   0.115 |         0.983 |
| cic17     | cnn_lstm    | SSH-Patator              |       5 |          521.4 |                    1.6 |     0.131 |   0.056 |         0.837 |
| cic17     | cnn_lstm    | Web Attack - Brute Force |       5 |          102   |                    1.2 |     0.006 |   0.009 |         0.177 |
| cic17     | cnn_lstm    | Web Attack - XSS         |       5 |           65.2 |                    1   |     0.005 |   0.006 |         0.194 |
| cic17     | lgbm_flow   | Bot                      |       5 |          225.6 |                    3   |     0.453 |   0.087 |         0.81  |
| cic17     | lgbm_flow   | DDoS                     |       5 |        14268   |                    1   |     0.679 |   0.03  |         0.53  |
| cic17     | lgbm_flow   | DoS Hulk                 |       5 |        24025   |                    1.8 |     0.988 |   0.003 |         0.993 |
| cic17     | lgbm_flow   | DoS Slowhttptest         |       5 |          507.2 |                    1   |     0.655 |   0.112 |         0.901 |
| cic17     | lgbm_flow   | DoS slowloris            |       5 |          722   |                    1.8 |     0.736 |   0.148 |         0.962 |
| cic17     | lgbm_flow   | FTP-Patator              |       5 |          836.4 |                    1.8 |     0.797 |   0.043 |         0.995 |
| cic17     | lgbm_flow   | PortScan                 |       5 |        13349   |                    2.4 |     0.977 |   0.016 |         0.996 |
| cic17     | lgbm_flow   | SSH-Patator              |       5 |          521.4 |                    1.6 |     0.697 |   0.106 |         0.989 |
| cic17     | lgbm_flow   | Web Attack - Brute Force |       5 |          102   |                    1.2 |     0.299 |   0.137 |         0.872 |
| cic17     | lgbm_flow   | Web Attack - XSS         |       5 |           65.2 |                    1   |     0.214 |   0.048 |         0.904 |
| cic17     | tcn         | Bot                      |       5 |          225.6 |                    3   |     0.01  |   0.003 |         0.124 |
| cic17     | tcn         | DDoS                     |       5 |        14268   |                    1   |     0.847 |   0.028 |         0.997 |
| cic17     | tcn         | DoS Hulk                 |       5 |        24025   |                    1.8 |     0.901 |   0.012 |         0.993 |
| cic17     | tcn         | DoS Slowhttptest         |       5 |          507.2 |                    1   |     0.155 |   0.054 |         0.915 |
| cic17     | tcn         | DoS slowloris            |       5 |          722   |                    1.8 |     0.21  |   0.103 |         0.931 |
| cic17     | tcn         | FTP-Patator              |       5 |          836.4 |                    1.8 |     0.234 |   0.06  |         0.956 |
| cic17     | tcn         | PortScan                 |       5 |        13349   |                    2.4 |     0.798 |   0.092 |         0.984 |
| cic17     | tcn         | SSH-Patator              |       5 |          521.4 |                    1.6 |     0.151 |   0.065 |         0.87  |
| cic17     | tcn         | Web Attack - Brute Force |       5 |          102   |                    1.2 |     0.013 |   0.008 |         0.331 |
| cic17     | tcn         | Web Attack - XSS         |       5 |           65.2 |                    1   |     0.011 |   0.004 |         0.45  |
| cic17     | transformer | Bot                      |       5 |          225.6 |                    3   |     0.029 |   0.009 |         0.321 |
| cic17     | transformer | DDoS                     |       5 |        14268   |                    1   |     0.856 |   0.033 |         0.998 |
| cic17     | transformer | DoS Hulk                 |       5 |        24025   |                    1.8 |     0.906 |   0.012 |         0.99  |
| cic17     | transformer | DoS Slowhttptest         |       5 |          507.2 |                    1   |     0.166 |   0.042 |         0.939 |
| cic17     | transformer | DoS slowloris            |       5 |          722   |                    1.8 |     0.223 |   0.08  |         0.967 |
| cic17     | transformer | FTP-Patator              |       5 |          836.4 |                    1.8 |     0.251 |   0.062 |         0.971 |
| cic17     | transformer | PortScan                 |       5 |        13349   |                    2.4 |     0.81  |   0.092 |         0.985 |
| cic17     | transformer | SSH-Patator              |       5 |          521.4 |                    1.6 |     0.171 |   0.07  |         0.93  |
| cic17     | transformer | Web Attack - Brute Force |       5 |          102   |                    1.2 |     0.024 |   0.015 |         0.56  |
| cic17     | transformer | Web Attack - XSS         |       5 |           65.2 |                    1   |     0.019 |   0.008 |         0.699 |
| cic17     | xgb_window  | Bot                      |       5 |          225.6 |                    3   |     0.193 |   0.062 |         0.47  |
| cic17     | xgb_window  | DDoS                     |       5 |        14268   |                    1   |     0.682 |   0.068 |         0.551 |
| cic17     | xgb_window  | DoS Hulk                 |       5 |        24025   |                    1.8 |     0.98  |   0.007 |         0.995 |
| cic17     | xgb_window  | DoS Slowhttptest         |       5 |          507.2 |                    1   |     0.512 |   0.117 |         0.9   |
| cic17     | xgb_window  | DoS slowloris            |       5 |          722   |                    1.8 |     0.597 |   0.197 |         0.936 |
| cic17     | xgb_window  | FTP-Patator              |       5 |          836.4 |                    1.8 |     0.662 |   0.032 |         0.985 |
| cic17     | xgb_window  | PortScan                 |       5 |        13349   |                    2.4 |     0.953 |   0.034 |         0.994 |
| cic17     | xgb_window  | SSH-Patator              |       5 |          521.4 |                    1.6 |     0.544 |   0.115 |         0.981 |
| cic17     | xgb_window  | Web Attack - Brute Force |       5 |          102   |                    1.2 |     0.161 |   0.08  |         0.744 |
| cic17     | xgb_window  | Web Attack - XSS         |       5 |           65.2 |                    1   |     0.119 |   0.051 |         0.835 |
| cic17c    | cnn_lstm    | Bot                      |       5 |           94.2 |                    1.6 |     0.048 |   0.036 |         0.338 |
| cic17c    | cnn_lstm    | DDoS                     |       5 |        15343.6 |                    1.2 |     0.953 |   0.011 |         0.993 |
| cic17c    | cnn_lstm    | DoS Hulk                 |       5 |        21383.8 |                    1.4 |     0.963 |   0.024 |         0.999 |
| cic17c    | cnn_lstm    | DoS Slowhttptest         |       5 |          218.2 |                    1   |     0.188 |   0.125 |         0.674 |
| cic17c    | cnn_lstm    | DoS slowloris            |       5 |          394.6 |                    1.2 |     0.338 |   0.103 |         0.905 |
| cic17c    | cnn_lstm    | FTP-Patator              |       5 |          617.2 |                    1.6 |     0.453 |   0.147 |         0.968 |
| cic17c    | cnn_lstm    | PortScan                 |       5 |        27746   |                    2.8 |     0.388 |   0.352 |         0.321 |
| cic17c    | cnn_lstm    | SSH-Patator              |       5 |          372.4 |                    1.6 |     0.354 |   0.166 |         0.972 |
| cic17c    | cnn_lstm    | Web Attack - Brute Force |       5 |           14.6 |                    1   |     0.012 |   0.006 |         0.528 |
| cic17c    | lgbm_flow   | Bot                      |       5 |           94.2 |                    1.6 |     0.15  |   0.082 |         0.982 |
| cic17c    | lgbm_flow   | DDoS                     |       5 |        15343.6 |                    1.2 |     0.577 |   0.244 |         0.481 |
| cic17c    | lgbm_flow   | DoS Hulk                 |       5 |        21383.8 |                    1.4 |     0.967 |   0.021 |         1     |
| cic17c    | lgbm_flow   | DoS Slowhttptest         |       5 |          218.2 |                    1   |     0.194 |   0.164 |         0.636 |
| cic17c    | lgbm_flow   | DoS slowloris            |       5 |          394.6 |                    1.2 |     0.395 |   0.195 |         0.964 |
| cic17c    | lgbm_flow   | FTP-Patator              |       5 |          617.2 |                    1.6 |     0.505 |   0.16  |         0.999 |
| cic17c    | lgbm_flow   | PortScan                 |       5 |        27746   |                    2.8 |     0.9   |   0.14  |         0.882 |
| cic17c    | lgbm_flow   | SSH-Patator              |       5 |          372.4 |                    1.6 |     0.392 |   0.199 |         0.997 |
| cic17c    | lgbm_flow   | Web Attack - Brute Force |       5 |           14.6 |                    1   |     0.026 |   0.017 |         0.868 |
| cic17c    | tcn         | Bot                      |       5 |           94.2 |                    1.6 |     0.051 |   0.048 |         0.335 |
| cic17c    | tcn         | DDoS                     |       5 |        15343.6 |                    1.2 |     0.959 |   0.028 |         0.998 |
| cic17c    | tcn         | DoS Hulk                 |       5 |        21383.8 |                    1.4 |     0.966 |   0.029 |         0.999 |
| cic17c    | tcn         | DoS Slowhttptest         |       5 |          218.2 |                    1   |     0.228 |   0.203 |         0.671 |
| cic17c    | tcn         | DoS slowloris            |       5 |          394.6 |                    1.2 |     0.396 |   0.206 |         0.901 |
| cic17c    | tcn         | FTP-Patator              |       5 |          617.2 |                    1.6 |     0.513 |   0.107 |         0.993 |
| cic17c    | tcn         | PortScan                 |       5 |        27746   |                    2.8 |     0.3   |   0.373 |         0.261 |
| cic17c    | tcn         | SSH-Patator              |       5 |          372.4 |                    1.6 |     0.399 |   0.179 |         0.98  |
| cic17c    | tcn         | Web Attack - Brute Force |       5 |           14.6 |                    1   |     0.02  |   0.014 |         0.653 |
| cic17c    | transformer | Bot                      |       5 |           94.2 |                    1.6 |     0.122 |   0.106 |         0.75  |
| cic17c    | transformer | DDoS                     |       5 |        15343.6 |                    1.2 |     0.96  |   0.033 |         0.996 |
| cic17c    | transformer | DoS Hulk                 |       5 |        21383.8 |                    1.4 |     0.973 |   0.017 |         1     |
| cic17c    | transformer | DoS Slowhttptest         |       5 |          218.2 |                    1   |     0.267 |   0.158 |         0.827 |
| cic17c    | transformer | DoS slowloris            |       5 |          394.6 |                    1.2 |     0.406 |   0.154 |         0.896 |
| cic17c    | transformer | FTP-Patator              |       5 |          617.2 |                    1.6 |     0.539 |   0.212 |         0.988 |
| cic17c    | transformer | PortScan                 |       5 |        27746   |                    2.8 |     0.317 |   0.357 |         0.265 |
| cic17c    | transformer | SSH-Patator              |       5 |          372.4 |                    1.6 |     0.429 |   0.196 |         0.98  |
| cic17c    | transformer | Web Attack - Brute Force |       5 |           14.6 |                    1   |     0.017 |   0.013 |         0.586 |
| cic17c    | xgb_window  | Bot                      |       5 |           94.2 |                    1.6 |     0.638 |   0.24  |         0.983 |
| cic17c    | xgb_window  | DDoS                     |       5 |        15343.6 |                    1.2 |     0.992 |   0.008 |         0.996 |
| cic17c    | xgb_window  | DoS Hulk                 |       5 |        21383.8 |                    1.4 |     0.996 |   0.005 |         1     |
| cic17c    | xgb_window  | DoS Slowhttptest         |       5 |          218.2 |                    1   |     0.682 |   0.259 |         0.823 |
| cic17c    | xgb_window  | DoS slowloris            |       5 |          394.6 |                    1.2 |     0.829 |   0.134 |         0.948 |
| cic17c    | xgb_window  | FTP-Patator              |       5 |          617.2 |                    1.6 |     0.875 |   0.176 |         0.999 |
| cic17c    | xgb_window  | PortScan                 |       5 |        27746   |                    2.8 |     0.995 |   0.004 |         0.995 |
| cic17c    | xgb_window  | SSH-Patator              |       5 |          372.4 |                    1.6 |     0.826 |   0.195 |         0.993 |
| cic17c    | xgb_window  | Web Attack - Brute Force |       5 |           14.6 |                    1   |     0.266 |   0.176 |         0.883 |
| unsw      | cnn_lstm    | Analysis                 |       5 |          304.4 |                   11.6 |     0.135 |   0.013 |         0.986 |
| unsw      | cnn_lstm    | Backdoor                 |       5 |          250.2 |                   13.6 |     0.115 |   0.014 |         0.998 |
| unsw      | cnn_lstm    | DoS                      |       5 |         1849.2 |                   14.4 |     0.488 |   0.029 |         0.998 |
| unsw      | cnn_lstm    | Exploits                 |       5 |         4963.4 |                   14.4 |     0.718 |   0.02  |         0.998 |
| unsw      | cnn_lstm    | Fuzzers                  |       5 |         2848.6 |                   14.4 |     0.591 |   0.02  |         0.991 |
| unsw      | cnn_lstm    | Generic                  |       5 |        25681.6 |                   14.2 |     0.929 |   0.012 |         1     |
| unsw      | cnn_lstm    | Reconnaissance           |       5 |         1657.4 |                   14.4 |     0.461 |   0.025 |         0.998 |
| unsw      | cnn_lstm    | Shellcode                |       5 |          181.2 |                   14.2 |     0.086 |   0.008 |         1     |
| unsw      | cnn_lstm    | Worms                    |       5 |           19.6 |                    9.6 |     0.01  |   0.001 |         1     |
| unsw      | lgbm_flow   | Analysis                 |       5 |          304.4 |                   11.6 |     0.171 |   0.017 |         0.824 |
| unsw      | lgbm_flow   | Backdoor                 |       5 |          250.2 |                   13.6 |     0.174 |   0.022 |         0.999 |
| unsw      | lgbm_flow   | DoS                      |       5 |         1849.2 |                   14.4 |     0.607 |   0.033 |         0.998 |
| unsw      | lgbm_flow   | Exploits                 |       5 |         4963.4 |                   14.4 |     0.803 |   0.022 |         0.995 |
| unsw      | lgbm_flow   | Fuzzers                  |       5 |         2848.6 |                   14.4 |     0.631 |   0.024 |         0.848 |
| unsw      | lgbm_flow   | Generic                  |       5 |        25681.6 |                   14.2 |     0.955 |   0.01  |         1     |
| unsw      | lgbm_flow   | Reconnaissance           |       5 |         1657.4 |                   14.4 |     0.582 |   0.034 |         0.999 |
| unsw      | lgbm_flow   | Shellcode                |       5 |          181.2 |                   14.2 |     0.133 |   0.018 |         1     |
| unsw      | lgbm_flow   | Worms                    |       5 |           19.6 |                    9.6 |     0.016 |   0.003 |         1     |
| unsw      | tcn         | Analysis                 |       5 |          304.4 |                   11.6 |     0.137 |   0.014 |         0.946 |
| unsw      | tcn         | Backdoor                 |       5 |          250.2 |                   13.6 |     0.122 |   0.01  |         0.998 |
| unsw      | tcn         | DoS                      |       5 |         1849.2 |                   14.4 |     0.503 |   0.024 |         0.993 |
| unsw      | tcn         | Exploits                 |       5 |         4963.4 |                   14.4 |     0.728 |   0.019 |         0.99  |
| unsw      | tcn         | Fuzzers                  |       5 |         2848.6 |                   14.4 |     0.603 |   0.028 |         0.981 |
| unsw      | tcn         | Generic                  |       5 |        25681.6 |                   14.2 |     0.933 |   0.012 |         1     |
| unsw      | tcn         | Reconnaissance           |       5 |         1657.4 |                   14.4 |     0.477 |   0.025 |         0.995 |

cic17 versus cic17c family windows (CNN-LSTM, mean over seeds):
| rung   | family                   |   mean_windows_cic17 |   mean_windows_cic17c |
|:-------|:-------------------------|---------------------:|----------------------:|
| R2     | Bot                      |                225.6 |                  94.2 |
| R2     | DDoS                     |              14268   |               15343.6 |
| R2     | DoS Hulk                 |              24025   |               21383.8 |
| R2     | DoS Slowhttptest         |                507.2 |                 218.2 |
| R2     | DoS slowloris            |                722   |                 394.6 |
| R2     | FTP-Patator              |                836.4 |                 617.2 |
| R2     | PortScan                 |              13349   |               27746   |
| R2     | SSH-Patator              |                521.4 |                 372.4 |
| R2     | Web Attack - Brute Force |                102   |                  14.6 |
| R2     | Web Attack - XSS         |                 65.2 |                 nan   |
| R0     | Bot                      |                208.6 |                 104   |
| R0     | DDoS                     |              13702.2 |               13693.6 |
| R0     | DoS Hulk                 |              24639.6 |               22668.4 |
| R0     | DoS Slowhttptest         |                591   |                 252.6 |
| R0     | DoS slowloris            |                620.4 |                 576.8 |
| R0     | FTP-Patator              |                851.8 |                 569   |
| R0     | PortScan                 |              16950.8 |               22860.2 |
| R0     | SSH-Patator              |                627.2 |                 430.2 |
| R0     | Web Attack - Brute Force |                159   |                  23.8 |
| R0     | Web Attack - XSS         |                 69.6 |                 nan   |
| R1_k1  | Bot                      |                208.8 |                  99.6 |
| R1_k1  | DDoS                     |              13661.2 |               13690.8 |
| R1_k1  | DoS Hulk                 |              24681.2 |               22659   |
| R1_k1  | DoS Slowhttptest         |                582.2 |                 251.6 |
| R1_k1  | DoS slowloris            |                626   |                 573.6 |
| R1_k1  | FTP-Patator              |                847.4 |                 584.2 |
| R1_k1  | PortScan                 |              16842   |               22875.8 |
| R1_k1  | SSH-Patator              |                635.2 |                 415.8 |
| R1_k1  | Web Attack - Brute Force |                158.4 |                  25.2 |
| R1_k1  | Web Attack - XSS         |                 70   |                 nan   |

Gap-sweep test mix (CNN-LSTM, per block size): mean prevalence and attack families by dataset and block size:
| dataset   |   block_s |   prevalence_mean |   prevalence_min |   prevalence_max |   families_mean |
|:----------|----------:|------------------:|-----------------:|-----------------:|----------------:|
| cic17     |        60 |            0.1169 |           0.1124 |           0.1233 |               5 |
| cic17     |       300 |            0.1273 |           0.1192 |           0.1347 |               5 |
| cic17     |       900 |            0.0756 |           0.0653 |           0.0893 |               5 |
| cic17     |      1800 |            0.0766 |           0.0724 |           0.0813 |               5 |
| cic17     |      3600 |            0.0888 |           0.0744 |           0.1049 |               5 |
| unsw      |        60 |            0.1272 |           0.1179 |           0.1334 |               8 |
| unsw      |       300 |            0.1295 |           0.1211 |           0.1362 |               8 |
| unsw      |       900 |            0.1274 |           0.1152 |           0.1411 |               8 |
| unsw      |      1800 |            0.1242 |           0.1201 |           0.1292 |               8 |
| unsw      |      3600 |            0.1352 |           0.1233 |           0.1524 |               8 |

## C4f. Accuracy per ladder cell (B4)
| dataset   | rung     | model     |   seeds |   accuracy_mean |   accuracy_sd |   macro_f1_mean |
|:----------|:---------|:----------|--------:|----------------:|--------------:|----------------:|
| cic17     | R0       | cnn_lstm  |       5 |          0.9869 |        0.001  |          0.9793 |
| cic17     | R0       | lgbm_flow |       5 |          0.999  |        0.0001 |          0.9984 |
| cic17     | R0g      | cnn_lstm  |       5 |          0.9871 |        0.0006 |          0.9796 |
| cic17     | R0g      | lgbm_flow |       5 |          0.999  |        0.0001 |          0.9984 |
| cic17     | R1_k1    | cnn_lstm  |       5 |          0.9872 |        0.0009 |          0.9799 |
| cic17     | R1_k1    | lgbm_flow |       5 |          0.999  |        0      |          0.9984 |
| cic17     | R1_k100  | cnn_lstm  |       5 |          0.9874 |        0.0008 |          0.98   |
| cic17     | R1_k100  | lgbm_flow |       5 |          0.999  |        0.0001 |          0.9984 |
| cic17     | R1_k1000 | cnn_lstm  |       5 |          0.9858 |        0.0036 |          0.9778 |
| cic17     | R1_k1000 | lgbm_flow |       5 |          0.9988 |        0.0005 |          0.9981 |
| cic17     | R1_k20   | cnn_lstm  |       5 |          0.987  |        0.0025 |          0.9795 |
| cic17     | R1_k20   | lgbm_flow |       5 |          0.9991 |        0.0001 |          0.9985 |
| cic17     | R1_k5    | cnn_lstm  |       5 |          0.9875 |        0.0007 |          0.9803 |
| cic17     | R1_k5    | lgbm_flow |       5 |          0.999  |        0.0001 |          0.9985 |
| cic17     | R2       | cnn_lstm  |       5 |          0.9759 |        0.0034 |          0.96   |
| cic17     | R2       | lgbm_flow |       5 |          0.9753 |        0.0014 |          0.9558 |
| cic17     | R3       | cnn_lstm  |       5 |          0.9016 |        0.032  |          0.8481 |
| cic17     | R3       | lgbm_flow |       5 |          0.7787 |        0.0227 |          0.5379 |
| cic17c    | R0       | cnn_lstm  |       5 |          0.9961 |        0.0005 |          0.994  |
| cic17c    | R0       | lgbm_flow |       5 |          0.9934 |        0.0001 |          0.99   |
| cic17c    | R0g      | cnn_lstm  |       5 |          0.9963 |        0.0006 |          0.9944 |
| cic17c    | R0g      | lgbm_flow |       5 |          0.9934 |        0.0001 |          0.99   |
| cic17c    | R1_k1    | cnn_lstm  |       5 |          0.9966 |        0.0003 |          0.9947 |
| cic17c    | R1_k1    | lgbm_flow |       5 |          0.9934 |        0.0002 |          0.9899 |
| cic17c    | R1_k100  | cnn_lstm  |       5 |          0.9967 |        0.0003 |          0.9949 |
| cic17c    | R1_k100  | lgbm_flow |       5 |          0.9935 |        0.0007 |          0.9899 |
| cic17c    | R1_k1000 | cnn_lstm  |       5 |          0.9958 |        0.0014 |          0.9934 |
| cic17c    | R1_k1000 | lgbm_flow |       5 |          0.9934 |        0.0013 |          0.9898 |
| cic17c    | R1_k20   | cnn_lstm  |       5 |          0.9965 |        0.0002 |          0.9946 |
| cic17c    | R1_k20   | lgbm_flow |       5 |          0.9935 |        0.0002 |          0.9902 |
| cic17c    | R1_k5    | cnn_lstm  |       5 |          0.9964 |        0.0003 |          0.9945 |
| cic17c    | R1_k5    | lgbm_flow |       5 |          0.9936 |        0.0003 |          0.9902 |
| cic17c    | R2       | cnn_lstm  |       5 |          0.9218 |        0.0426 |          0.871  |
| cic17c    | R2       | lgbm_flow |       5 |          0.9593 |        0.0276 |          0.9319 |
| cic17c    | R3       | cnn_lstm  |       5 |          0.8387 |        0.0064 |          0.7571 |
| cic17c    | R3       | lgbm_flow |       5 |          0.7785 |        0.0437 |          0.5955 |
| unsw      | R0       | cnn_lstm  |       5 |          0.9883 |        0.0003 |          0.9745 |
| unsw      | R0       | lgbm_flow |       5 |          0.9924 |        0.0002 |          0.9832 |
| unsw      | R0g      | cnn_lstm  |       5 |          0.9882 |        0.0004 |          0.9743 |
| unsw      | R0g      | lgbm_flow |       5 |          0.9924 |        0.0002 |          0.9832 |
| unsw      | R1_k1    | cnn_lstm  |       5 |          0.9887 |        0.0004 |          0.9753 |
| unsw      | R1_k1    | lgbm_flow |       5 |          0.9924 |        0.0001 |          0.9831 |
| unsw      | R1_k100  | cnn_lstm  |       5 |          0.9882 |        0.0008 |          0.9741 |
| unsw      | R1_k100  | lgbm_flow |       5 |          0.992  |        0.0004 |          0.9821 |
| unsw      | R1_k1000 | cnn_lstm  |       5 |          0.9888 |        0.0009 |          0.9761 |
| unsw      | R1_k1000 | lgbm_flow |       5 |          0.992  |        0.0005 |          0.9826 |
| unsw      | R1_k20   | cnn_lstm  |       5 |          0.9886 |        0.0008 |          0.9752 |
| unsw      | R1_k20   | lgbm_flow |       5 |          0.9922 |        0.0001 |          0.9825 |
| unsw      | R1_k5    | cnn_lstm  |       5 |          0.9875 |        0.0015 |          0.9728 |
| unsw      | R1_k5    | lgbm_flow |       5 |          0.9923 |        0      |          0.9829 |
| unsw      | R2       | cnn_lstm  |       5 |          0.9869 |        0.0015 |          0.9713 |
| unsw      | R2       | lgbm_flow |       5 |          0.9903 |        0.0011 |          0.9783 |
| unsw      | R3       | cnn_lstm  |       5 |          0.9302 |        0.0166 |          0.8716 |
| unsw      | R3       | lgbm_flow |       5 |          0.988  |        0.0002 |          0.9737 |

## GATE_CHANGELOG entry (disclosed post-look note)
GATE_CHANGELOG (P17, disclosed post-look note, 20 Nov 2026): Analyses C4a-C4f (per-family recall of the flow-level SMOTE arm against SMOTE off with a lost-family diagnosis; seed-level contrasts inside the R1 family and an R1-only dose-response fit; prevalence-standardised metrics with the C3 variance decomposition recomputed; a collapse check of every LightGBM file; cic17c coverage and block occupancy; accuracy per ladder cell) were specified AFTER the FULL_PAPER_RUN p17-v2.4 results (job_123, RESULTS_AUDIT of 18 Nov 2026), the remedial C1-C3 results (job_135) and a simulated review round were seen. They read only the saved FULL predictions (no retraining, no raw data). They are EXPLORATORY: no pre-declared hypothesis, gate, margin, seed or verdict was changed, and no multiplicity adjustment is applied. Source of the numbers: p17-remedial-C4-v1.0, tables in project_outputs/remedial_C4/tables/.

## Required outputs

- tables/c4a_family_recall_by_seed.csv: present
- tables/c4a_family_recall_paired.csv: present
- tables/c4a_lost_family_summary.csv: present
- tables/c4b_seed_contrasts.csv: present
- tables/c4b_h1_fit_variants.csv: present
- tables/c4c_cell_metrics.csv: present
- tables/c4c_variance_standardised.csv: present
- tables/c4c_rank_standardised.csv: present
- tables/c4d_lgbm_collapse_by_file.csv: present
- tables/c4d_lgbm_collapse_summary.csv: present
- tables/c4e_block_occupancy_all_files.csv: present
- tables/c4e_block_occupancy_summary.csv: present
- tables/c4e_family_by_file.csv: present
- tables/c4e_r2_model_by_family.csv: present
- tables/c4e_cic17_vs_cic17c_family_windows.csv: present
- tables/c4e_gap_sweep_test_mix.csv: present
- tables/c4f_accuracy.csv: present
- figures/c4a_family_recall.png: present
- GATE_CHANGELOG_ENTRY_C4.md: present
- checkpoints/CACHE_p17-remedial-C4-v1.0.DONE: present

missing outputs: none
