"""
03 - Check unusual values.

Every column except BMI is a bounded code already checked in 01, so BMI is the only column
that can hold implausible values. This script describes the BMI tail by class.

Decision: keep BMI as recorded. A decision tree splits on thresholds, so a BMI of 98 lands
in the same branch as any other value above the top split and cannot pull the fit. Any cap
would be an arbitrary cut on a small share of rows. If the team does decide to cap later,
the cut-off must be chosen from the training set only (after 04_split.py).
"""

import pandas as pd

from common import CLASS_NAMES, TARGET, Report, load_clean

out = Report("03_unusual_values")
df = load_clean()

out("BMI summary:")
out(df.BMI.describe().round(2).to_string())

out("\nRows at or above each BMI threshold, by class:")
tail = pd.DataFrame({f">= {c}": df.loc[df.BMI >= c, TARGET].value_counts()
                     .reindex([0, 1, 2], fill_value=0) for c in (50, 60, 70, 80, 90)})
tail = tail.rename(index=CLASS_NAMES)
tail.loc["total"] = tail.sum()
out(tail.to_string())
out("% of all rows: " + "  ".join(f"{k} {v / len(df):.2%}" for k, v in tail.loc["total"].items()))

out("\nMedian BMI by class:")
out(df.groupby(TARGET).BMI.median().rename(index=CLASS_NAMES).to_string())

out("\nDecision: keep BMI as recorded (no capping or removal).")
out.save()
