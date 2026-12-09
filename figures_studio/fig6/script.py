from pathlib import Path
import csv
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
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
    "M0_ZERO": r"Map 0 ($|0\rangle$)",
    "M1_ADDR1": r"Map 1 (addr. $|1\rangle$)",
    "M2_DATA1": r"Map 2 (data $|1\rangle$)",
    "CTX_Z": r"Context $Z$",
    "CTX_X": r"Context $X$",
    "CTX_Y": r"Context $Y$",
    "SWITCH_ECHO": "Switch echo",
    "WHICH_TIER_LEAK": "Which-tier leak",
    "PATH_ERASE": "Path erase",
    "SWITCH_ONE_BRANCH": "Single-branch switch",
    "CODE_B_ZPARITY": r"Bit-code $Z$-parity",
    "CODE_P_XPARITY": r"Phase-code $X$-parity",
    "SYN_NOERROR": "Syndrome (no fault)",
    "SYN_X_MIDDLE": r"Syndrome (middle $X$)",
    "RECOVER_X_MIDDLE": r"Recover middle $X$",
}
csv_path = OUT / "plot_data.csv"
rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
labels = [LABEL_MAP.get(r["circuit"], r["circuit"].replace("_", " ").title()) for r in rows]
cz = np.array([int(r["est_cz"]) for r in rows])
stages = [int(r["stage"]) for r in rows]

stage_colors = {
    0: OI["grey"],
    1: OI["sky"],
    2: OI["blue"],
    3: OI["green"],
    4: OI["vermilion"],
}
cols = [stage_colors[s] for s in stages]

fig, ax = plt.subplots(figsize=(7.16, 3.30), constrained_layout=True)
x = np.arange(len(rows))
bars = ax.bar(x, cz, width=0.62, color=cols, edgecolor=OI["black"], linewidth=0.65)
for bar, val in zip(bars, cz):
    ax.text(bar.get_x() + bar.get_width() / 2.0, val + 0.7, str(val), ha="center", va="bottom", fontsize=9.0, fontweight="bold")

ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=38, ha="right", fontsize=9.0)
ax.set_ylim(0, 44)
ax.set_ylabel("Estimated CZ count (pre-routing)", fontsize=9.5)
ax.set_title("Pre-Routing Two-Qubit Gate Inventory Across All 15 Six-Qubit Diagnostics", fontsize=10.2, pad=6)
_leg_handles = [
    Patch(facecolor=stage_colors[0], edgecolor=OI["black"], label="Stage 0\u20131: Mapping & Context (0 CZ)"),
    Patch(facecolor=stage_colors[2], edgecolor=OI["black"], label="Stage 2: Address Control"),
    Patch(facecolor=stage_colors[3], edgecolor=OI["black"], label="Stage 3: Parity Checks"),
    Patch(facecolor=stage_colors[4], edgecolor=OI["black"], label="Stage 4: Recovery"),
]
style_axes(ax, grid="major")
ax.xaxis.grid(False)

place_top_legend(fig, handles=_leg_handles, labels=[h.get_label() for h in _leg_handles], ncol=2, y=1.01, fontsize=8.8)
export_figure(
    fig,
    OUT,
    "fig6",
    overleaf_pdf=PAPER_DIR / "overleaf_package" / "fig6.pdf",
    source_csvs=[csv_path],
    preset="ieee_journal",
    notes="Pre-routing CZ gate counts across all 15 ideal six-qubit diagnostic circuits",
)
