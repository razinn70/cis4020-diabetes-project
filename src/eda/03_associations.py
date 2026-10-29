"""
03 - How each of the 21 indicators relates to diabetes status (training set).

  * Mutual information between each indicator and Diabetes_012: how much knowing that one
    answer reduces uncertainty about the class. Works for binary, ordinal and numeric
    columns alike and does not assume a straight-line relationship. Every column here is
    discrete, so it is computed exactly from counts.
  * Spearman correlations among all 21 indicators: which ones carry overlapping information.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import mutual_info_score

from eda_common import ALL_21, FIVE, TARGET, Report, load_train, save_fig

out = Report("03_associations")
train = load_train()
y = train[TARGET]

# ---------------------------------------------------------------- mutual information
mi = pd.Series({c: mutual_info_score(y, train[c]) for c in ALL_21}).sort_values(ascending=False)
ranking = mi.to_frame("mutual_info").assign(rank=range(1, 22), selected=mi.index.isin(FIVE))
out("Mutual information with Diabetes_012 (nats), highest first:")
out(ranking.round(4).to_string())
out(f"\nRanks of the five selected indicators: "
    + ", ".join(f"{c} {int(ranking.loc[c, 'rank'])}" for c in FIVE))

mi_asc = mi.sort_values()
fig, ax = plt.subplots(figsize=(7, 5.4))
ax.barh(mi_asc.index, mi_asc.values, height=0.7,
        color=["#2a78d6" if c in FIVE else "#b9b8b2" for c in mi_asc.index])
for i, v in enumerate(mi_asc.values):
    ax.text(v + mi.max() * 0.01, i, f"{v:.3f}", va="center", fontsize=8, color="#52514e")
ax.grid(axis="y", visible=False)
ax.set_xlabel("mutual information with Diabetes_012 (nats)")
ax.text(0.98, 0.04, "blue = one of the five selected indicators", transform=ax.transAxes,
        ha="right", color="#2a78d6", fontsize=9)
ax.set_title(f"{mi.index[0]} is the strongest single indicator; "
             "selected five shown in blue")
save_fig(fig, "05_mutual_information")

# ---------------------------------------------------------------- correlations among indicators
corr = train[ALL_21 + [TARGET]].corr(method="spearman")
pairs = (corr.loc[ALL_21, ALL_21]
         .where(np.triu(np.ones((21, 21), bool), 1)).stack()
         .sort_values(key=abs, ascending=False))
out("\nStrongest Spearman correlations between indicators:")
out(pairs.head(10).round(3).to_string())
out("\nSpearman correlation of each indicator with Diabetes_012:")
out(corr[TARGET].drop(TARGET).sort_values(key=abs, ascending=False).round(3).to_string())

fig, ax = plt.subplots(figsize=(8.4, 7.2))
lower = corr.where(np.tril(np.ones(corr.shape, bool), -1))  # hide diagonal and upper half
im = ax.imshow(lower, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr)), corr.columns, rotation=90, fontsize=8)
ax.set_yticks(range(len(corr)), corr.columns, fontsize=8)
ax.grid(False)
fig.colorbar(im, ax=ax, shrink=0.7, label="Spearman correlation")
ax.set_title("Correlations among the 21 indicators and the class; most pairs are weak")
save_fig(fig, "06_spearman_heatmap")

out.save()
