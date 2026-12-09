# CONTROLS_RUN_SUMMARY_C5_CIC17 (p17-v2.5-controls)
Run Sat Nov 21 05:48:28 2026 | mode CONTROLS_C5_CIC17 | LOCAL_DUMMY=False
**EXPLORATORY, post-look; descriptive means only. The comparison with the saved FULL arms is made by job_180 (P17_remedial_C6_v1.0.py).**

Experiments expected 112, completed 112, missing 0

| dataset   | rung   | model     | smote        |   seeds |   macro_f1 |   attack_recall |    fpr |   n_train_used |   synth_window_frac |
|:----------|:-------|:----------|:-------------|--------:|-----------:|----------------:|-------:|---------------:|--------------------:|
| cic17     | R0     | cnn_lstm  | flow_ownrand |       5 |     0.6602 |          0.328  | 0.0348 |       200000   |              0.5941 |
| cic17     | R0     | cnn_lstm  | flow_seedpos |       5 |     0.6518 |          0.2854 | 0.0095 |       200000   |              0.3136 |
| cic17     | R0     | cnn_lstm  | off_slice    |       5 |     0.6127 |          0.2659 | 0.064  |       200000   |              0      |
| cic17     | R0     | cnn_lstm  | off_unw      |       5 |     0.9809 |          0.9779 | 0.0096 |       200000   |              0      |
| cic17     | R0     | cnn_lstm  | us_slice     |       5 |     0.6423 |          0.2911 | 0.0295 |       109742   |              0      |
| cic17     | R0     | lgbm_flow | flow_ownrand |       5 |     0.7579 |          0.4587 | 0.0016 |       200000   |              0.5941 |
| cic17     | R0     | lgbm_flow | flow_seedpos |       5 |     0.7745 |          0.4933 | 0.0014 |       200000   |              0.3136 |
| cic17     | R0     | lgbm_flow | off_slice    |       5 |     0.7073 |          0.3574 | 0.003  |       200000   |              0      |
| cic17     | R0     | lgbm_flow | off_unw      |       5 |     0.9985 |          0.9984 | 0.0008 |       200000   |              0      |
| cic17     | R0     | lgbm_flow | us_slice     |       5 |     0.7762 |          0.5027 | 0.0034 |       109742   |              0      |
| cic17     | R2     | cnn_lstm  | flow_full    |       5 |     0.9179 |          0.9876 | 0.0622 |       200000   |              0.9728 |
| cic17     | R2     | cnn_lstm  | flow_ownrand |       5 |     0.5563 |          0.2135 | 0.0602 |       200000   |              0.7998 |
| cic17     | R2     | cnn_lstm  | flow_repro   |       1 |     0.4513 |          0.0737 | 0.1663 |       200000   |              0.9997 |
| cic17     | R2     | cnn_lstm  | flow_seedpos |       5 |     0.5938 |          0.228  | 0.0106 |       200000   |              0.4104 |
| cic17     | R2     | cnn_lstm  | off_repro    |       1 |     0.9531 |          0.9881 | 0.031  |       200000   |              0      |
| cic17     | R2     | cnn_lstm  | off_slice    |       5 |     0.5547 |          0.2474 | 0.1149 |       200000   |              0      |
| cic17     | R2     | cnn_lstm  | off_unw      |       5 |     0.9704 |          0.9667 | 0.0143 |       200000   |              0      |
| cic17     | R2     | cnn_lstm  | us_slice     |       5 |     0.3672 |          0.7242 | 0.6002 |        41609.2 |              0      |
| cic17     | R2     | lgbm_flow | flow_full    |       5 |     0.9598 |          0.8868 | 0.0029 |       200000   |              0.9728 |
| cic17     | R2     | lgbm_flow | flow_ownrand |       5 |     0.5396 |          0.1276 | 0.0031 |       200000   |              0.7998 |
| cic17     | R2     | lgbm_flow | flow_seedpos |       5 |     0.5412 |          0.1294 | 0.0034 |       200000   |              0.4104 |
| cic17     | R2     | lgbm_flow | off_slice    |       5 |     0.5558 |          0.1472 | 0.0031 |       200000   |              0      |
| cic17     | R2     | lgbm_flow | off_unw      |       5 |     0.9431 |          0.8285 | 0.0003 |       200000   |              0      |
| cic17     | R2     | lgbm_flow | us_slice     |       5 |     0.5287 |          0.1221 | 0.0223 |        41609.2 |              0      |

missing outputs: none