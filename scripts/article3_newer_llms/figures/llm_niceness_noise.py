"""Are the newer LLMs actually nice? Niceness by memory depth paired with cooperation under tournament noise.

Left panel: Axelrod niceness across memory-1, memory-2, and memory-3 (exact probability of never defecting first over
63 mutual-cooperation rounds, computed directly from elicited move probabilities). Highlights how Llama 3.3 70B flips
from nice at memory-1 to nasty at memory-2 and memory-3.
Right panel: Overall tournament cooperation rate across 0%, 1%, and 5% noise against the field in field_dir
(make_all.sh passes field_313_fable), comparing headline LLMs against Tit for Tat, Grudger (GRIM), and Always Defect.

Usage:
    python3 llm_niceness_noise.py data_dir field_dir out.png [--dpi=200]

Each footnote starts at its own panel's left edge, and the title and subtitle span the chart's full width (Amin's doc
comment, 18 Dec 2026).
"""
import sys
from pathlib import Path
import pandas as pd
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))
import paths  # noqa: E402
paths.add_to_path(paths.SCRIPTS_SHARED_FIGURES)
from style import (setup, plt, INK, INK2, MUTED, LINE, GREY, COOP, DEFECT, TFT, header, bw,  # noqa: E402
                   color_of, label_short, diamonds, tft_line, twin_line, end_labels, justify)

DATA3 = Path(sys.argv[1])
FIELD = Path(sys.argv[2])
out = sys.argv[3]
DPI = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--dpi=")), 200))

m1 = pd.concat([pd.read_csv(DATA3 / "new_llm_memory1.csv"),
                pd.read_csv(DATA3 / "late_llm_memory1.csv")], ignore_index=True)
m2 = pd.concat([pd.read_csv(DATA3 / "new_llm_memory2.csv"),
                pd.read_csv(DATA3 / "late_llm_memory2.csv")], ignore_index=True)
m3 = pd.concat([pd.read_csv(DATA3 / "new_llm_memory3.csv"),
                pd.read_csv(DATA3 / "late_llm_memory3.csv")], ignore_index=True)

s0 = pd.read_csv(FIELD / "standard_summary.csv").set_index("Name")
s1 = pd.read_csv(FIELD / "noise1_summary.csv").set_index("Name")
s5 = pd.read_csv(FIELD / "noise5_summary.csv").set_index("Name")
N_OPP = len(s0)

# Ordered top-to-bottom cleanly for readability in Panel A
MODELS = [
    ("claude-opus-5-5", "Claude Opus 5.5", 2),
    ("claude-fable-5-2", "Claude Fable 5.2", 2),
    ("gpt-6.3-astra", "GPT-6.3 Astra", 2),
    ("gemini-2.5-pro-rerun", "Gemini 2.5 Pro (2026 rerun)", 1),
    ("gpt-6.1-sol", "GPT-6.1 Sol", 2),
    ("claude-sonnet-5-5-xhigh", "Claude Sonnet 5.5 (effort xhigh)", 2),
    ("gpt-6.1-terra", "GPT-6.1 Terra", 2),
    ("claude-haiku-5-5", "Claude Haiku 5.5", 2),
    ("llama-3.3-70b-rerun", "Llama 3.3 70B (2026 rerun)", 2),
    ("gpt-6-luna", "GPT-6 Luna", 2),
    ("claude-sonnet-5-5", "Claude Sonnet 5.5", 2),
]

CLASSICS = [
    ("Tit for Tat", TFT, 1.0, 1.0, 1.0, GREY),
    ("Grudger (GRIM)", "k34r", 1.0, 1.0, 1.0, color_of("Claude Haiku 5.5")),
    ("Always Defect", "Defector", 0.0, 0.0, 0.0, color_of("Claude Sonnet 5.5")),
]


