# CIS4020 Course Project: Five vs 21 Health Indicators for Diabetes Status

University of Guelph, CIS*4020, Fall 2026.

**Question.** How well can five health indicators classify three diabetes status categories (no diabetes, prediabetes, diabetes) compared with all 21 predictors in the CDC Diabetes Health Indicators data?

**Status:** proposal stage. Only data inspection has been run. No models have been trained yet.

## Data
- File: `diabetes_012_health_indicators_BRFSS2015.csv` (253,680 rows × 22 columns: target `Diabetes_012` plus 21 predictors).
- Source: CDC Diabetes Health Indicators, UCI Machine Learning Repository #891, https://doi.org/10.24432/C53919. The three class file is distributed through the Kaggle dataset linked from that page: https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset
- Underlying survey: CDC Behavioral Risk Factor Surveillance System (BRFSS) 2015.
- Raw data is **not committed**. Download the file and place it at `data/raw/diabetes_012_health_indicators_BRFSS2015.csv`.
- Expected SHA256: `a971809d0786d2d7d7f6070f83dfe8af9d860ea33a79e0e2701c8a49f78f9861`

## Setup
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
or with conda: `conda env create -f environment.yml && conda activate cis4020-diabetes`

## Reproduce the inspection
```bash
python src/inspect_data.py         # prints checks, writes outputs/inspection_report.txt
jupyter notebook notebooks/01_data_inspection.ipynb
```

## Layout
```
DO_AND_DONT.md            team rulebook, open decisions, known discrepancies
data/raw/                 the CSV goes here (git ignored)
notebooks/                01_data_inspection.ipynb, later EDA and modelling notebooks
src/inspect_data.py       read only data checks used in the proposal
outputs/                  generated reports and figures
docs/                     proposal draft text and notes
```

## Conventions
- Random seed: `4020` everywhere.
- Test set is created once and not used until final evaluation.
- All preprocessing and feature selection is fitted on training data only.

## AI use
Generative AI (Claude, Anthropic) was used to help write the inspection code, this README and planning documents. Every team member is responsible for understanding and verifying the code they submit. Details are in the proposal and final report disclosures.
