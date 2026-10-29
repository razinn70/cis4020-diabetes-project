"""
00 - Inspection

CIS4020 proposal: data inspection for the three-class CDC Diabetes Health Indicators file.
Moved from src/inspect_data.py into the preprocessing folder as step 00; the checks are
unchanged. Its figures are the ones quoted in the proposal.

What this script does (read only, it never changes the CSV):
  1. Loads diabetes_012_health_indicators_BRFSS2015.csv (or the "(1)" copy).
  2. Prints df.shape and df.head() for the proposal's "loaded sample".
  3. Lists the target and the 21 predictors.
  4. Counts each diabetes class (0, 1, 2) with percentages.
  5. Checks missing values, data types, whole-number values, and value ranges.
  6. Counts exact duplicate rows and breaks them down by class, so the team can
     decide what to do with them later (nothing is removed here).

Run from the repository root:
    python src/preprocessing/00_inspection.py
Output is printed and also saved to outputs/preprocessing/00_inspection.txt.
"""

from pathlib import Path
import sys

import pandas as pd

RANDOM_SEED = 4020  # not used for inspection; recorded so later notebooks share one seed

# ---------------------------------------------------------------- 1. Load the file
DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
CANDIDATES = [
    "diabetes_012_health_indicators_BRFSS2015.csv",
    "diabetes_012_health_indicators_BRFSS2015(1).csv",
]
path = next((DATA_DIR / name for name in CANDIDATES if (DATA_DIR / name).exists()), None)
if path is None:
    sys.exit(f"Put one of {CANDIDATES} in {DATA_DIR} (see README).")

df = pd.read_csv(path)

TARGET = "Diabetes_012"
assert TARGET in df.columns, "Wrong file: the three-class target column Diabetes_012 is missing."
PREDICTORS = [c for c in df.columns if c != TARGET]

# Meaning of each target value. Source: Kaggle dataset description (alexteboul) and the
# BRFSS 2015 codebook question DIABETE3 that the label was built from.
CLASS_NAMES = {0: "no diabetes (or only during pregnancy)", 1: "prediabetes", 2: "diabetes"}

# Expected coding of each predictor (BRFSS 2015 codebook / UCI variable table).
BINARY = ["HighBP", "HighChol", "CholCheck", "Smoker", "Stroke", "HeartDiseaseorAttack",
          "PhysActivity", "Fruits", "Veggies", "HvyAlcoholConsump", "AnyHealthcare",
          "NoDocbcCost", "DiffWalk", "Sex"]
ORDINAL = {"GenHlth": (1, 5),     # 1 excellent ... 5 poor
           "Age": (1, 13),        # 5-year bands: 1 = 18-24 ... 13 = 80+
           "Education": (1, 6),   # 1 never attended ... 6 college graduate
           "Income": (1, 8)}      # 1 < $10k ... 8 >= $75k
COUNT = {"MentHlth": (0, 30), "PhysHlth": (0, 30)}  # days in the past 30
CONTINUOUS = ["BMI"]

lines = []
def out(text=""):
    print(text)
    lines.append(str(text))

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)

out(f"File: {path.name}")
out(f"\n== df.shape ==\n{df.shape}")
out(f"\n== df.head() ==\n{df.head()}")

# ---------------------------------------------------------------- 2. Columns
out(f"\n== Target ==\n{TARGET}")
out(f"\n== Predictors ({len(PREDICTORS)}) ==\n{', '.join(PREDICTORS)}")
listed = set(BINARY) | set(ORDINAL) | set(COUNT) | set(CONTINUOUS)
out(f"Every predictor has a documented coding: {listed == set(PREDICTORS)}")

# ---------------------------------------------------------------- 3. Class balance
counts = df[TARGET].value_counts().sort_index()
table = pd.DataFrame({
    "meaning": [CLASS_NAMES.get(int(k), "UNEXPECTED") for k in counts.index],
    "count": counts.values,
    "percent": (counts / len(df) * 100).round(2).values,
}, index=counts.index.astype(int))
out(f"\n== Class counts ==\n{table}")

# ---------------------------------------------------------------- 4. Quality checks
out(f"\n== Missing values (total cells) ==\n{int(df.isna().sum().sum())}")
out(f"\n== Data types ==\n{df.dtypes.value_counts().to_string()}")
non_integer = {c: int((df[c] % 1 != 0).sum()) for c in df.columns}
out(f"Columns holding non-whole numbers: {[c for c, n in non_integer.items() if n] or 'none'}")

out("\n== Value ranges vs documented coding ==")
problems = []
for c in BINARY:
    vals = sorted(int(v) for v in df[c].unique())
    ok = set(vals) <= {0, 1}
    out(f"{c:22s} values={vals}  ok={ok}")
    problems += [] if ok else [c]
for c, (lo, hi) in {**ORDINAL, **COUNT}.items():
    mn, mx = df[c].min(), df[c].max()
    ok = mn >= lo and mx <= hi
    out(f"{c:22s} min={mn:g} max={mx:g} (expected {lo}-{hi})  levels={df[c].nunique()}  ok={ok}")
    problems += [] if ok else [c]
out(f"{'BMI':22s} min={df.BMI.min():g} max={df.BMI.max():g} "
    f"median={df.BMI.median():g}  levels={df.BMI.nunique()}")
out(f"Columns outside documented coding: {problems or 'none'}")

# BMI tail: plausible but extreme values the team must decide on (not removed here)
for cut in (60, 70, 80, 90):
    out(f"  rows with BMI >= {cut}: {(df.BMI >= cut).sum()}")

# ---------------------------------------------------------------- 5. Duplicates
dup_any = df.duplicated(keep=False)          # every row that has an identical twin
dup_extra = df.duplicated(keep="first")      # copies beyond the first occurrence
out("\n== Exact duplicate rows (all 22 columns) ==")
out(f"Rows that are repeated copies (keep='first'): {dup_extra.sum()} "
    f"({dup_extra.mean() * 100:.2f}% of rows)")
out(f"Rows involved in any duplicate group: {dup_any.sum()}")
out(f"Rows unique after dropping copies: {len(df) - dup_extra.sum()}")
by_class = pd.DataFrame({
    "copies": df[dup_extra].groupby(TARGET).size(),
    "class_rows": df.groupby(TARGET).size(),
})
by_class["pct_of_class"] = (by_class.copies / by_class.class_rows * 100).round(2)
by_class.index = by_class.index.astype(int)
out(f"Duplicate copies by class:\n{by_class}")
sizes = df.groupby(list(df.columns)).size()
out(f"Largest identical group: {sizes.max()} rows; groups with >= 10 rows: {(sizes >= 10).sum()}")
top = dict(zip(df.columns, (int(v) for v in sizes.idxmax())))
out(f"The most repeated response pattern ({sizes.max()} identical rows):\n{top}")
mean_age = pd.DataFrame({"duplicate copies": df[dup_extra].Age.mean(),
                         "all rows": df.Age.mean()}, index=["mean Age band"])
out(mean_age.round(2))

# Same predictors but different label: these rows cannot be separated by any model
pred_groups = df.groupby(PREDICTORS)[TARGET].nunique()
out(f"Predictor patterns that appear with more than one class label: {(pred_groups > 1).sum()}")

report = Path(__file__).resolve().parents[2] / "outputs" / "preprocessing" / "00_inspection.txt"
report.parent.mkdir(parents=True, exist_ok=True)
report.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"\nSaved {report}")
