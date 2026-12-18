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
from style import setup, plt, INK, INK2, MUTED, LINE, COOP, DEFECT, color_of, label, diamond  # noqa: E402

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
    rounded rectangular brick when p_c < 0.50 (defect majority), with proportional blue/orange fill."""
    ink_col = "#262523"
    if p_c >= 0.50 or not brick_when_low:
        if p_c >= 0.995:
            ax.add_patch(Circle((x, y), r, facecolor=COOP, edgecolor=ink_col, lw=edge_lw, zorder=5))
        else:
            ax.add_patch(Circle((x, y), r, facecolor=DEFECT, edgecolor="none", zorder=5))
            clip = Circle((x, y), r, transform=ax.transData)
            ax.add_patch(clip)
            clip.set_facecolor("none")
            clip.set_edgecolor("none")
            rect = Rectangle((x - r, y - r), 2 * r * p_c, 2 * r, facecolor=COOP, edgecolor="none", zorder=5.2)
            rect.set_clip_path(clip)
            ax.add_patch(rect)
            ax.add_patch(Circle((x, y), r, facecolor="none", edgecolor=ink_col, lw=edge_lw, zorder=5.6))
    else:
        bw, bh = r * 2.12, r * 1.46
        bx, by = x - bw / 2, y - bh / 2
        if p_c <= 0.005:
            ax.add_patch(FancyBboxPatch((bx, by), bw, bh,
                                        boxstyle="round,pad=0,rounding_size=0.28",
                                        facecolor=DEFECT, edgecolor=ink_col, lw=edge_lw, zorder=5))
        else:
            ax.add_patch(FancyBboxPatch((bx, by), bw, bh,
                                        boxstyle="round,pad=0,rounding_size=0.28",
                                        facecolor=DEFECT, edgecolor="none", zorder=5))
            clip = FancyBboxPatch((bx, by), bw, bh,
                                  boxstyle="round,pad=0,rounding_size=0.28",
                                  transform=ax.transData)
            ax.add_patch(clip)
            clip.set_facecolor("none")
            clip.set_edgecolor("none")
            rect = Rectangle((bx, by), bw * p_c, bh, facecolor=COOP, edgecolor="none", zorder=5.2)
            rect.set_clip_path(clip)
            ax.add_patch(rect)
            ax.add_patch(FancyBboxPatch((bx, by), bw, bh,
                                        boxstyle="round,pad=0,rounding_size=0.28",
                                        facecolor="none", edgecolor=ink_col, lw=edge_lw, zorder=5.6))


def short_parts(lbl):
    txt = "Llama 3.3 70B (no think)" if lbl.startswith("Llama") else label(lbl)
    if " (" in txt:
        name, sub = txt.split(" (", 1)
        return name, "(" + sub
    return txt, ""


setup()
W, H = (244.0, 128.0) if MODE == "branching" else (220.0, 124.0)
fig = plt.figure(figsize=(W / 10, H / 10))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.axis("off")

if MODE == "branching":
    # Pure white magazine canvas without gridlines

    # Compact round x coordinates: rounds 1-8 on left, slip prism gap, rounds 9-30 -> cards at x=152
    def rx(t):
        if t <= 8:
            return 7.5 + (t - 1) * 4.1
        return 53.0 + (t - 9) * 4.50

    # Vertical entry stack centered on the slip prism and exiting into 3 symmetric right-hand regime cards
    y_in = [75.5, 71.7, 67.9, 64.1, 60.3, 56.5, 52.7, 48.9, 45.1, 36.5]
    y_out = [103.5, 95.5, 87.5, 71.5, 62.5, 46.5, 38.5, 30.5, 22.5, 14.5]

    def y_at(i, t):
        if t <= 8:
            return y_in[i]
        u = min(max((t - 8) / 7.5, 0.0), 1.0)
        s = 0.5 - 0.5 * np.cos(np.pi * u)
        wobble = 1.25 * np.sin((t - 9) * 0.65) if (MODELS[i][2] == "hesitant" and t >= 10) else 0.0
        return y_in[i] + (y_out[i] - y_in[i]) * s + wobble

    # Top editorial masthead + aligned top-right legend pill (no colons)
    ax.plot([6.5, 238.0], [111.0, 111.0], color="#e6e3db", lw=0.8, zorder=1.5)
    ax.text(6.5, 118.8, "One slip splits ten LLMs into three personalities",
            ha="left", va="bottom", fontfamily="DejaVu Serif", fontsize=15.8, fontweight="bold", color=INK)
    ax.text(6.5, 117.0, "30-round memory-2 replay against Tit for Tat after one accidental defection in round 8",
            ha="left", va="top", fontsize=9.6, color=MUTED)

    ax.add_patch(FancyBboxPatch((152.0, 114.2), 86.0, 8.8,
                                boxstyle="round,pad=0,rounding_size=2.0",
                                facecolor="#f8f7f3", edgecolor="#e3e0d8", lw=0.85, zorder=1))
    y_leg = 118.6
    draw_editorial_token(ax, 158.6, y_leg, 1.45, 1.0, edge_lw=0.72)
    ax.text(161.2, y_leg, "Cooperate (\u226550%)", ha="left", va="center", fontsize=9.0, fontweight="bold", color=INK)
    draw_editorial_token(ax, 186.2, y_leg, 1.45, 0.0, edge_lw=0.72, brick_when_low=True)
    ax.text(189.1, y_leg, "Defect (<50%)", ha="left", va="center", fontsize=9.0, fontweight="bold", color=INK)
    draw_editorial_token(ax, 210.6, y_leg, 1.45, 0.35, edge_lw=0.72, brick_when_low=False)
    ax.text(213.4, y_leg, "Fill shows exact prob.", ha="left", va="center", fontsize=8.5, color=MUTED)

    # Round-8 slip fault line & crisp vermilion prism
    x_w = 44.6
    ax.add_patch(Rectangle((rx(SLIP_ROUND) - 2.0, 8.2), 4.0, 73.8,
                           facecolor="#fdece4", edgecolor="none", zorder=1))
    ax.plot([rx(SLIP_ROUND), rx(SLIP_ROUND)], [8.2, 82.0], color="#df9372", lw=1.0, ls=(0, (3, 2.5)), zorder=1.5)
    wedge = Polygon([(x_w - 3.6, 51.5), (x_w - 3.6, 64.5), (x_w + 3.6, 58.0)],
                    facecolor=DEFECT, edgecolor="#262523", lw=0.95, zorder=6.2)
    ax.add_patch(wedge)
    for rad in (6.8, 10.0, 13.2):
        ax.add_patch(Arc((x_w + 1.4, 58.0), rad * 2, rad * 2, angle=0, theta1=-50, theta2=50,
                         color="#d98b6c", lw=0.8, ls=(0, (3, 2.2)), alpha=0.75, zorder=2))

    # Draw the three softly tinted right-side regime cards enclosing both models and category explanations
    def draw_regime_card(y_top, y_bot, badge_txt, badge_w, title, subtitle, fill_col, border_col, accent_col, vpad=4.3):
        y_hi = y_top + vpad
        y_lo = y_bot - vpad
        ax.add_patch(FancyBboxPatch((152.0, y_lo), 86.0, y_hi - y_lo,
                                    boxstyle="round,pad=0,rounding_size=2.2",
                                    facecolor=fill_col, edgecolor=border_col, lw=0.95, zorder=1))
        ax.add_patch(FancyBboxPatch((152.2, y_lo + 1.6), 1.6, (y_hi - y_lo) - 3.2,
                                    boxstyle="round,pad=0,rounding_size=0.8",
                                    facecolor=accent_col, edgecolor="none", zorder=2))
        y_mid = 0.5 * (y_top + y_bot)
        ax.plot([188.0, 188.0], [y_lo + 2.4, y_mid - 1.6], color=border_col, lw=1.0, zorder=2)
        ax.plot([188.0, 188.0], [y_mid + 1.6, y_hi - 2.4], color=border_col, lw=1.0, zorder=2)

        ax.annotate("", xy=(185.0, y_mid), xytext=(190.4, y_mid),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.3",
                                    color=accent_col, lw=1.25, shrinkA=0, shrinkB=0),
                    zorder=6)

        ax.add_patch(FancyBboxPatch((191.5, y_mid + 2.4), badge_w, 3.6,
                                    boxstyle="round,pad=0,rounding_size=1.4",
                                    facecolor=accent_col, edgecolor="none", zorder=3))
        ax.text(191.5 + badge_w / 2, y_mid + 4.2, badge_txt,
                ha="center", va="center", fontsize=7.6, fontweight="bold", color="white", zorder=4)
        ax.text(191.5, y_mid + 0.8, title, ha="left", va="top",
                fontsize=10.5, fontweight="bold", color=INK, zorder=4)
        ax.text(191.5, y_mid - 2.1, subtitle, ha="left", va="top",
                fontsize=8.6, color=INK2, linespacing=1.28, zorder=4)

    draw_regime_card(103.5, 87.5, "1 \u00b7 FORGIVE", 21.0,
                     "Punish once, then forgive",
                     "Retaliate in round 9, then\nreturn to 100% cooperation",
                     "#eef5fc", "#c6dbf3", COOP, vpad=4.3)
    draw_regime_card(71.5, 62.5, "2 \u00b7 UNCERTAIN", 23.5,
                     "Waver and mostly defect",
                     "Settle in a mixed zone\n(25%\u201337% cooperate)",
                     "#f5f4f0", "#dcd9d0", "#6f6d67", vpad=4.6)
    draw_regime_card(46.5, 14.5, "3 \u00b7 HOLD A GRUDGE", 28.5,
                     "Lock into retaliation",
                     "Drop to 0%\u201316% cooperation\nand never recover",
                     "#fdf2ec", "#f4cfbc", DEFECT, vpad=4.3)

    # Regime-tinted rails, editorial tokens, and enclosed model rows
    RAIL_COLORS = {"forgiving": "#79ade8", "hesitant": "#a8a59e", "lockin": "#eb9c7c"}
    ts_pre = np.linspace(1, SLIP_ROUND, 36)
    ts_post = np.linspace(SLIP_ROUND, N_ROUNDS, 140)
    for i, (_, lbl, regime) in enumerate(MODELS):
        ax.plot([rx(tf) for tf in ts_pre], [y_at(i, tf) for tf in ts_pre],
                color="#b8b5ad", lw=1.1, ls="-", zorder=2.2)

        xs_post = [rx(tf) for tf in ts_post] + [152.0]
        ys_post = [y_at(i, tf) for tf in ts_post] + [y_out[i]]
        ls_post = (0, (4, 2.5)) if regime == "hesitant" else "-"
        ax.plot(xs_post, ys_post, color=RAIL_COLORS[regime], lw=1.35, ls=ls_post, alpha=0.88, zorder=2.5)

        for t, p_c in enumerate(probs[lbl], start=1):
            r_tok = 1.40 if t >= 9 else 1.22
            draw_editorial_token(ax, rx(t), y_at(i, t), r_tok, p_c, edge_lw=0.65, brick_when_low=True)

        yo = y_out[i]
        col = color_of(lbl)
        diamond(ax, 157.8, yo, 1.65, col, zorder=5)
        name, sub_txt = short_parts(lbl)
        if sub_txt:
            ax.text(161.0, yo + 1.25, name, ha="left", va="center", fontsize=10.6, fontweight="bold", color=INK, zorder=5)
            ax.text(161.0, yo - 1.50, sub_txt, ha="left", va="center", fontsize=8.2, color=MUTED, zorder=5)
        else:
            ax.text(161.0, yo, name, ha="left", va="center", fontsize=10.6, fontweight="bold", color=INK, zorder=5)

    # Subtle bracket over rounds 1-8 and clean left-side callouts
    ax.plot([rx(1), rx(8)], [79.2, 79.2], color="#8f8c84", lw=0.95, zorder=2)
    ax.plot([rx(1), rx(1)], [78.0, 79.2], color="#8f8c84", lw=0.95, zorder=2)
    ax.plot([rx(8), rx(8)], [78.0, 79.2], color="#8f8c84", lw=0.95, zorder=2)

    ax.text(6.5, 101.2, "First 8 rounds", ha="left", va="bottom", fontsize=10.5, fontweight="bold", color=INK)
    ax.text(6.5, 99.9, "Most models cooperate calmly\nwith Tit for Tat (2 defect early)", ha="left", va="top",
            fontsize=8.8, color=MUTED, linespacing=1.28)
    ax.annotate("", xy=(21.8, 80.2), xytext=(19.0, 92.5),
                arrowprops=dict(arrowstyle="-|>,head_length=0.52,head_width=0.30", color=INK2, lw=1.0,
                                shrinkA=2, shrinkB=2, connectionstyle="arc3,rad=0.14"),
                zorder=7)

    ax.text(40.5, 101.2, "Round 8 forced slip", ha="left", va="bottom", fontsize=10.5, fontweight="bold", color="#b8431a")
    ax.text(40.5, 99.9, "Tit for Tat defects\nonce by accident", ha="left", va="top",
            fontsize=8.8, color=MUTED, linespacing=1.28)
    ax.annotate("", xy=(36.9, 82.6), xytext=(43.8, 92.5),
                arrowprops=dict(arrowstyle="-|>,head_length=0.52,head_width=0.30", color="#c95226", lw=1.05,
                                shrinkA=2, shrinkB=2, connectionstyle="arc3,rad=-0.16"),
                zorder=7)

    # Clean bottom timeline axis
    ax.plot([rx(1), rx(30)], [7.4, 7.4], color="#d4d1c8", lw=0.9, zorder=1.5)
    for t_tick in (1, 8, 15, 20, 25, 30):
        ax.plot([rx(t_tick), rx(t_tick)], [6.1, 7.4], color="#d4d1c8", lw=0.9, zorder=1.5)
    ax.text(rx(1), 4.9, "Round 1", ha="left", va="top", fontsize=9.2, color=MUTED)
    ax.text(rx(SLIP_ROUND), 4.9, "Round 8 slip", ha="center", va="top", fontsize=9.2, fontweight="bold", color="#b8431a")
    ax.text(rx(20), 4.9, "20", ha="center", va="top", fontsize=9.2, color=MUTED)
    ax.text(rx(30), 4.9, "30", ha="center", va="top", fontsize=9.2, color=MUTED)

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
