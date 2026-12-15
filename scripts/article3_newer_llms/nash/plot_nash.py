"""Dot plot of exploitability: extra points a best reply earns over a 100-round game (delta = 0.99), per strategy,
at noise 0, 1% and 5%. Colour says how the best reply gains: orange = by exploiting (defecting on) the strategy,
blue = by being kinder than a copy of the strategy is to itself. A dot at 0 = Nash equilibrium against itself.

Usage: ~/projects/prisoners_dilemma/.venv/bin/python plot_nash.py [OUT.png]   (after run_nash.py)"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import plt, setup, bw, label, EFFORT, titles, INK, MUTED, COOP, DEFECT, LINE  # noqa: E402

CAP = 120
MARK = {0.0: ("D", 7, "none"), 0.01: ("v", 7.5, "none"), 0.05: ("^", 7.5, "none")}
NOISE_LABEL = {0.0: "no noise", 0.01: "1% noise", 0.05: "5% noise"}
COLOR = {"exploit": DEFECT, "be kinder": COOP, "": INK}

def _fmt_strategy(name):
    return label(name) if name in EFFORT else name


def main(out):
    setup()
    d = pd.read_csv(paths.RES_ART3 / "nash" / "nash_all.csv", keep_default_na=False)
    d = d[d.horizon == "w=0.01 (delta 0.99)"]
    d["gain_per_game"] = d.gain_per_game.astype(float)
    keys = list(dict.fromkeys(zip(d.group, d.strategy)))
    groups = list(dict.fromkeys(g for g, _ in keys))
    ypos, labels, y = {}, [], 0
    heads = []
    for g in groups:
        heads.append((y, g)); y += 1
        for k in keys:
            if k[0] == g:
                ypos[k] = y; labels.append((y, _fmt_strategy(k[1]))); y += 1
        y += 0.4
    fig, ax = plt.subplots(figsize=(10.8, 0.27 * y + 2.2))
    fig.subplots_adjust(left=0.34, right=0.97, top=1 - 1.75 / (0.27 * y + 2.2), bottom=0.9 / (0.27 * y + 2.2))
    bw(ax, y_grid=False)
    ax.axvspan(-3, 0.6, color="#ecebe6", zorder=0)
    for k, yy in ypos.items():
        ax.plot([0, CAP], [yy, yy], color="#f1f0ec", lw=0.6, zorder=0)
    offs = {0.0: -0.22, 0.01: 0.0, 0.05: 0.22}
    for _, r in d.iterrows():
        yy = ypos[(r.group, r.strategy)] + offs[float(r.noise)]
        x = min(r.gain_per_game, CAP)
        m, s, _ = MARK[float(r.noise)]
        c = COLOR[r.how]
        ax.plot(x, yy, marker=m, ms=s, color=c, mec="white", mew=0.8, ls="none", zorder=3)
        if r.gain_per_game > CAP and float(r.noise) == 0.0:
            ax.text(CAP - 1, yy - 0.05, f"{r.gain_per_game:.0f} →", ha="right", va="bottom", fontsize=8, color=MUTED)
    ax.set_yticks([p for p, _ in labels]); ax.set_yticklabels([n for _, n in labels], fontsize=10, color=INK)
    for p, g in heads:
        ax.text(-0.02, p, g, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=10.5,
                fontweight="bold", color=INK)
    ax.set_ylim(y - 0.2, -0.8)
    ax.set_xlim(-3, CAP + 2)
    ax.set_xlabel("Extra points a best reply earns over a 100-round game (mutual cooperation = 300)", color=MUTED, fontsize=10.5)
    ax.text(0.3, -0.6, "Nash\n(no gain)", fontsize=8.5, color=MUTED, ha="left", va="top")
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker=MARK[n][0], ms=MARK[n][1], color=INK, ls="none", label=NOISE_LABEL[n]) for n in MARK]
    h += [Line2D([], [], marker="D", ms=7, color=INK, ls="none", label="no gain (Nash)"),
          Line2D([], [], marker="D", ms=7, color=DEFECT, ls="none", label="gains by exploiting it"),
          Line2D([], [], marker="D", ms=7, color=COOP, ls="none", label="gains by being kinder than it is to itself")]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=3, frameon=False, fontsize=9.5,
              columnspacing=1.4, handletextpad=0.3)
    H = 0.27 * y + 2.2
    titles(fig, 0.02, 1 - 0.45 / H, "Can anyone do better against an LLM than its own twin does?",
           "Each mark shows the most extra points any reply can earn against the strategy, compared with a copy of itself.\n"
           "Game continues each round with probability 0.99 (about 100 rounds). Payoffs 3 / 0 / 5 / 1.", gap=0.12 / H)
    fig.savefig(out, dpi=200)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else paths.PLOTS_ART3 / "nash_exploitability.png")
