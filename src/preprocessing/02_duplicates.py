"""
02 - Investigate repeated records.

The proposal flags 23,899 repeated rows. This script works out:
  * how many rows repeat and how big the repeat groups are
  * which classes the copies come from and how deduplicating would change the class mix
  * what kind of respondents the copies are
  * "conflicting" patterns: same 21 answers but different labels, and the accuracy
    ceiling they put on any model

Decision: keep all rows, and give each distinct 21-answer pattern a group_id so that
04_split.py keeps every pattern inside one partition (the proposal's
"keep identical records within one partition").
"""

import pandas as pd

from common import ALL_21, CLASS_NAMES, TARGET, Report, add_group_ids, load_clean

out = Report("02_duplicates")
df = add_group_ids(load_clean())

# How many repeats
copies = df.duplicated(keep="first")            # same on all 22 columns
in_any_group = df.duplicated(keep=False)
sizes = df.groupby(df.columns.drop("group_id").tolist()).size()
out(f"Rows: {len(df):,}")
out(f"Extra copies (duplicated, keep='first'): {copies.sum():,} ({copies.mean():.2%})")
out(f"Rows involved in any repeat group: {in_any_group.sum():,}")
out(f"Rows left if deduplicated: {(~copies).sum():,}")
out(f"Largest identical group: {sizes.max()} rows; groups with >= 10 rows: {(sizes >= 10).sum()}")

# By class
by_class = pd.DataFrame({
    "rows": df[TARGET].value_counts().sort_index(),
    "extra_copies": df.loc[copies, TARGET].value_counts().reindex([0, 1, 2], fill_value=0),
})
by_class["pct_of_class"] = (by_class.extra_copies / by_class.rows * 100).round(2)
by_class["class_pct_now"] = (by_class.rows / len(df) * 100).round(2)
by_class["class_pct_if_dedup"] = (df.loc[~copies, TARGET].value_counts(normalize=True)
                                  .sort_index() * 100).round(2)
out("\nCopies by class:\n" + by_class.rename(index=CLASS_NAMES).to_string())

# Who the copies are
profile = pd.DataFrame({"all_rows": df[ALL_21].mean(), "copies": df.loc[copies, ALL_21].mean()})
profile["difference"] = profile.copies - profile.all_rows
out("\nMean of each predictor, copies vs all rows (sorted by difference):")
out(profile.sort_values("difference").round(2).to_string())

# Conflicting patterns
counts = df.groupby(["group_id", TARGET]).size().unstack(fill_value=0)
conflicting = (counts > 0).sum(axis=1) > 1
majority = counts.idxmax(axis=1)
out(f"\nDistinct 21-answer patterns: {len(counts):,}")
out(f"Conflicting patterns (same answers, different labels): {conflicting.sum():,} "
    f"covering {counts[conflicting].sum().sum():,} rows")
ceiling = pd.DataFrame({
    "rows": counts.sum(),
    "in_conflicting_pattern": counts[conflicting].sum(),
    "lost_to_majority_label": [counts.loc[majority != k, k].sum() for k in counts.columns],
})
ceiling["pct_of_class_lost"] = (ceiling.lost_to_majority_label / ceiling.rows * 100).round(2)
out("Rows even a perfect model must get wrong (it can only predict each pattern's "
    "most common label):\n" + ceiling.rename(index=CLASS_NAMES).to_string())
out(f"Maximum achievable accuracy: {counts.max(axis=1).sum() / len(df):.4f}")

out("\nDecision: keep all rows; group identical 21-answer patterns (group_id) so 04_split.py "
    "never puts the same pattern in both train and test.")
out.save()
