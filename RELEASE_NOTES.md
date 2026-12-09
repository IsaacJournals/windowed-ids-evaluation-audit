# Release notes

Built 2026-12-08 12:28 UTC from the executed scripts.

The files in src/ are the scripts that produced the results, with account details removed (e-mail addresses and Drive file ids).
No other line was changed, except the two constants in P17_pipeline_v2_5_controls.py that check the size and SHA-256 of the pipeline file;
they now refer to the release copy.

| File | Role | Executed SHA-256 | Release SHA-256 | E-mails removed | Drive ids removed |
|---|---|---|---|---|---|
| P17_pipeline.py | main pipeline p17-v2.4 (full run, block sweep) | 8f936be882d21a0696dacc821289f133e75892dfff20eaa032cd073f1d701677 | 421609524ff4ba0ffc0a8c9e42c4283514865220fab8432a41cbe82edbfaa7fb | 1 | 0 |
| P17_remedial_C123.py | exploratory analyses C1 to C3 (CPU, saved predictions) | fbffcbe3366e2a4e606c2463714b2bdbf028ec1ffbbb6f724ce151ab5e0b41fb | eefd7807408f73793ff757cd83ac0d43b060ad3fc9531da9199c310253facf9c | 1 | 0 |
| P17_remedial_C4_v1.0.py | exploratory analysis C4 (CPU, saved predictions) | 2be1465dbef0719427383be944c60a2390c3d7d94f218d96bcc88d39c501b6a5 | 2be1465dbef0719427383be944c60a2390c3d7d94f218d96bcc88d39c501b6a5 | 0 | 0 |
| P17_pipeline_v2_5_controls.py | entry file of the control arms C5 (wraps the pipeline) | bdc60d6fdcaeef26195b10ccc2c6e6d541a780bb801f5274461085448d713bb9 | 8cab81d0dadfc94b55ae77f24a4ddef99612204135c15b43d06a518d73879945 | 0 | 1 |
| P17_c5_body_v1.0.py | body of the control arms C5 | 2a27ff418f49125ed44580fe57751f7b63768b44f24958632e5c17beaac7d89c | 2a27ff418f49125ed44580fe57751f7b63768b44f24958632e5c17beaac7d89c | 0 | 0 |
| P17_remedial_C6_v1.0.py | scoring of the control arms C6 (CPU) | 20eb4525512c853f4bb659011d74c40b646c1bbb4ef0fb307c3efdcc20f0cd98 | 20eb4525512c853f4bb659011d74c40b646c1bbb4ef0fb307c3efdcc20f0cd98 | 0 | 0 |

Result files copied: 123 (tables, audits and configuration). Prediction files, models and data are not included.

- removed from results/project_outputs/GAPSWEEP_AUDIT.md: 1 e-mail, 0 Drive id
- removed from results/project_outputs/RESULTS_AUDIT.md: 1 e-mail, 0 Drive id
- removed from results/project_outputs/data_audit/DATA_PROVENANCE.md: 1 e-mail, 0 Drive id
- removed from results/project_outputs/remedial/REMEDIAL_AUDIT.md: 1 e-mail, 0 Drive id
- removed from results/project_outputs_GAPSWEEP2/GAPSWEEP_AUDIT.md: 1 e-mail, 0 Drive id
- removed from results/project_outputs_GAPSWEEP2/data_audit/DATA_PROVENANCE.md: 1 e-mail, 0 Drive id
- removed from results/project_outputs_C5/data_audit/DATA_PROVENANCE.md: 1 e-mail, 0 Drive id
- NOTE no environment lock file found; requirements.txt lists package names without versions
