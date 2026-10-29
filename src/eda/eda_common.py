"""
Shared helpers for the EDA scripts (01-03).

Run from the repository root, after src/preprocessing/04_split.py has created
data/splits/test_row_ids.csv:
    python src/eda/01_class_counts.py
    python src/eda/02_five_indicators.py
    python src/eda/03_associations.py

Every EDA script uses the TRAINING rows only. The test set is never loaded here.
Figures go to outputs/eda/figures/, text summaries to outputs/eda/.
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save figures to files, never open windows
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "preprocessing"))
import common  # noqa: E402  (src/preprocessing/common.py)
from common import ALL_21, CLASS_NAMES, FIVE, ROOT, SPLIT_FILE, TARGET  # noqa: E402,F401

EDA_DIR = ROOT / "outputs" / "eda"
FIG_DIR = EDA_DIR / "figures"

# One colour per class, used in every figure (checked for colour-blind separation).
COLORS = {0: "#2a78d6", 1: "#eb6834", 2: "#1baf7a"}
AGE_LABELS = ["18-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59",
              "60-64", "65-69", "70-74", "75-79", "80+"]

plt.rcParams.update({
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
    "axes.edgecolor": "#c9c8c3", "axes.labelcolor": "#52514e", "text.color": "#0b0b0b",
    "xtick.color": "#52514e", "ytick.color": "#52514e", "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#e8e7e3",
    "grid.linewidth": 0.8, "axes.axisbelow": True, "font.size": 10, "axes.titlesize": 11,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False,
})


def load_train() -> pd.DataFrame:
    """Cleaned training rows (index = row_id in the raw CSV)."""
    if not SPLIT_FILE.exists():
        sys.exit(f"Missing {SPLIT_FILE}. Run src/preprocessing/04_split.py first.")
    df = common.load_clean()
    test_ids = pd.read_csv(SPLIT_FILE)["row_id"]
    is_test = df.index.isin(test_ids)
    assert is_test.sum() == len(test_ids), "split file does not match this CSV"
    return df[~is_test].copy()


def save_fig(fig, name: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / f"{name}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved {path.relative_to(ROOT)}")


class Report(common.Report):
    """Same as the preprocessing Report, but saves to outputs/eda/<name>.txt."""

    def __init__(self, name: str):
        super().__init__(name)
        self.path = EDA_DIR / f"{name}.txt"

    def save(self):
        EDA_DIR.mkdir(parents=True, exist_ok=True)
        self.path.write_text("\n".join(self.lines) + "\n", encoding="utf-8")
        print(f"Saved {self.path.relative_to(ROOT)}")
