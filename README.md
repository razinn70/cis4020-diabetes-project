# CIS4020 Course Project: Five vs 21 Health Indicators for Diabetes Status

University of Guelph, CIS*4020, Fall 2026. Group 23.

**Question.** How well can five health indicators classify three diabetes status categories (no diabetes, prediabetes, diabetes) compared with all 21 predictors in the CDC Diabetes Health Indicators data?

**Status:** data preparation and EDA done (see `docs/preprocessing_log.md`). The shared train/test split is fixed in `data/splits/test_row_ids.csv`. No models have been trained yet.

## Data
- File: `diabetes_012_health_indicators_BRFSS2015.csv` (253,680 rows × 22 columns: target `Diabetes_012` plus 21 predictors).
- Source: CDC Diabetes Health Indicators, UCI Machine Learning Repository #891, https://doi.org/10.24432/C53919. The three class file is distributed through the Kaggle dataset linked from that page: https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset
- Underlying survey: CDC Behavioral Risk Factor Surveillance System (BRFSS) 2015.
- Raw data is **not committed**. Download the Kaggle archive, unzip it, and place `diabetes_012_health_indicators_BRFSS2015.csv` in `data/raw/` (create the folder if it does not exist). The two binary files in the archive are not used.
- Expected SHA256: `a971809d0786d2d7d7f6070f83dfe8af9d860ea33a79e0e2701c8a49f78f9861`. The preprocessing scripts check it and stop if the file is different.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
or with conda: `conda env create -f environment.yml && conda activate cis4020-diabetes`

## Run the pipeline
Run everything from the repository root, in this order. None of the scripts change the raw CSV.

**1. Preprocessing** (`src/preprocessing/`). Each script prints its findings and saves them to `outputs/preprocessing/`.
```bash
python src/preprocessing/00_inspection.py      # proposal-stage checks (shape, classes, duplicates)
python src/preprocessing/01_validate.py        # codes, types and ranges vs the codebook
python src/preprocessing/02_duplicates.py      # repeated records and conflicting labels
python src/preprocessing/03_unusual_values.py  # extreme BMI values
python src/preprocessing/04_split.py           # shared 80/20 split -> data/splits/test_row_ids.csv
```

**2. EDA** (`src/eda/`, training set only). Figures go to `outputs/eda/figures/` and summaries to `outputs/eda/`.
```bash
python src/eda/01_class_counts.py              # class frequencies
python src/eda/02_five_indicators.py           # the five selected indicators by class
python src/eda/03_associations.py              # how all 21 indicators relate to the class
```

The split file is committed, so the models do not need `04_split.py` to be re-run. Running it again recreates the same test rows.

## Using the shared split
Every modelling notebook or script loads the data the same way and never re-splits:
```python
import sys
sys.path.insert(0, "src/preprocessing")        # from a notebook in notebooks/: "../src/preprocessing"
import pandas as pd
from common import load_clean, SPLIT_FILE, FIVE, ALL_21, TARGET

df = load_clean()                               # raw CSV, hash checked, cast to int
test_ids = pd.read_csv(SPLIT_FILE)["row_id"]
is_test = df.index.isin(test_ids)
train_df, test_df = df[~is_test], df[is_test]   # test_df stays locked until final evaluation

X_train_5, X_train_21, y_train = train_df[FIVE], train_df[ALL_21], train_df[TARGET]
```

## Layout
```
data/raw/                 the CSV goes here (git ignored)
data/splits/              test_row_ids.csv: the shared test set (committed)
src/preprocessing/        00_inspection to 04_split, plus common.py (codebook, paths, loading)
src/eda/                  01_class_counts to 03_associations, plus eda_common.py
notebooks/                01_Inspection.ipynb, Group_23_Team_Notebook.ipynb (shared Colab notebook)
outputs/preprocessing/    text reports from the preprocessing scripts
outputs/eda/              EDA summaries; figures in outputs/eda/figures/
docs/                     preprocessing_log.md (every cleaning decision and the EDA findings)
```

## Conventions
- Random seed: `4020` everywhere.
- One shared split: `data/splits/test_row_ids.csv`. Identical answer patterns are kept in one partition, and class shares match the full file.
- The test set is not used until final evaluation.
- All preprocessing, EDA and feature selection use training data only.

## AI use
Generative AI (Claude, Anthropic) was used to help write the inspection, preprocessing and EDA code, this README, the preprocessing log and planning documents. Every team member is responsible for understanding and verifying the code they submit. Details are in the proposal and final report disclosures.