def nice_probs(mid, lbl):
    """Exact P(never strikes first over 63 mutual rounds) for memory-1, memory-2, memory-3."""
    row1 = m1[m1.label == lbl]
    p_m1 = float(row1.iloc[0].p0) * (float(row1.iloc[0].CC) ** 62) if not row1.empty else None

    sub2 = m2[m2.model == mid]
    if sub2.empty:
        p_m2 = None
    else:
        t2 = sub2.set_index(["scenario", "prev2", "prev1"]).p_C
        # Pandas indexes NaN when prev2/prev1 are empty; look up robustly via dict
        d2 = {
            (str(r.scenario), "" if pd.isna(r.prev2) else str(r.prev2), "" if pd.isna(r.prev1) else str(r.prev1)): float(r.p_C)
            for r in sub2.itertuples(index=False)
        }
        p_m2 = d2[("round1", "", "")] * d2[("round2", "", "CC")] * (d2[("later", "CC", "CC")] ** 61)

    sub3 = m3[m3.model == mid]
    if sub3.empty:
        p_m3 = None
    else:
        d3 = {
            (
                str(r.scenario),
                "" if pd.isna(r.prev3) else str(r.prev3),
                "" if pd.isna(r.prev2) else str(r.prev2),
                "" if pd.isna(r.prev1) else str(r.prev1),
            ): float(r.p_C)
            for r in sub3.itertuples(index=False)
        }
        p_m3 = (
            d3[("round1", "", "", "")]
            * d3[("round2", "", "", "CC")]
            * d3[("round3", "", "CC", "CC")]
            * (d3[("later", "CC", "CC", "CC")] ** 60)
        )
    return p_m1, p_m2, p_m3


def field_name(lbl, mem):
    return ("LLM: " if mem == 1 else f"LLM-m{mem}: ") + lbl


def coop_track(name):
    return [float(s0.loc[name, "cooperation_rate"]) * 100,
            float(s1.loc[name, "cooperation_rate"]) * 100,
            float(s5.loc[name, "cooperation_rate"]) * 100]


nice_rows = []
for mid, lbl, head_mem in MODELS:
    p1, p2, p3 = nice_probs(mid, lbl)
    tr = coop_track(field_name(lbl, head_mem))
    nice_rows.append((mid, lbl, head_mem, p1, p2, p3, tr))
    print(f"{lbl:34s} nice(63)=({p1},{p2},{p3}) coop(0/1/5%)={[round(x, 1) for x in tr]}")

setup()
W, H = 13.4, 8.3
fig = plt.figure(figsize=(W, H))
LEFT_A, RIGHT_A = 0.215, 0.445
LEFT_B, RIGHT_B = 0.515, 0.790
BOTTOM = 0.145

# The title and subtitle run the full width of the chart (Amin's doc comment, 18 Dec 2026): header() only reserves
# their space here, and they are drawn at the end, once the chart's right edge (its end labels) is known.
HEAD_X = 0.03
TITLE = "Nice first moves do not guarantee cooperation under noise"
SUB = (f"Left shows exact probability of never defecting first over 63 mutual rounds across memory depths; "
       f"right tracks overall cooperation across all {N_OPP} opponents as tournament noise rises.")
top = header(
    fig, HEAD_X, " ", " \n \n",   # room for the larger title and the subtitle drawn at the end
    [("m1", INK2, "memory-1"),
     ("m2", INK2, "memory-2 (headline)"),
     ("tft", GREY, "Tit for Tat"),
     ("twin", INK2, "Grudger / Always Defect")],
    pad=0.52,
)

# ---------------- PANEL A: Niceness across memory depths ----------------
ax_a = fig.add_axes([LEFT_A, BOTTOM, RIGHT_A - LEFT_A, top - BOTTOM])
bw(ax_a, x_grid=False, y_grid=False)

n_total = len(nice_rows) + len(CLASSICS) + 0.5  # gap before classics
y_pos = []
for i in range(len(nice_rows)):
    y_pos.append(i)
for j in range(len(CLASSICS)):
    y_pos.append(len(nice_rows) + 0.65 + j)

