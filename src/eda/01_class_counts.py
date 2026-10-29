"""
01 - Class frequencies (training set).

How many training respondents fall in each Diabetes_012 class. Shows the imbalance that
makes accuracy misleading and motivates macro-F1 (proposal, success metric).
"""

import matplotlib.pyplot as plt
import pandas as pd

from eda_common import CLASS_NAMES, COLORS, TARGET, Report, load_train, save_fig

out = Report("01_class_counts")
train = load_train()

counts = train[TARGET].value_counts().sort_index()
table = pd.DataFrame({"class": [CLASS_NAMES[k] for k in counts.index],
                      "count": counts.values,
                      "percent": (counts / len(train) * 100).round(2).values},
                     index=counts.index)
out(f"Training rows: {len(train):,}\n")
out(table.to_string())
out(f"\nAlways predicting 'no diabetes' would score {counts[0] / len(train):.1%} accuracy "
    "but 0 recall on prediabetes and diabetes.")

fig, ax = plt.subplots(figsize=(6.4, 2.6))
order = list(counts.index)[::-1]  # no diabetes on top
bars = ax.barh([CLASS_NAMES[k] for k in order], [counts[k] for k in order],
               color=[COLORS[k] for k in order], height=0.6)
for bar, k in zip(bars, order):
    ax.text(bar.get_width() + counts.max() * 0.015, bar.get_y() + bar.get_height() / 2,
            f"{counts[k]:,} ({counts[k] / len(train):.1%})", va="center")
ax.set_xlim(0, counts.max() * 1.3)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.grid(axis="y", visible=False)
ax.set_xlabel("respondents")
ax.set_title("Training set class counts: prediabetes is under 2% of rows")
save_fig(fig, "01_class_counts")

out.save()
