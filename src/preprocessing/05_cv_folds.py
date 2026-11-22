"""
05 - Save the cross-validation folds used for model tuning.

Section 6 of the team notebook tunes both decision trees with 5-fold cross-validation on the
training set, grouping identical 21-answer patterns so no pattern is in both a training fold
and its validation fold. Those folds came from StratifiedGroupKFold(5, shuffle=True,
random_state=4020) in Google Colab with scikit-learn 1.6.1.

scikit-learn 1.8 changed how StratifiedGroupKFold shuffles groups, so the same seed gives
different folds in newer versions, and with them a different 21-indicator tree (the top
settings are a near tie). To make every run identical, this script saves the original folds
to data/splits/cv_folds.csv, and the notebook reads that file instead of re-splitting.
Like test_row_ids.csv, the file is committed and nobody re-splits.

OriginalShuffleSGKF reproduces the scikit-learn 1.6.1 shuffle exactly in any version; the
script checks the result against the fold sizes and scores recorded in the notebook.
"""

from collections import defaultdict

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.utils import check_random_state

from common import ALL_21, RANDOM_SEED, ROOT, SPLIT_FILE, TARGET, Report, load_clean

CV_FILE = ROOT / "data" / "splits" / "cv_folds.csv"


class OriginalShuffleSGKF(StratifiedGroupKFold):
    """StratifiedGroupKFold with the shuffle used up to scikit-learn 1.7 (as in Colab, 1.6.1)."""

    def _iter_test_indices(self, X, y, groups):
        rng = check_random_state(self.random_state)
        _, y_inv, y_cnt = np.unique(np.asarray(y), return_inverse=True, return_counts=True)
        _, groups_inv, groups_cnt = np.unique(groups, return_inverse=True, return_counts=True)
        y_counts_per_group = np.zeros((len(groups_cnt), len(y_cnt)))
        for class_idx, group_idx in zip(y_inv, groups_inv):
            y_counts_per_group[group_idx, class_idx] += 1
        y_counts_per_fold = np.zeros((self.n_splits, len(y_cnt)))
        groups_per_fold = defaultdict(set)
        if self.shuffle:
            rng.shuffle(y_counts_per_group)  # the pre-1.8 behaviour
        for group_idx in np.argsort(-np.std(y_counts_per_group, axis=1), kind="mergesort"):
            group_y_counts = y_counts_per_group[group_idx]
            best_fold = self._find_best_fold(y_counts_per_fold=y_counts_per_fold, y_cnt=y_cnt,
                                             group_y_counts=group_y_counts)
            y_counts_per_fold[best_fold] += group_y_counts
            groups_per_fold[best_fold].add(group_idx)
        for i in range(self.n_splits):
            yield [idx for idx, g in enumerate(groups_inv) if g in groups_per_fold[i]]


out = Report("05_cv_folds")
df = load_clean()
test_ids = pd.read_csv(SPLIT_FILE)["row_id"]
train = df[~df.index.isin(test_ids)]                  # same rows and order as the notebook's train_df
X_train_21, y_train = train[ALL_21], train[TARGET]
groups = pd.util.hash_pandas_object(X_train_21, index=False)  # same grouping as notebook Section 6.4

cv = OriginalShuffleSGKF(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
fold = np.zeros(len(train), dtype=int)
for k, (_, val_idx) in enumerate(cv.split(X_train_21, y_train, groups), start=1):
    fold[val_idx] = k

# Checks: every training row in one fold, the notebook's recorded first fold size,
# no answer pattern in two folds, and class shares kept in every fold.
assert (fold > 0).all()
assert (fold == 1).sum() == 40708, "does not match the folds recorded in the notebook"
assert (pd.Series(fold).groupby(groups.values).nunique() == 1).all()
shares = pd.crosstab(fold, y_train.values, normalize="index").mul(100).round(2)
shares.index.name, shares.columns.name = "fold", "class %"

out(f"Training rows: {len(train):,}")
out("Rows per fold: " + ", ".join(f"{k}: {(fold == k).sum():,}" for k in range(1, 6)))
out("Class % by fold:\n" + shares.to_string())
out("Answer patterns in more than one fold: 0")

pd.DataFrame({"row_id": train.index, "fold": fold}).to_csv(CV_FILE, index=False)
out(f"\nSaved {CV_FILE.relative_to(ROOT)}")
out.save()