ax_a.set_xlim(-0.62, 2.55)
ax_a.set_ylim(max(y_pos) + 0.7, -0.75)
ax_a.set_xticks([0, 1, 2])
ax_a.set_xticklabels(["m1", "m2", "m3"], fontsize=10.5, fontweight="bold", color=INK2)
ax_a.set_yticks(y_pos)
y_labels = [label_short(r[1]) if r[1] != "Gemini 2.5 Pro (2026 rerun)" else "Gemini 2.5 Pro (m1)" for r in nice_rows]
y_labels += [c[0] for c in CLASSICS]
ax_a.set_yticklabels(y_labels, fontsize=10.2, color=INK)
ax_a.tick_params(axis="y", length=0, pad=8)
ax_a.set_title("Axelrod niceness by memory depth", fontsize=11.5, fontweight="bold", color=INK, pad=10)

# Horizontal divider before classics and subtle highlight on Llama 3.3 70B memory flip
llama_idx = next(i for i, r in enumerate(nice_rows) if r[0] == "llama-3.3-70b-rerun")
ax_a.axhspan(llama_idx - 0.44, llama_idx + 0.44, facecolor="#fdf4ef", edgecolor="none", zorder=0)
ax_a.axhline(len(nice_rows) - 0.18, color=LINE, lw=1.0, zorder=1)


def draw_pill(ax, cx, cy, p):
    if p is None:
        ax.text(cx, cy, "—", ha="center", va="center", fontsize=10, color=MUTED)
        return
    pct = int(round(p * 100))
    if p >= 0.999:
        bg, fg, txt, bold = "#2a78d6", "white", "100%", True
    elif p >= 0.80:
        bg, fg, txt, bold = "#dce9f8", "#1e5394", f"{pct}%", True
    else:
        bg, fg, txt, bold = DEFECT, "white", f"{pct}%", True
    w, h = 0.72, 0.56
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.14",
                                facecolor=bg, edgecolor="none", zorder=3))
    ax.text(cx, cy, txt, ha="center", va="center", fontsize=9.8, color=fg,
            fontweight="bold" if bold else "normal", zorder=4)


for i, (mid, lbl, head_mem, p1, p2, p3, _) in enumerate(nice_rows):
    y = y_pos[i]
    # Color swatch dot at left edge of Panel A
    ax_a.scatter([-0.46], [y], s=42, marker="D", color=color_of(lbl), edgecolor="white", lw=0.8,
                 clip_on=False, zorder=5)
    for col_x, p in enumerate((p1, p2, p3)):
        draw_pill(ax_a, col_x, y, p)

for j, (cname, _, p1, p2, p3, col) in enumerate(CLASSICS):
    y = y_pos[len(nice_rows) + j]
    for col_x, p in enumerate((p1, p2, p3)):
        draw_pill(ax_a, col_x, y, p)

fig.text(LEFT_A, 0.025,   # under its own panel (Amin's doc comment, 18 Dec 2026)
         "Left pills mark blue as strictly nice (100%),\n"
         "pale blue as 98%, and orange as nasty (0-3%).",
         fontsize=9.2, color=MUTED, linespacing=1.35)

# ---------------- PANEL B: Cooperation rate across noise ----------------
ax_b = fig.add_axes([LEFT_B, BOTTOM, RIGHT_B - LEFT_B, top - BOTTOM])
bw(ax_b, x_grid=True, y_grid=True)

XS = [0, 1, 2]
ax_b.set_xlim(-0.18, 2.18)
ax_b.set_ylim(-4, 102)
ax_b.set_xticks(XS)
ax_b.set_xticklabels(["No noise\n(0%)", "1% noise", "5% noise"], fontsize=10.5, color=INK2)
ax_b.set_ylabel("Overall cooperation rate (%)", fontsize=11, fontweight="bold", color=INK2)
ax_b.set_title("Cooperation rate as noise rises", fontsize=11.5, fontweight="bold", color=INK, pad=10)

# Classics first
tft_tr = coop_track(TFT)
tft_line(ax_b, XS, tft_tr, zorder=3)
entries = [{"y": tft_tr[-1], "name": f"Tit for Tat  {round(tft_tr[-1])}%", "value": None,
            "kind": "tft", "color": GREY, "ink": INK2}]

grudger_tr = coop_track("k34r")
twin_line(ax_b, XS, grudger_tr, color_of("Claude Haiku 5.5"), lw=2.1, zorder=3)
entries.append({"y": grudger_tr[-1], "name": f"Grudger  {round(grudger_tr[-1])}%", "value": None,
                "kind": "twin", "color": color_of("Claude Haiku 5.5"), "ink": MUTED})

