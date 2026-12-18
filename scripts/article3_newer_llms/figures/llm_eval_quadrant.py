"""2D Eval Quadrant Map for Article 3: mean rank without noise (all 5 lengths) vs. mean rank at 5% noise.

Shows where each 2026 LLM lands in the 310-player field, how memory-2 shifts it (arrow from filled memory-1
diamond to hollow memory-2 diamond), and how turning Claude Sonnet 5.5 reasoning effort to xhigh flips it across
the map. Tit for Tat (k92r) divides the panel into four quadrants; matched known strategies (Grudger, Always Defect)
appear as dotted rings in their paired model's colour.

Usage: python3 llm_eval_quadrant.py data/new_ranks.csv out.png [--dpi=200]"""
import sys
from pathlib import Path
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.patheffects import withStroke

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (setup, plt, INK, INK2, MUTED, GREY, TFT, header, bw, color_of,  # noqa: E402
                   label_short, twin_ring, diamonds)

r = pd.read_csv(sys.argv[1])
out = sys.argv[2]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))
N = int(r.players.max())
assert {"slen", "n5"} <= set(r.setting.unique()), "needs slen and n5 settings"

rk = r.set_index(["setting", "model", "memory"]).mean_rank
pt = lambda m, mem: (float(rk[("slen", m, mem)]), float(rk[("n5", m, mem)]))
tft_x, tft_y = pt(TFT, 1)

MODELS = [
    "GPT-6.3 Astra",
    "Claude Opus 5.5",
    "Claude Fable 5.2",
    "GPT-6.1 Sol",
    "GPT-6.1 Terra",
    "Claude Sonnet 5.5 (effort xhigh)",
    "Claude Haiku 5.5",
    "Gemini 2.5 Pro (2026 rerun)",
    "Llama 3.3 70B (2026 rerun)",
    "GPT-6 Luna",
    "Claude Sonnet 5.5",
]

# Hand-tuned (dx, dy, ha, va) in offset points around the headline point (m2 when present, else m1)
OFF = {
    "GPT-6.3 Astra":                   (-10, -2, "right", "center"),
    "Claude Opus 5.5":                 (-36,  4, "right", "center"),
    "Claude Fable 5.2":                (-16, -12, "right", "top"),
    "GPT-6.1 Sol":                     (-10,  4, "right", "bottom"),
    "Claude Sonnet 5.5 (effort xhigh)": ( -6,-14, "right", "top"),
    "GPT-6.1 Terra":                   (-14, 18, "right", "bottom"),
    "Claude Haiku 5.5":                (-14,-22, "right", "top"),
    "Gemini 2.5 Pro (2026 rerun)":     (-26,  6, "right", "center"),
    "Llama 3.3 70B (2026 rerun)":      ( 18, 22, "left",  "bottom"),
    "GPT-6 Luna":                      ( 18,-10, "left",  "top"),
    "Claude Sonnet 5.5":               ( 26,-10, "left",  "top"),
}

HALO = [withStroke(linewidth=3.0, foreground="white")]

setup()
W, H = 11.2, 7.8
fig = plt.figure(figsize=(W, H))
LEFT, RIGHT, BOTTOM = 0.085, 0.965, 0.115
top = header(
    fig, LEFT,
    "Memory-2 and higher effort move models into the winning corner",
    f"Mean rank out of {N} without noise (100 tournaments) vs. at 5% noise (7 tournaments).\n"
    "Arrows run from memory-1 (filled) to memory-2 (hollow).",
    [("m1", INK2, "memory-1"),
     ("m2", INK2, "memory-2"),
     ("ring", INK2, "matched known strategy"),
     ("tft", GREY, "Tit for Tat")],
    pad=0.35,
)
ax = fig.add_axes([LEFT, BOTTOM, RIGHT - LEFT, top - BOTTOM])
bw(ax)

# Subtle highlight of the corner that beats Tit for Tat in both settings
ax.add_patch(Rectangle((0, 0), tft_x, tft_y, facecolor="#f3f7fc", edgecolor="none", zorder=0))

# Tit for Tat crosshairs divide the space into quadrants
ax.axvline(tft_x, color=GREY, lw=1.3, ls=(0, (5, 3)), zorder=2)
ax.axhline(tft_y, color=GREY, lw=1.3, ls=(0, (5, 3)), zorder=2)
ax.text(tft_x + 4, 248, f"Tit for Tat ({int(tft_x + 0.5)})", ha="right", va="bottom",
        fontsize=9.2, color=INK2, path_effects=HALO, zorder=5)
ax.text(6, tft_y - 4, f"Tit for Tat ({int(tft_y + 0.5)})", ha="right", va="bottom",
        fontsize=9.2, color=INK2, path_effects=HALO, zorder=5)

