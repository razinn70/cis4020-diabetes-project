"""
02 - The five selected indicators by class (training set).

  * HighBP, HighChol, PhysActivity: % answering yes in each class
  * Age: share of each age band with prediabetes / diabetes
  * BMI: distribution and summary by class
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from eda_common import (AGE_LABELS, CLASS_NAMES, COLORS, TARGET, Report, load_train,
                        save_fig)

out = Report("02_five_indicators")
train = load_train()
y = train[TARGET]

# ---------------------------------------------------------------- binary indicators
binary = ["HighBP", "HighChol", "PhysActivity"]
rates = train.groupby(TARGET)[binary].mean().mul(100)
out("% answering yes, by class:")
out(rates.rename(index=CLASS_NAMES).round(1).to_string())

fig, ax = plt.subplots(figsize=(7, 3.2))
x, w = np.arange(len(binary)), 0.26
for i, k in enumerate(rates.index):
    bars = ax.bar(x + (i - 1) * w, rates.loc[k], width=w - 0.02, color=COLORS[k],
                  label=CLASS_NAMES[k])
    ax.bar_label(bars, fmt="%.0f%%", padding=2, fontsize=8, color="#52514e")
ax.set_xticks(x, ["high blood pressure", "high cholesterol", "physically active"])
ax.set_ylim(0, 100)
ax.set_ylabel("% of class answering yes")
ax.grid(axis="x", visible=False)
ax.legend(ncol=3, loc="upper left")
ax.set_title("Prediabetes sits between the other two classes on every binary indicator")
save_fig(fig, "02_binary_indicators_by_class")

# ---------------------------------------------------------------- age
age_share = pd.crosstab(train.Age, y, normalize="index").mul(100)
out("\n% of each age band in each class:")
out(age_share.rename(columns=CLASS_NAMES, index=dict(enumerate(AGE_LABELS, 1))).round(2).to_string())

fig, ax = plt.subplots(figsize=(7, 3.2))
for k in [2, 1]:
    ax.plot(age_share.index, age_share[k], color=COLORS[k], lw=2, marker="o", ms=4,
            label=CLASS_NAMES[k])
    ax.annotate(f"{age_share[k].iloc[-1]:.1f}%", (13, age_share[k].iloc[-1]), xytext=(6, 0),
                textcoords="offset points", va="center", color="#52514e", fontsize=8)
ax.set_xticks(range(1, 14), AGE_LABELS, rotation=45, ha="right")
ax.set_ylabel("% of age band")
ax.legend(loc="upper left")
peak = AGE_LABELS[int(age_share[2].idxmax()) - 1]
ax.set_title(f"Diabetes share climbs with age, peaking at {peak}")
save_fig(fig, "03_age_by_class")

# ---------------------------------------------------------------- BMI
out("\nBMI by class:")
out(train.groupby(TARGET).BMI.describe()[["mean", "25%", "50%", "75%"]]
    .rename(index=CLASS_NAMES).round(1).to_string())

fig, ax = plt.subplots(figsize=(7, 3.2))
bins = np.arange(12, 71, 1)
for k in [0, 1, 2]:
    vals = train.loc[y == k, "BMI"].clip(upper=70)
    ax.hist(vals, bins=bins, density=True, histtype="step", lw=2, color=COLORS[k],
            label=f"{CLASS_NAMES[k]} (median {train.loc[y == k, 'BMI'].median():g})")
ax.set_xlabel("BMI (values above 70 shown at 70)")
ax.set_ylabel("share of class")
ax.legend()
ax.set_title("BMI shifts upward from no diabetes to prediabetes to diabetes")
save_fig(fig, "04_bmi_by_class")

out.save()
