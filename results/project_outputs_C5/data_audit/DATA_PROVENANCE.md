# DATA_PROVENANCE (Paper 17)
run Sat Nov 21 05:48:51 2026 | mode CONTROLS_C5_UNSW | account ACCOUNT_REMOVED | LOCAL_DUMMY=False

- **cic17** CICIDS-2017 (original CICFlowMeter labels): route HF mirror https://huggingface.co/datasets/bencorn/CICIDS2017/resolve/main/csvs/GeneratedLabelledFlows.zip (284 MB; UNB CIC original behind a form at https://www.unb.ca/cic/datasets/ids-2017.html); licence/citation: UNB CIC terms: free for research, cite Sharafaldin et al., ICISSP 2018
- **cic17c** CICIDS-2017 corrected (Engelen et al., IEEE SPW/WTMC 2021): route https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html (page parsed for CSV/ZIP links) or manual drop MI10_P17/manual/cic17c/; licence/citation: research use; cite Engelen, Rimmer & Joosen, IEEE SPW 2021
- **unsw** UNSW-NB15 (full CSV 1-4, 2,540,044 records, Stime timestamps): route Kaggle mrwellsdavid/unsw-nb15 (UNSW-NB15_1..4.csv) or UNSW SharePoint via https://research.unsw.edu.au/projects/unsw-nb15-dataset (manual drop MI10_P17/manual/unsw/); licence/citation: free for academic research; commercial use by agreement; cite Moustafa & Slay, MilCIS 2015

CERNET-2020 (base paper) is not public and is not used. NetFlow sets are not used in Paper 17 (cross-dataset work belongs to Paper 18).

| dataset | available | flows | features | days | attack_frac | families | t_monotone | route |
|---|---|---|---|---|---|---|---|---|
| cic17 | True | 2830743 | 78 | 5 | 0.1970 | 15 | True | HF mirror https://huggingface.co/datasets/bencorn/CICIDS2017/resolve/main/csvs/GeneratedLabelledFlows.zip (284 MB; UNB CIC original behind a form at https://www.unb.ca/cic/datasets/ids-2017.html) |
| cic17c | True | 2100814 | 77 | 5 | 0.2066 | 15 | True | https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html (page parsed for CSV/ZIP links) or manual drop MI10_P17/manual/cic17c/ |
| unsw | True | 2540047 | 42 | 3 | 0.1265 | 10 | True | Kaggle mrwellsdavid/unsw-nb15 (UNSW-NB15_1..4.csv) or UNSW SharePoint via https://research.unsw.edu.au/projects/unsw-nb15-dataset (manual drop MI10_P17/manual/unsw/) |