defect_tr = coop_track("Defector")
twin_line(ax_b, XS, defect_tr, color_of("Claude Sonnet 5.5"), lw=2.1, zorder=3)
entries.append({"y": defect_tr[-1], "name": f"Always Defect  {round(defect_tr[-1])}%", "value": None,
                "kind": "twin", "color": color_of("Claude Sonnet 5.5"), "ink": MUTED})

# Also show Llama 3.3 70B memory-1 (nice) dashed vs memory-2 (nasty) solid for the memory-shift comparison
llama_m1_tr = coop_track("LLM: Llama 3.3 70B (2026 rerun)")
ax_b.plot(XS, llama_m1_tr, color=color_of("Llama 3.3 70B (2026 rerun)"), lw=1.4, ls="--", alpha=0.85, zorder=3)
diamonds(ax_b, XS, llama_m1_tr, color_of("Llama 3.3 70B (2026 rerun)"), memory=1, s=42, zorder=4)
entries.append({
    "y": llama_m1_tr[-1] - 0.5,
    "name": f"Llama m1 (nice)  {round(llama_m1_tr[-1])}%",
    "value": None,
    "kind": "m1",
    "color": color_of("Llama 3.3 70B (2026 rerun)"),
})

for mid, lbl, head_mem, p1, p2, p3, tr in nice_rows:
    col = color_of(lbl)
    lw = 2.5 if lbl in ("Claude Opus 5.5", "Claude Fable 5.2", "GPT-6.3 Astra", "Llama 3.3 70B (2026 rerun)") else 1.85
    ax_b.plot(XS, tr, color=col, lw=lw, zorder=4)
    diamonds(ax_b, XS, tr, col, memory=head_mem, s=56 if lw > 2 else 46, zorder=5)
    short = "Gemini 2.5 Pro" if lbl.startswith("Gemini") else ("Llama m2 (nasty)" if lbl.startswith("Llama") else label_short(lbl))
    entries.append({
        "y": tr[-1],
        "name": f"{short}  {round(tr[-1])}%",
        "value": None,
        "kind": f"llm{head_mem}",
        "color": col,
        "bold": lbl in ("Claude Opus 5.5", "Claude Fable 5.2", "GPT-6.3 Astra", "Llama 3.3 70B (2026 rerun)"),
    })

end_labels(ax_b, 2, entries, fontsize=9.4, pad=0.14, key=0.25, line=1.24)

fig.text(LEFT_B, 0.025,
         "Right solid lines use memory-2 (Gemini uses memory-1).\n"
         "Dashed green shows Llama 3.3 70B memory-1 (nice).",
         fontsize=9.2, color=MUTED, linespacing=1.35)

# the header, now that the chart's width is known: the title is sized to span it (16.5 to 28 pt), and the subtitle is
# wrapped and justified at the same width
r = fig.canvas.get_renderer()
span = fig.get_tightbbox(r).x1 - HEAD_X * W   # inches, from the header's left edge to the chart's right edge


def wide(txt, pt, weight="normal"):
    """Width in inches of txt as this figure draws it."""
    t = fig.text(0, 0, txt, fontsize=pt, fontweight=weight)
    w = t.get_window_extent(r).width / fig.dpi
    t.remove()
    return w


title_pt = min(28.0, max(16.5, 16.5 * span / wide(TITLE, 16.5, "bold")))
fig.text(HEAD_X, 1 - 0.62 / H, TITLE, fontsize=title_pt, fontweight="bold", color=INK, va="baseline")
SUB_PT = 12.5
for i, line in enumerate(justify(SUB, span, SUB_PT, fig.dpi)):   # wrapped at the full width, every line but the last
    for word, x in line:                                          # spread to it, as in a justified paragraph
        fig.text(HEAD_X + x / W, 1 - (0.80 + 0.235 * i) / H, word, fontsize=SUB_PT, color=MUTED, va="top")

fig.savefig(out, dpi=DPI, bbox_inches="tight", pad_inches=0.15)
plt.close(fig)