# Quadrant corner labels
ax.text(8, 8, "Beats Tit for Tat in both", ha="right", va="top", fontsize=9.8,
        fontweight="bold", color="#235796", path_effects=HALO, zorder=2)
ax.text(8, 304, "Good without noise, slips under 5% noise", ha="right", va="bottom",
        fontsize=9.5, color=MUTED, style="italic", path_effects=HALO, zorder=2)
ax.text(308, 304, "Struggles with and without noise", ha="left", va="bottom",
        fontsize=9.5, color=MUTED, style="italic", path_effects=HALO, zorder=2)
ax.text(308, 12, "Wins in noise only", ha="left", va="top",
        fontsize=9.5, color=MUTED, style="italic", path_effects=HALO, zorder=2)

# Paired known strategies (dotted rings in their matched LLM's colour)
gx, gy = pt("k34r", 1)
gcol = color_of("Claude Haiku 5.5")
twin_ring(ax, gx, gy, gcol, s=165, lw=1.7, zorder=4)
ax.annotate(f"Grudger ({int(gx + 0.5)}, {int(gy + 0.5)})", (gx, gy), xytext=(-10, 10),
            textcoords="offset points", ha="right", va="bottom", fontsize=9.2, color=gcol,
            path_effects=HALO, zorder=6)

dx, dy = pt("Defector", 1)
dcol = color_of("Claude Sonnet 5.5")
twin_ring(ax, dx, dy, dcol, s=165, lw=1.7, zorder=4)
ax.annotate("Always Defect", (dx, dy), xytext=(0, 14),
            textcoords="offset points", ha="center", va="bottom", fontsize=9.2, color=dcol,
            path_effects=HALO, zorder=6)

# Plot every 2026 model's m1 -> m2 move and label
for m in MODELS:
    col = color_of(m)
    x1, y1 = pt(m, 1)
    has_m2 = ("slen", m, 2) in rk.index and ("n5", m, 2) in rk.index
    diamonds(ax, [x1], [y1], col, memory=1, s=46 if has_m2 else 64, zorder=6)
    hx, hy = x1, y1
    if has_m2:
        x2, y2 = pt(m, 2)
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=1.6, alpha=0.82,
                                    shrinkA=5, shrinkB=6, mutation_scale=12),
                    zorder=4.5)
        diamonds(ax, [x2], [y2], col, memory=2, s=72, zorder=7)
        hx, hy = x2, y2
    dx_off, dy_off, ha, va = OFF[m]
    need_leader = abs(dx_off) > 10 or abs(dy_off) > 12
    ax.annotate(
        label_short(m), (hx, hy), xytext=(dx_off, dy_off), textcoords="offset points",
        ha=ha, va=va, fontsize=9.8, fontweight="bold" if m in ("GPT-6.3 Astra", "Claude Opus 5.5", "Claude Fable 5.2") else "normal",
        color=INK, path_effects=HALO, zorder=8,
        arrowprops=dict(arrowstyle="-", color="#c9c8c3", lw=0.75, shrinkB=4) if need_leader else None,
    )

# Callout for Sonnet 5.5 high -> xhigh effort jump
sx0, sy0 = pt("Claude Sonnet 5.5", 1)
sx1, sy1 = pt("Claude Sonnet 5.5 (effort xhigh)", 1)
scol = color_of("Claude Sonnet 5.5 (effort xhigh)")
ax.annotate("", xy=(sx1, sy1), xytext=(sx0, sy0),
            arrowprops=dict(arrowstyle="-|>", color=scol, lw=1.5, ls=(0, (4, 2.5)),
                            connectionstyle="arc3,rad=0.22", shrinkA=7, shrinkB=7, mutation_scale=13),
            zorder=4.2)
ax.text(175, 276, "same model, turning effort to xhigh", ha="center", va="center",
        fontsize=9.2, color=scol, style="italic",
        bbox=dict(facecolor="white", edgecolor="#dcdbd6", lw=0.7, pad=2.5), zorder=7.5)

ax.set_xlim(N + 5, 0)
ax.set_ylim(N + 5, 0)
ax.set_xticks([N, 250, 200, 150, 100, 50, 1])
ax.set_yticks([N, 250, 200, 150, 100, 50, 1])
ax.set_xlabel(f"Mean rank without noise, across all 5 game lengths (1 = best, out of {N})", fontsize=11, color=INK2, labelpad=7)
ax.set_ylabel(f"Mean rank at 5% noise, 63 turns (1 = best, out of {N})", fontsize=11, color=INK2, labelpad=7)
fig.text(LEFT, 0.015,
         f"Each model we asked in 2026 carries its effort setting. Pal et al.'s five strategies remain in the {N}-player field (not drawn).",
         fontsize=9.2, color=MUTED, va="bottom")
fig.savefig(out, dpi=DPI)
print("ok", out)
