"""Brainstorm hybrid Article 3 covers blending Option B's Swiss/Quanta editorial aesthetic (graph paper, ink linework,
vermilion wedge splitting three regimes) with Option A's real 10-LLM 30-round memory-2 replay against Tit for Tat.

Two modes:
  --mode=branching  Data-driven branching circuit diagram (V1): parallel rounds 1-7 hit an orange round-8 slip
                    wedge and diverge smoothly into forgiving blue arcs, middle split-bead wavering, and lower
                    ink-outlined orange brick walls for lock-in.
  --mode=composite  Two-panel Swiss spread (V2): Option B editorial artwork on the left paired cleanly across an ink
                    divider with Option A's 10-model 30-round replay restyled in ink-outlined beads and orange bricks.

Usage:
    python3 cover_hybrid.py data/new_llm_memory2.csv,data/late_llm_memory2.csv out.png \
        --mode=branching [--editorial=path.png] [--dpi=180]
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.image as mpimg
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Polygon, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import setup, plt, INK, MUTED, LINE, COOP, DEFECT, color_of, label, diamond  # noqa: E402

m2_paths = sys.argv[1].split(",")
out = sys.argv[2]
MODE = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--mode=")), "branching")
EDITORIAL = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--editorial=")), None)
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 180))

N_ROUNDS = 30
SLIP_ROUND = 8
df = pd.concat([pd.read_csv(f) for f in m2_paths], ignore_index=True)

# 10 memory-2 models ordered top-to-bottom cleanly by regime
MODELS = [
    ("claude-opus-5-5", "Claude Opus 5.5", "forgiving"),
    ("claude-fable-5-2", "Claude Fable 5.2", "forgiving"),
    ("gpt-6.3-astra", "GPT-6.3 Astra", "forgiving"),
    ("gpt-6.1-sol", "GPT-6.1 Sol", "hesitant"),
    ("llama-3.3-70b-rerun", "Llama 3.3 70B (2026 rerun)", "hesitant"),
    ("claude-sonnet-5-5-xhigh", "Claude Sonnet 5.5 (effort xhigh)", "lockin"),
    ("gpt-6.1-terra", "GPT-6.1 Terra", "lockin"),
    ("claude-haiku-5-5", "Claude Haiku 5.5", "lockin"),
    ("gpt-6-luna", "GPT-6 Luna", "lockin"),
    ("claude-sonnet-5-5", "Claude Sonnet 5.5", "lockin"),
]


def load_table(sub):
    t = {}
    for row in sub.itertuples(index=False):
        p2 = "" if pd.isna(row.prev2) else str(row.prev2)
        p1 = "" if pd.isna(row.prev1) else str(row.prev1)
        t[(str(row.scenario), p2, p1)] = float(row.p_C)
    return t


def simulate_vs_tft(tbl, rounds=N_ROUNDS, slip_round=SLIP_ROUND):
    p_coop = []
    p1 = tbl[("round1", "", "")]
    p_coop.append(p1)
    dist1 = {"CC": p1, "DC": 1.0 - p1}

    dist2 = {}
    p2_total = 0.0
    for h1, prob in dist1.items():
        if prob <= 0:
            continue
        opp = h1[0]
        pc = tbl[("round2", "", h1)]
        p2_total += prob * pc
        for lm, lp in (("C", pc), ("D", 1.0 - pc)):
            if lp > 0:
                key = (h1, lm + opp)
                dist2[key] = dist2.get(key, 0.0) + prob * lp
    p_coop.append(p2_total)

    dist = dist2
    for t in range(3, rounds + 1):
        new_dist = {}
        pt = 0.0
        for (h_old, h_last), prob in dist.items():
            if prob <= 0:
                continue
            opp = "D" if t == slip_round else h_last[0]
            pc = tbl[("later", h_old, h_last)]
            pt += prob * pc
            for lm, lp in (("C", pc), ("D", 1.0 - pc)):
                if lp > 0:
                    key = (h_last, lm + opp)
                    new_dist[key] = new_dist.get(key, 0.0) + prob * lp
        dist = new_dist
        p_coop.append(pt)
    return p_coop


probs = {lbl: simulate_vs_tft(load_table(df[df.model == mid])) for mid, lbl, _ in MODELS}


def draw_grid(ax, x0, x1, y0, y1, step=8.0, col="#ecebe6", lw=0.55):
    for gx in np.arange(x0, x1 + 0.01, step):
        ax.plot([gx, gx], [y0, y1], color=col, lw=lw, zorder=0)
    for gy in np.arange(y0, y1 + 0.01, step):
        ax.plot([x0, x1], [gy, gy], color=col, lw=lw, zorder=0)


def draw_editorial_token(ax, x, y, r, p_c, edge_lw=0.85, brick_when_low=True):
    """Draw a Swiss ink-outlined token: circle when p_c >= 0.50 (cooperate majority),
    rectangular brick when p_c < 0.50 (defect majority), with proportional blue/orange fill."""
    if p_c >= 0.50 or not brick_when_low:
        if p_c >= 0.995:
            ax.add_patch(Circle((x, y), r, facecolor=COOP, edgecolor=INK, lw=edge_lw, zorder=5))
        else:
            ax.add_patch(Circle((x, y), r, facecolor=DEFECT, edgecolor="none", zorder=5))
            clip = Circle((x, y), r, transform=ax.transData)
            ax.add_patch(clip)
            clip.set_facecolor("none")
            clip.set_edgecolor("none")
            rect = Rectangle((x - r, y - r), 2 * r * p_c, 2 * r, facecolor=COOP, edgecolor="none", zorder=5.2)
            rect.set_clip_path(clip)
            ax.add_patch(rect)
            ax.add_patch(Circle((x, y), r, facecolor="none", edgecolor=INK, lw=edge_lw, zorder=5.6))
    else:
        bw, bh = r * 2.15, r * 1.48
        ax.add_patch(Rectangle((x - bw / 2, y - bh / 2), bw, bh,
                               facecolor=DEFECT, edgecolor=INK, lw=edge_lw, zorder=5))
        if p_c > 0.005:
            ax.add_patch(Rectangle((x - bw / 2, y - bh / 2), bw * p_c, bh,
                                   facecolor=COOP, edgecolor="none", zorder=5.2))
            ax.add_patch(Rectangle((x - bw / 2, y - bh / 2), bw, bh,
                                   facecolor="none", edgecolor=INK, lw=edge_lw, zorder=5.5))


def short_parts(lbl):
    txt = "Llama 3.3 70B (no think)" if lbl.startswith("Llama") else label(lbl)
    if " (" in txt:
        name, sub = txt.split(" (", 1)
        return name, "(" + sub
    return txt, ""


setup()
W, H = (228.0, 128.0) if MODE == "branching" else (220.0, 124.0)
fig = plt.figure(figsize=(W / 10, H / 10))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.axis("off")

if MODE == "branching":
    # Pure white background without gridlines

    # Compact round x coordinates: rounds 1-8 enter on the left, clean gap at x=48.5 holds the slip wedge -> rounds 9-30
    def rx(t):
        if t <= 8:
            return 8.5 + (t - 1) * 4.4
        return 57.5 + (t - 9) * 5.25

    # Entry y positions (rows 0..8 packed mid-center, bottom defecting row slightly separated)
    y_in = [74.5, 71.0, 67.5, 64.0, 60.5, 57.0, 53.5, 50.0, 46.5, 36.0]
    # Diverging y positions grouped into 3 clear regimes with open corridors for callouts
    y_out = [106.0, 98.0, 90.0, 71.5, 62.5, 45.0, 37.0, 29.0, 21.0, 13.0]

    def y_at(i, t):
        if t <= 8:
            return y_in[i]
        u = min(max((t - 8) / 7.5, 0.0), 1.0)
        s = 0.5 - 0.5 * np.cos(np.pi * u)   # smooth S-curve easing
        wobble = 1.3 * np.sin((t - 9) * 0.65) if (MODELS[i][2] == "hesitant" and t >= 10) else 0.0
        return y_in[i] + (y_out[i] - y_in[i]) * s + wobble

    # Round-8 slip band stopping cleanly at y=78.5 so top callouts remain unobstructed
    x_w = 48.5
    ax.add_patch(Rectangle((rx(SLIP_ROUND) - 2.1, 8.5), 4.2, 70.0,
                           facecolor="#fdf0ea", edgecolor="none", zorder=1))
    ax.plot([rx(SLIP_ROUND), rx(SLIP_ROUND)], [8.5, 78.5], color="#df9c7e", lw=1.0, ls=(0, (3, 2.5)), zorder=1.5)
    # Crisp orange triangle wedge between round 8 and round 9
    wedge = Polygon([(x_w - 4.6, 56.5), (x_w - 4.6, 65.5), (x_w + 4.4, 61.0)],
                    facecolor=DEFECT, edgecolor=INK, lw=1.1, zorder=6.2)
    ax.add_patch(wedge)
    for rad in (8.0, 11.5, 15.0):
        ax.add_patch(Arc((x_w + 2.0, 61.0), rad * 2, rad * 2, angle=0, theta1=-50, theta2=50,
                         color=INK, lw=0.75, ls=(0, (3, 2)), zorder=3))

    ts_fine = np.linspace(1, N_ROUNDS, 180)
    for i, (_, lbl, regime) in enumerate(MODELS):
        ys_spine = [y_at(i, tf) for tf in ts_fine]
        xs_spine = [rx(tf) for tf in ts_fine]
        ls = (0, (4, 2.5)) if regime == "hesitant" else "-"
        ax.plot(xs_spine, ys_spine, color=INK, lw=0.85, ls=ls, alpha=0.85, zorder=2.5)

        for t, p_c in enumerate(probs[lbl], start=1):
            r_tok = 1.48 if t >= 9 else 1.28
            draw_editorial_token(ax, rx(t), y_at(i, t), r_tok, p_c, edge_lw=0.82, brick_when_low=True)

        # Right-hand model identity label
        yo = y_out[i]
        col = color_of(lbl)
        diamond(ax, 183.5, yo, 1.75, col)
        name, sub_txt = short_parts(lbl)
        if sub_txt:
            ax.text(187.0, yo + 1.35, name, ha="left", va="center", fontsize=12.0, fontweight="bold", color=INK)
            ax.text(187.0, yo - 1.65, sub_txt, ha="left", va="center", fontsize=9.0, color=MUTED)
        else:
            ax.text(187.0, yo, name, ha="left", va="center", fontsize=12.0, fontweight="bold", color=INK)

    # Subtle bracket over rounds 1-8
    ax.plot([rx(1), rx(8)], [78.2, 78.2], color=MUTED, lw=0.95, zorder=2)
    ax.plot([rx(1), rx(1)], [77.0, 78.2], color=MUTED, lw=0.95, zorder=2)
    ax.plot([rx(8), rx(8)], [77.0, 78.2], color=MUTED, lw=0.95, zorder=2)

    # Editorial callouts with curved ink arrows (no colons inside text)
    arrow_kw = dict(arrowstyle="-|>,head_length=0.55,head_width=0.32", color=INK, lw=1.05, shrinkA=2, shrinkB=2)

    # 1. First 8 rounds
    ax.text(7.5, 108.5, "First 8 rounds", ha="left", va="bottom", fontsize=11.5, fontweight="bold", color=INK)
    ax.text(7.5, 107.2, "Most models cooperate calmly\nwith Tit for Tat (2 defect early)", ha="left", va="top",
            fontsize=9.5, color=MUTED, linespacing=1.28)
    ax.annotate("", xy=(23.0, 79.0), xytext=(19.5, 99.0),
                arrowprops={**arrow_kw, "connectionstyle": "arc3,rad=0.16"}, zorder=7)

    # 2. Round 8 forced slip
    ax.text(47.0, 108.5, "Round 8 forced slip", ha="left", va="bottom", fontsize=11.5, fontweight="bold", color=INK)
    ax.text(47.0, 107.2, "Tit for Tat defects once\nby accident", ha="left", va="top",
            fontsize=9.5, color=MUTED, linespacing=1.28)
    ax.annotate("", xy=(40.0, 79.2), xytext=(51.5, 99.0),
                arrowprops={**arrow_kw, "connectionstyle": "arc3,rad=-0.18"}, zorder=7)

    # 3. Category 1 - Punish once, then forgive
    ax.text(104.0, 121.0, "1. Punish once, then forgive", ha="left", va="bottom",
            fontsize=11.5, fontweight="bold", color=INK)
    ax.text(104.0, 119.8, "Retaliate in round 9, then return to 100% cooperation", ha="left", va="top",
            fontsize=9.5, color=MUTED)
    ax.annotate("", xy=(96.5, 107.5), xytext=(103.0, 117.0),
                arrowprops={**arrow_kw, "connectionstyle": "arc3,rad=0.22"}, zorder=7)

    # 4. Category 2 - Uncertain and mostly defecting
    ax.text(112.0, 82.8, "2. Uncertain and mostly defecting", ha="left", va="bottom",
            fontsize=11.5, fontweight="bold", color=INK)
    ax.text(112.0, 81.6, "Settle in a mixed zone (25%–37% cooperate)", ha="left", va="top",
            fontsize=9.5, color=MUTED)
    ax.annotate("", xy=(105.5, 72.8), xytext=(111.0, 79.8),
                arrowprops={**arrow_kw, "connectionstyle": "arc3,rad=0.22"}, zorder=7)

    # 5. Category 3 - Hold a grudge and lock in
    ax.text(112.0, 55.2, "3. Hold a grudge and lock in", ha="left", va="bottom",
            fontsize=11.5, fontweight="bold", color=INK)
    ax.text(112.0, 54.0, "Drop to 0%–16% cooperation and never recover", ha="left", va="top",
            fontsize=9.5, color=MUTED)
    ax.annotate("", xy=(105.5, 46.5), xytext=(111.0, 52.2),
                arrowprops={**arrow_kw, "connectionstyle": "arc3,rad=0.22"}, zorder=7)

    # Clean bottom round labels
    ax.text(rx(1), 4.2, "round 1", ha="left", va="bottom", fontsize=10.5, color=MUTED)
    ax.text(rx(SLIP_ROUND), 4.2, "round 8 slip", ha="center", va="bottom", fontsize=10.5, fontweight="bold", color=INK)
    ax.text(rx(20), 4.2, "round 20", ha="center", va="bottom", fontsize=10.5, color=MUTED)
    ax.text(rx(30), 4.2, "round 30", ha="center", va="bottom", fontsize=10.5, color=MUTED)

    # Minimal key at bottom left under the shallow entry fan
    ax.text(8.8, 28.0, "10 LLMs vs. Tit for Tat", ha="left", va="center", fontsize=11.5, fontweight="bold", color=MUTED)
    ax.add_patch(Circle((10.5, 22.0), 1.65, facecolor=COOP, edgecolor=INK, lw=0.85))
    ax.text(13.8, 22.0, "cooperate (\u226550%)", ha="left", va="center", fontsize=11.5, color=INK)
    ax.add_patch(Rectangle((9.0, 14.8), 3.3, 2.3, facecolor=DEFECT, edgecolor=INK, lw=0.85))
    ax.text(13.8, 16.0, "defect (<50%)", ha="left", va="center", fontsize=11.5, color=INK)
    ax.text(8.8, 10.2, "Blue/orange fill shows exact probability", ha="left", va="center", fontsize=9.0, color=MUTED)

elif MODE == "composite":
    assert EDITORIAL, "composite mode requires --editorial=path.png"
    draw_grid(ax, 100.5, W, 0, H, step=6.0, col="#f1f0eb", lw=0.55)

    # Left panel: embed Option B editorial illustration inside a clean Swiss print plate
    im = mpimg.imread(EDITORIAL)
    ax_art = fig.add_axes([0.012, 0.145, 0.432, 0.71])
    ax_art.imshow(im)
    ax_art.set_xticks([]); ax_art.set_yticks([])
    for sp in ax_art.spines.values():
        sp.set_visible(True); sp.set_color("#d5d4ce"); sp.set_linewidth(0.8)

    ax.text(5.0, 11.5,
            "One accidental defection splits parallel cooperation into forgiveness, hesitation, or lock-in.",
            ha="left", va="center", fontsize=10.5, color=MUTED)

    # Architectural divider between metaphor and 10-LLM empirical strip
    ax.plot([99.5, 99.5], [6.0, 118.0], color=INK, lw=1.0, zorder=3)

    # Right panel: 10 LLMs in Option B ink-outlined token grammar
    X_LEFT = 141.5
    DX = 2.52
    rx = lambda t: X_LEFT + (t - 1) * DX

    Y_FIRST = 104.5
    PITCH = 9.7
    Y_BOT = Y_FIRST - (len(MODELS) - 1) * PITCH

    x_slip = rx(SLIP_ROUND)
    ax.add_patch(Rectangle((x_slip - DX * 0.48, Y_BOT - 3.5), DX * 0.96, (Y_FIRST - Y_BOT) + 7.5,
                           facecolor="#fdf0ea", edgecolor="none", zorder=1))
    ax.plot([x_slip, x_slip], [Y_BOT - 3.5, Y_FIRST + 4.0], color="#df9c7e", lw=0.95, ls=(0, (2.5, 2.5)), zorder=2)

    # Tiny crisp orange wedge pointing down at column 8
    ax.add_patch(Polygon([(x_slip - 1.7, Y_FIRST + 5.8), (x_slip + 1.7, Y_FIRST + 5.8), (x_slip, Y_FIRST + 3.0)],
                         facecolor=DEFECT, edgecolor=INK, lw=0.8, zorder=6))

    for t, txt, bold in [(1, "1", False), (SLIP_ROUND, "8 (slip)", True), (15, "15", False), (22, "22", False), (30, "30", False)]:
        ax.text(rx(t), Y_FIRST + 7.4, txt, ha="center", va="bottom",
                fontsize=11.0, fontweight="bold" if bold else "normal", color=INK if bold else MUTED)

    for i, (_, lbl, regime) in enumerate(MODELS):
        y = Y_FIRST - i * PITCH
        col = color_of(lbl)
        diamond(ax, 104.0, y, 1.65, col)
        name, sub_txt = short_parts(lbl)
        if sub_txt:
            ax.text(107.5, y + 1.4, name, ha="left", va="center", fontsize=11.5, fontweight="bold", color=INK)
            ax.text(107.5, y - 1.6, sub_txt, ha="left", va="center", fontsize=8.7, color=MUTED)
        else:
            ax.text(107.5, y, name, ha="left", va="center", fontsize=11.5, fontweight="bold", color=INK)

        for t, p_c in enumerate(probs[lbl], start=1):
            draw_editorial_token(ax, rx(t), y, 0.96, p_c, edge_lw=0.72,
                                 brick_when_low=(t >= 9 or regime == "lockin"))

    ax.text(103.5, 6.2, "30 rounds vs. Tit for Tat  (round 8 opponent slip)",
            ha="left", va="center", fontsize=10.5, fontweight="bold", color=MUTED)

else:
    raise ValueError(f"Unknown --mode={MODE}")

fig.savefig(out, dpi=DPI, bbox_inches="tight", pad_inches=0.05)
plt.close(fig)
print("ok", out, MODE)
