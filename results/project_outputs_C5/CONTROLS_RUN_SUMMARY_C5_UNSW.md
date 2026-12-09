# CONTROLS_RUN_SUMMARY_C5_UNSW (p17-v2.5-controls)
Run Sat Nov 21 06:46:34 2026 | mode CONTROLS_C5_UNSW | LOCAL_DUMMY=False
**EXPLORATORY, post-look; descriptive means only. The comparison with the saved FULL arms is made by job_180 (P17_remedial_C6_v1.0.py).**

Experiments expected 110, completed 110, missing 0

| dataset   | rung   | model     | smote        |   seeds |   macro_f1 |   attack_recall |    fpr |   n_train_used |   synth_window_frac |
|:----------|:-------|:----------|:-------------|--------:|-----------:|----------------:|-------:|---------------:|--------------------:|
| unsw      | R0     | cnn_lstm  | flow_ownrand |       5 |     0.9727 |          0.9945 | 0.0136 |         200000 |              0.952  |
| unsw      | R0     | cnn_lstm  | flow_seedpos |       5 |     0.976  |          0.9718 | 0.0082 |         200000 |              0.7095 |
| unsw      | R0     | cnn_lstm  | off_slice    |       5 |     0.9752 |          0.9885 | 0.0113 |         200000 |              0      |
| unsw      | R0     | cnn_lstm  | off_unw      |       5 |     0.9752 |          0.9503 | 0.0053 |         200000 |              0      |
| unsw      | R0     | cnn_lstm  | us_slice     |       5 |     0.9741 |          0.9967 | 0.0132 |         112969 |              0      |
| unsw      | R0     | lgbm_flow | flow_ownrand |       5 |     0.9824 |          0.9838 | 0.0067 |         200000 |              0.952  |
| unsw      | R0     | lgbm_flow | flow_seedpos |       5 |     0.9824 |          0.9843 | 0.0068 |         200000 |              0.7095 |
| unsw      | R0     | lgbm_flow | off_slice    |       5 |     0.9825 |          0.9834 | 0.0066 |         200000 |              0      |
| unsw      | R0     | lgbm_flow | off_unw      |       5 |     0.9855 |          0.9723 | 0.0033 |         200000 |              0      |
| unsw      | R0     | lgbm_flow | us_slice     |       5 |     0.979  |          0.9923 | 0.0098 |         112969 |              0      |
| unsw      | R2     | cnn_lstm  | flow_full    |       5 |     0.9705 |          0.9987 | 0.0153 |         200000 |              0.992  |
| unsw      | R2     | cnn_lstm  | flow_ownrand |       5 |     0.9701 |          0.9933 | 0.0147 |         200000 |              0.9019 |
| unsw      | R2     | cnn_lstm  | flow_seedpos |       5 |     0.974  |          0.9846 | 0.0112 |         200000 |              0.6475 |
| unsw      | R2     | cnn_lstm  | off_slice    |       5 |     0.9719 |          0.9906 | 0.0134 |         200000 |              0      |
| unsw      | R2     | cnn_lstm  | off_unw      |       5 |     0.9774 |          0.9717 | 0.0074 |         200000 |              0      |
| unsw      | R2     | cnn_lstm  | us_slice     |       5 |     0.9699 |          0.9962 | 0.0153 |         123428 |              0      |
| unsw      | R2     | lgbm_flow | flow_full    |       5 |     0.9775 |          0.9889 | 0.01   |         200000 |              0.992  |
| unsw      | R2     | lgbm_flow | flow_ownrand |       5 |     0.9768 |          0.9832 | 0.0095 |         200000 |              0.9019 |
| unsw      | R2     | lgbm_flow | flow_seedpos |       5 |     0.977  |          0.9832 | 0.0095 |         200000 |              0.6475 |
| unsw      | R2     | lgbm_flow | off_slice    |       5 |     0.9777 |          0.9814 | 0.0088 |         200000 |              0      |
| unsw      | R2     | lgbm_flow | off_unw      |       5 |     0.982  |          0.9687 | 0.0045 |         200000 |              0      |
| unsw      | R2     | lgbm_flow | us_slice     |       5 |     0.9742 |          0.9897 | 0.012  |         123428 |              0      |

missing outputs: none