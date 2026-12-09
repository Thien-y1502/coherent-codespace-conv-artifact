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
from q1_figure_kit import OI, apply_style, style_axes, add_clean_lateral_callout, export_figure, place_panel_top_legend

apply_style(preset="ieee_journal", base_font=9.5, title_font=10.5, tick_font=9.0, legend_font=9.0)

csv_path = OUT / "plot_data.csv"
rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
pa = rows[:3]
pb = [rows[0], rows[1], rows[2], rows[4], rows[5], rows[6]]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 3.15), gridspec_kw={"width_ratios": [1.0, 1.35]}, constrained_layout=True)

# Panel (a): Ideal address P(0) across coherence controls
labs_a = [r["label"] for r in pa]
p0_a = np.array([float(r["p0_addr"]) for r in pa])
cols_a = [OI["sky"], OI["vermilion"], OI["green"]]
xa = np.arange(len(labs_a))

ax1.axhline(0.50, color=OI["slate"], linestyle=":", linewidth=1.2, label="Classical dephasing limit (0.50)")
bars = ax1.bar(xa, p0_a, width=0.52, color=cols_a, edgecolor=OI["black"], linewidth=0.7)
for b, val in zip(bars, p0_a):
    ax1.text(b.get_x() + b.get_width() / 2.0, val + 0.03, f"{val:.2f}", ha="center", va="bottom", fontsize=9.2, fontweight="bold")
add_clean_lateral_callout(
    ax1,
    xy=(1.0, 0.59),
    xytext=(1.0, 0.86),
    text=r"Path mark $\gamma=0$",
    color=OI["vermilion"],
    side="right",
    ha="center",
    shrinkB=4.0,
    fontsize=8.6,
    bold=False,
)
ax1.set_xticks(xa)
ax1.set_xticklabels(labs_a, fontsize=9.0)
ax1.set_ylim(0, 1.22)
ax1.set_yticks([0.0, 0.25, 0.50, 0.75, 1.00])
ax1.set_ylabel(r"Ideal address probability $P(0)$", fontsize=9.5)
ax1.set_title("(a) Address Interference Visibility", fontsize=10.0, pad=6)
style_axes(ax1, grid="major")
ax1.xaxis.grid(False)

# Panel (b): Syndrome readout (s0, s1) across echo and recovery checks
labs_b = ["Switch\necho", "Path\nleaked", "Path\nerased", "Syn.\nno-err", "Syn.\nX-mid", "Recov.\nX-mid"]
s0_b = np.array([float(r["s0_one"]) for r in pb])
s1_b = np.array([float(r["s1_one"]) for r in pb])
xb = np.arange(len(labs_b))
w = 0.36
ax2.bar(xb - w / 2, s0_b, width=w, color=OI["blue"], edgecolor=OI["black"], linewidth=0.6, label=r"$s_0$ ($Z_1Z_2$)")
ax2.bar(xb + w / 2, s1_b, width=w, color=OI["gold"], edgecolor=OI["black"], linewidth=0.6, label=r"$s_1$ ($Z_2Z_3$)")

ax2.set_xticks(xb)
ax2.set_xticklabels(labs_b, fontsize=9.0)
ax2.set_ylim(0, 1.22)
ax2.set_yticks([0.0, 0.25, 0.50, 0.75, 1.00])
ax2.set_ylabel("Ideal parity bit probability", fontsize=9.5)
ax2.set_title("(b) Ancilla Marker & Parity Readout", fontsize=10.0, pad=6)
style_axes(ax2, grid="major")
ax2.xaxis.grid(False)

place_panel_top_legend(ax1, ncol=1, fontsize=8.5, title_above=False)
place_panel_top_legend(ax2, ncol=2, fontsize=8.5, title_above=False)
export_figure(
    fig,
    OUT,
    "fig2",
    overleaf_pdf=PAPER_DIR / "overleaf_package" / "fig2.pdf",
    source_csvs=[csv_path],
    preset="ieee_journal",
    notes="Exact statevector address interference P(0) and ancilla marker/parity readouts",
)
