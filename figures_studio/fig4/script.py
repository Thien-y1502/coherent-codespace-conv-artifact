from pathlib import Path
import csv
import sys
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
PAPER_DIR = OUT.parent.parent
for cand in [OUT.parent, PAPER_DIR.parent / "_SHARED_Q1_STUDIO_V2"]:
    if (cand / "q1_figure_kit.py").exists():
        sys.path.insert(0, str(cand))
        break
from q1_figure_kit import OI, apply_style, style_axes, export_figure, place_top_legend

apply_style(preset="ieee_journal", base_font=9.5, title_font=10.5, tick_font=9.0, legend_font=9.0)

LABEL_MAP = {
    "SWITCH_ECHO": "Switch echo",
    "WHICH_TIER_LEAK": "Which-tier leak",
    "PATH_ERASE": "Path erase",
    "RECOVER_X_MIDDLE": r"Recover middle $X$",
    "R7_DEST_PHASE_STABILIZER": "7q dest. phase stabilizer",
    "R7_MOVE_ECHO": "7q register move echo",
}
csv_path = OUT / "plot_data.csv"
rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
labels = [LABEL_MAP.get(r["circuit"], r["circuit"].replace("_", " ").title()) for r in rows]
cz = np.array([int(r["est_cz"]) for r in rows])
reg = [r["regime"] for r in rows]

fig, ax = plt.subplots(figsize=(4.45, 2.95), constrained_layout=True)
y = np.arange(len(rows))
cols = [OI["blue"] if rg == "Tested 6q" else OI["gold"] for rg in reg]
bars = ax.barh(y, cz, height=0.58, color=cols, edgecolor=OI["black"], linewidth=0.7)

for bar, val in zip(bars, cz):
    ax.text(val + 1.2, bar.get_y() + bar.get_height() / 2.0, str(val), va="center", ha="left", fontsize=9.0, fontweight="bold")

# Legend proxies placed above figure
from matplotlib.patches import Patch
_leg_handles = [
    Patch(facecolor=OI["blue"], edgecolor=OI["black"], label="Tested 6q circuits"),
    Patch(facecolor=OI["gold"], edgecolor=OI["black"], label="Optional 7q circuits (not run on QPU)"),
]
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=9.0)
ax.invert_yaxis()
ax.set_xlim(0, 82)
ax.set_xlabel("Estimated pre-routing CZ-equivalent count", fontsize=9.5)
ax.set_title("Selected Coherent & Move Circuit CZ Estimates", fontsize=10.2, pad=6)
style_axes(ax, grid="major")
ax.yaxis.grid(False)

place_top_legend(fig, handles=_leg_handles, labels=[h.get_label() for h in _leg_handles], ncol=1, y=1.01, fontsize=8.6)
export_figure(
    fig,
    OUT,
    "fig4",
    overleaf_pdf=PAPER_DIR / "overleaf_package" / "fig4.pdf",
    source_csvs=[csv_path],
    preset="ieee_journal",
    notes="Pre-routing CZ-equivalent counts for 6q and optional 7q diagnostics",
)
