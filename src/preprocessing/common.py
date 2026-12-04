"""
Shared settings and helpers for the preprocessing scripts (00-05) and the EDA scripts.

Run the numbered scripts from the repository root, in order:
    python src/preprocessing/00_inspection.py
    python src/preprocessing/01_validate.py
    python src/preprocessing/02_duplicates.py
    python src/preprocessing/03_unusual_values.py
    python src/preprocessing/04_split.py
    python src/preprocessing/05_cv_folds.py

None of them change the raw CSV. Each one prints its findings and saves them to
outputs/preprocessing/. Only 04 and 05 write data: data/splits/test_row_ids.csv
and data/splits/cv_folds.csv.
"""

import hashlib
import sys
from pathlib import Path

import pandas as pd

RANDOM_SEED = 4020

ROOT = Path(__file__).resolve().parents[2]
RAW_FILE = ROOT / "data" / "raw" / "diabetes_012_health_indicators_BRFSS2015.csv"
EXPECTED_SHA256 = "a971809d0786d2d7d7f6070f83dfe8af9d860ea33a79e0e2701c8a49f78f9861"
REPORT_DIR = ROOT / "outputs" / "preprocessing"
SPLIT_FILE = ROOT / "data" / "splits" / "test_row_ids.csv"

TARGET = "Diabetes_012"
CLASS_NAMES = {0: "no diabetes", 1: "prediabetes", 2: "diabetes"}

# Documented coding of each predictor (BRFSS 2015 codebook / UCI #891 variable table).
BINARY = ["HighBP", "HighChol", "CholCheck", "Smoker", "Stroke", "HeartDiseaseorAttack",
          "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump", "AnyHealthcare",
          "NoDocbcCost", "DiffWalk", "Sex"]
ORDINAL = {"GenHlth": (1, 5),     # 1 excellent ... 5 poor
           "Age": (1, 13),        # 5-year bands: 1 = 18-24 ... 13 = 80+
           "Education": (1, 6),   # 1 never attended ... 6 college graduate
           "Income": (1, 8)}      # 1 < $10k ... 8 >= $75k
COUNT = {"MentHlth": (0, 30), "PhysHlth": (0, 30)}  # days in the past 30
NUMERIC = ["BMI"]

ALL_21 = ["HighBP", "HighChol", "CholCheck", "BMI", "Smoker", "Stroke", "HeartDiseaseorAttack",
          "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump", "AnyHealthcare",
          "NoDocbcCost", "GenHlth", "MentHlth", "PhysHlth", "DiffWalk", "Sex", "Age",
          "Education", "Income"]
FIVE = ["Age", "BMI", "HighBP", "HighChol", "PhysActivity"]  # fixed by the proposal


def load_raw() -> pd.DataFrame:
    """Read the raw CSV exactly as downloaded, after checking it is the expected file.
    The index (row_id) is the 0-based row position in the file, used as a stable key."""
    if not RAW_FILE.exists():
        sys.exit(f"Missing {RAW_FILE}. See the README for the download link.")
    h = hashlib.sha256(RAW_FILE.read_bytes()).hexdigest()
    if h != EXPECTED_SHA256:
        sys.exit(f"{RAW_FILE.name} has SHA256 {h}, expected {EXPECTED_SHA256}.")
    df = pd.read_csv(RAW_FILE)
    df.index.name = "row_id"
    return df


def load_clean() -> pd.DataFrame:
    """Raw data plus the one cleaning step decided in 01: whole-number floats -> int64."""
    return load_raw().astype("int64")


def add_group_ids(df: pd.DataFrame) -> pd.DataFrame:
    """group_id = identical answers on all 21 predictors (decided in 02).
    Rows sharing a group_id always go to the same partition in 04."""
    out = df.copy()
    out["group_id"] = out.groupby(ALL_21, sort=False).ngroup()
    return out


class Report:
    """Print lines and also save them to outputs/preprocessing/<name>.txt."""

    def __init__(self, name: str):
        self.path = REPORT_DIR / f"{name}.txt"
        self.lines = []

    def __call__(self, text=""):
        print(text)
        self.lines.append(str(text))

    def save(self):
        REPORT_DIR.mkdir(parents=True, exist_ok=True)
        self.path.write_text("\n".join(self.lines) + "\n", encoding="utf-8")
        print(f"\nSaved {self.path.relative_to(ROOT)}")


pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
