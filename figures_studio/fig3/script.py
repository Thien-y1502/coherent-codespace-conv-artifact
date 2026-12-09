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
from q1_figure_kit import OI, apply_style, style_axes, add_clean_lateral_callout, export_figure, place_top_legend

apply_style(preset="ieee_journal", base_font=9.5, title_font=10.5, tick_font=9.0, legend_font=9.0)

csv_path = OUT / "plot_data.csv"
rows = list(csv.DictReader(csv_path.open(encoding="utf-8")))
p_pts = np.array([float(r["p"]) for r in rows])
pl_pts = np.array([float(r["p_L_analytic"]) for r in rows])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 3.20), constrained_layout=True)

# Panel (a): Beneficial regime 0 <= p <= 0.5
px1 = np.linspace(0.0, 0.5, 250)
pl1 = 3 * px1**2 - 2 * px1**3
ax1.fill_between(px1, pl1, px1, color=OI["blue_bg"], alpha=0.85, label="Net reduction ($p > p_L$)")
ax1.plot(px1, pl1, color=OI["blue"], linewidth=2.1, label=r"$3p^2 - 2p^3$ (analytic)")
ax1.plot(px1, px1, color=OI["slate"], linestyle="--", linewidth=1.2, label=r"Physical baseline $p$")
mask1 = p_pts <= 0.5
ax1.scatter(p_pts[mask1], pl_pts[mask1], facecolor="white", edgecolor=OI["vermilion"], linewidth=1.3, s=42, zorder=5, label="CPTP matrix check")
add_clean_lateral_callout(
    ax1,
    xy=(0.20, 0.104),
    xytext=(0.35, 0.055),
    text=r"Peak gain: $0.096$" + "\n" + r"at $p = 0.20$",
    color=OI["vermilion"],
    side="right",
    ha="center",
    shrinkB=6.0,
    fontsize=8.8,
    bold=False,
)
ax1.set_xlim(-0.02, 0.52)
ax1.set_ylim(-0.02, 0.54)
ax1.set_xlabel(r"Physical $X$-error probability $p$", fontsize=9.5)
ax1.set_ylabel(r"Logical $X$-error probability $p_L$", fontsize=9.5)
ax1.set_title(r"(a) Suppression Regime ($p \leq 0.5$)", fontsize=10.0, pad=6)
style_axes(ax1, grid="major")
ax1.xaxis.grid(False)

# Panel (b): Full range 0 <= p <= 1 + net gain/loss p - p_L
px2 = np.linspace(0.0, 1.0, 300)
pl2 = 3 * px2**2 - 2 * px2**3
ax2.plot(px2, pl2, color=OI["blue"], linewidth=2.1, label=r"$p_L(p)$")
ax2.plot(px2, px2, color=OI["slate"], linestyle="--", linewidth=1.2, label=r"Physical $p$")
ax2.scatter(p_pts, pl_pts, facecolor="white", edgecolor=OI["vermilion"], linewidth=1.3, s=40, zorder=5, label="11 grid points")
ax2.axvline(0.50, color=OI["gold"], linestyle=":", linewidth=1.5)
add_clean_lateral_callout(
    ax2,
    xy=(0.50, 0.50),
    xytext=(0.76, 0.28),
    text="Crossing " + r"$p = 0.50$" + "\n(above: " + r"$p_L > p$)",
    color=OI["slate"],
    side="right",
    ha="center",
    shrinkB=6.0,
    fontsize=8.8,
    bold=False,
)
ax2.set_xlim(-0.03, 1.03)
ax2.set_ylim(-0.04, 1.06)
ax2.set_xlabel(r"Physical $X$-error probability $p$", fontsize=9.5)
ax2.set_ylabel(r"Logical $X$-error probability $p_L$", fontsize=9.5)
ax2.set_title("(b) Full Grid & Crossing Point", fontsize=10.0, pad=6)
style_axes(ax2, grid="major")
ax2.xaxis.grid(False)

h1, l1 = ax1.get_legend_handles_labels()
place_top_legend(fig, handles=h1, labels=l1, ncol=2, y=1.01, fontsize=8.8)
export_figure(
    fig,
    OUT,
    "fig3",
    overleaf_pdf=PAPER_DIR / "overleaf_package" / "fig3.pdf",
    source_csvs=[csv_path],
    preset="ieee_journal",
    notes="Restricted independent physical X-noise binomial tail and 11-point CPTP matrix verification",
)
