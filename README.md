# Window overlap, resampling placement and label rules in windowed flow-based intrusion detection

Code and result tables for the manuscript "Window Overlap Resampling Placement and Label Rules in Windowed
Flow Based Intrusion Detection with Equivalence Tested Null Results".

The study audits the evaluation protocol of a windowed CNN-LSTM intrusion detector on CIC-IDS2017, its
corrected-label release and UNSW-NB15, with five seeds and a pre-declared equivalence margin of 0.02 macro-F1.

## What is here

| Folder or file | Content |
|---|---|
| `src/` | The scripts that produced the results (hashes in `RELEASE_NOTES.md`) |
| `notebooks/P17_replication.ipynb` | One Colab notebook that runs every stage in order |
| `results/` | The saved result tables and audit files behind the tables and figures of the paper |
| `requirements.txt` | Python packages (pinned to the run where a lock file was saved) |

Prediction files (about 3.5 GB), trained models and the datasets are not included.

## Run order

| # | Stage | Script | Mode (`P17_MODE`) | Hardware |
|---|---|---|---|---|
| 1 | Main pipeline: data preparation, evaluation ladder, resampling arms, label rules, block sweep | `P17_pipeline.py` | the modes printed by the notebook | GPU (Tesla T4 in the paper) |
| 2 | Exploratory analyses C1 to C3 | `P17_remedial_C123.py` | `REMEDIAL_C123` | CPU |
| 3 | Exploratory analysis C4 | `P17_remedial_C4_v1.0.py` | `REMEDIAL_C4` | CPU |
| 4 | Slice coverage C5 | `P17_pipeline_v2_5_controls.py` | `CONTROLS_C5_COVERAGE` | CPU |
| 5 | Control arms C5 | `P17_pipeline_v2_5_controls.py` | `CONTROLS_C5_CIC17`, `CONTROLS_C5_UNSW` | GPU |
| 6 | Scoring of the control arms C6 | `P17_remedial_C6_v1.0.py` | `REMEDIAL_C6` | CPU |

Stages 2, 3 and 6 read the saved prediction files of stages 1 and 5, so those stages must finish first.
The full run took about 8.3 hours on one Tesla T4. The control arms were estimated at 4 to 8 hours per dataset.

## How to run

1. Open `notebooks/P17_replication.ipynb` in Google Colab and choose a GPU runtime.
2. Set the repository address in the first code cell and run the cells in order.
3. The scripts expect the working folder `/content/drive/MyDrive/MI10_P17`. The notebook creates it and copies `src/` there.

The tables and figures of the paper can be regenerated from `results/` without retraining.
A bit-identical replication is not expected on other hardware; see the reproducibility section of the paper.

## Data

The datasets are public and are not redistributed here. Each is used under the terms stated on its source page.

- CIC-IDS2017, Canadian Institute for Cybersecurity: https://www.unb.ca/cic/datasets/ids-2017.html
  (copy used: https://huggingface.co/datasets/bencorn/CICIDS2017)
- CIC-IDS2017 corrected labels: https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html
- UNSW-NB15, UNSW Canberra: https://research.unsw.edu.au/projects/unsw-nb15-dataset

## Citation

Please cite the paper (details to be added on publication) and this repository (DOI to be added after the Zenodo release).

## Licence

Code: MIT (see `LICENSE`). The datasets keep their own terms.
