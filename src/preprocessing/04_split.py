"""
04 - Build the shared train/test split.

StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=4020); the first fold is the
test set, giving about 80/20. It:
  * keeps class proportions the same in train and test (stratified), and
  * keeps every group_id (identical 21-answer pattern, from 02) inside one partition.

Saves the test row_ids to data/splits/test_row_ids.csv. Everyone trains and tests on this
split; nobody re-splits. To load it:
    test_ids = pd.read_csv("data/splits/test_row_ids.csv")["row_id"]
    is_test = df.index.isin(test_ids)     # df = load_clean(), index = row position in raw CSV
    train_df, test_df = df[~is_test], df[is_test]
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from common import (CLASS_NAMES, FIVE, RANDOM_SEED, ROOT, SPLIT_FILE, TARGET, Report,
                    add_group_ids, load_clean)

out = Report("04_split")
df = add_group_ids(load_clean())

sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
_, test_idx = next(sgkf.split(df, df[TARGET], groups=df["group_id"]))
is_test = np.zeros(len(df), dtype=bool)
is_test[test_idx] = True
train, test = df[~is_test], df[is_test]

# Checks
shared = set(train.group_id) & set(test.group_id)
shares = pd.concat([df[TARGET].value_counts(normalize=True),
                    train[TARGET].value_counts(normalize=True),
                    test[TARGET].value_counts(normalize=True)],
                   axis=1, keys=["all", "train", "test"]).sort_index() * 100
drift = shares[["train", "test"]].sub(shares["all"], axis=0).abs().max().max()
assert not shared, f"{len(shared)} answer patterns are in both partitions"
assert drift < 0.5, f"class shares drift by {drift:.2f} percentage points"

out(f"StratifiedGroupKFold(n_splits=5, shuffle=True, random_state={RANDOM_SEED}), fold 1 = test")
out(f"Train: {len(train):,} rows ({len(train) / len(df):.2%})")
out(f"Test:  {len(test):,} rows ({len(test) / len(df):.2%})")
out("\nClass % by partition:\n" + shares.rename(index=CLASS_NAMES).round(2).to_string())
out(f"\nAnswer patterns in both train and test: {len(shared)}")

# Note for the report: overlap on the 5 indicators alone is expected, not leakage.
train_five = set(map(tuple, train[FIVE].drop_duplicates().to_numpy()))
seen = test[FIVE].apply(tuple, axis=1).isin(train_five).mean()
out(f"Distinct 5-indicator combinations in the whole file: {len(df[FIVE].drop_duplicates()):,}")
out(f"Test rows whose 5-indicator values also occur in train: {seen:.1%} "
    "(unavoidable with so few combinations; full 21-answer patterns never cross)")

SPLIT_FILE.parent.mkdir(parents=True, exist_ok=True)
pd.Series(test.index, name="row_id").to_csv(SPLIT_FILE, index=False)
out(f"\nSaved {SPLIT_FILE.relative_to(ROOT)} ({len(test):,} test row_ids)")
out.save()
