"""Shared look for the Article 2 figures, copied from Article 1 (scripts/article1_figures/sse_math_p.py, payoffs.py,
old_model_on_new.py): DejaVu Sans, white paper, ink text, blue = cooperate, orange = defect,
circle = cooperate, square = defect, Player 1 filled, Player 2 in outline.

The five LLM strategies get one identity colour each, kept the same in every figure. Blue and orange are left out
because they mean cooperate and defect. The set was checked with the dataviz skill's validate_palette.js
(--pairs all, light): it passes, with a CVD pair in the 6-8 band (magenta vs aqua) and three colours under 3:1
contrast, so every LLM mark is also drawn as a diamond and labelled by name in ink."""
import warnings, logging
warnings.filterwarnings("ignore"); logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon

INK, INK2, MUTED, LINE, GRID = "#1b1b1b", "#3d3c39", "#6b6a66", "#c9c8c3", "#e6e5e1"
COOP, DEFECT, FIELD = "#2a78d6", "#eb6834", "#c9c8c3"

# name in the results files -> (short label, closest classic, colour)
LLMS = {
    "LLM: Llama 3.3 70B":   ("Llama 3.3 70B",   "close to Generous Tit for Tat", "#1baf7a"),
    "LLM: GPT-4o":          ("GPT-4o",          "GRIM",                          "#eda100"),
    "LLM: Claude Sonnet 4": ("Claude Sonnet 4", "Forgiver",                      "#6250d6"),
    "LLM: GPT-5":           ("GPT-5",           "between WSLS and Forgiver",     "#e87ba4"),
    "LLM: Gemini 2.5 Pro":  ("Gemini 2.5 Pro",  "close to Win-Stay Lose-Shift",  "#008300"),
}
TFT = "k92r"   # Tit for Tat: Anatol Rapoport's 1980 Fortran entry in Knight et al.'s field


def setup():
    plt.rcParams.update({"font.family": ["DejaVu Sans"], "savefig.facecolor": "white", "figure.facecolor": "white"})


def axes_style(ax):
    ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(LINE)
    ax.tick_params(colors=MUTED, labelsize=11)


def titles(fig, x, y, title, sub, gap=0.012):
    """Title with its subtitle underneath; gap is the space between them, as a fraction of the figure height."""
    fig.text(x, y, title, fontsize=16, fontweight="bold", color=INK, va="bottom")
    fig.text(x, y - gap, sub, fontsize=11, color=MUTED, linespacing=1.4, va="top")


def diamond(ax, x, y, r, color, **kw):
    """A strategy marker (diamonds, as in Article 1's strategy cube, so they are not read as moves)."""
    ax.add_patch(Polygon([(x, y + r), (x + r, y), (x, y - r), (x - r, y)], closed=True, facecolor=color,
                         edgecolor=kw.pop("edgecolor", "white"), lw=kw.pop("lw", 0), **kw))


def move(ax, x, y, mv, r, player, pt, lw=1.8):
    """Circle = cooperate, square = defect. Player 1 filled, Player 2 an ink outline (as in payoffs.py)."""
    if player == 2:
        r -= lw * pt / 2
        kw = dict(facecolor="white", edgecolor=INK, lw=lw, zorder=3)
    else:
        kw = dict(facecolor=COOP if mv == "C" else DEFECT, edgecolor="none", zorder=3)
    if mv == "C":
        ax.add_patch(Circle((x, y), r, **kw))
    else:
        s = 0.88 * r
        ax.add_patch(Rectangle((x - s, y - s), 2 * s, 2 * s, joinstyle="miter", **kw))


# Part 2 labels: every model we elicited carries its effort setting in its name (TRACKER.md in
# scripts/llm_strategy_elicitation). Keys are the model names in the results files (without "LLM-mN: ").
SHORTNAME = {"Claude Sonnet 5.5 (effort xhigh)": "Claude Sonnet 5.5", "Gemini 2.5 Pro (2026 rerun)": "Gemini 2.5 Pro",
             "Llama 3.3 70B (2026 rerun)": "Llama 3.3 70B"}
EFFORT = {"Claude Opus 5.5": "medium effort", "Claude Sonnet 5.5": "high effort", "Claude Sonnet 5.5 (effort xhigh)": "xhigh effort",
          "Claude Haiku 5.5": "medium effort", "GPT-6.1 Sol": "default effort", "GPT-6.1 Terra": "default effort",
          "GPT-6 Luna": "default effort", "Gemini 2.5 Pro (2026 rerun)": "default thinking",
          "Llama 3.3 70B (2026 rerun)": "no thinking"}


def label(model, sep=" "):
    """'Opus 5.5 (medium effort)': the short name and the effort setting of a model we elicited."""
    return "%s%s(%s)" % (SHORTNAME.get(model, model), sep, EFFORT[model])


# How each model was asked (scripts/llm_strategy_elicitation/TRACKER.md): effort / reasoning setting and the share of
# calls in which the model actually thought (more than 5 output tokens). Shown as a note on the Part 2 figures.
def label_short(model):
    """The line charts' end labels: 'Opus 5.5 (medium)', 'GPT-6.1 Sol (default)'."""
    name = SHORTNAME.get(model, model).replace("Claude ", "")
    return "%s (%s)" % (name, EFFORT[model].replace(" effort", ""))


# share of calls in which each model thought (TRACKER.md: more than 5 output tokens)
THOUGHT = {"Claude Opus 5.5": "thought in 84-89% of calls", "Claude Sonnet 5.5": "thought in 0% of calls",
           "Claude Haiku 5.5": "thought in 0-7% of calls", "Claude Sonnet 5.5 (effort xhigh)": "thought in 80-100% of calls",
           "GPT-6.1 Sol": "reasoned in 54-61% of calls", "GPT-6.1 Terra": "reasoned in 97-100% of calls",
           "GPT-6 Luna": "reasoned in 100% of calls", "Gemini 2.5 Pro (2026 rerun)": "temperature 0",
           "Llama 3.3 70B (2026 rerun)": "temperature 0"}


def effort_note(models, width=150, pal=False):
    """A note for the models a chart shows: what the effort in their labels means and how often they thought."""
    import textwrap
    parts = ["%s: %s" % (label(m), THOUGHT[m]) for m in models if m in THOUGHT]
    claude = any(m.startswith("Claude") for m in models)
    gpt = any(m.startswith("GPT-6") for m in models)
    head = "Effort is each API's default unless it says xhigh" if claude or gpt else "Settings"
    if claude:
        head += "; Claude models decide for themselves whether to think"
    text = head + ". " + "; ".join(parts) + "."
    if pal:
        text += " Pal et al.'s rows: the paper's settings (temperature 0, except GPT-5 at reasoning effort high; their Table S1)."
    return "\n".join(textwrap.wrap(text, width))


def theme_minimal(ax):
    """ggplot2's theme_minimal: no panel border, axis lines or tick marks; major and minor gridlines in grey92
    (minor ones half as wide); axis text in grey30."""
    from matplotlib.ticker import AutoMinorLocator
    for s in ax.spines.values(): s.set_visible(False)
    ax.xaxis.set_minor_locator(AutoMinorLocator(2)); ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.grid(which="major", color="#ebebeb", lw=1.0); ax.grid(which="minor", color="#ebebeb", lw=0.5)
    ax.set_axisbelow(True)
    ax.tick_params(which="both", length=0, colors="#4d4d4d", labelsize=11)


def theme_bw(ax, minor_x=True, minor_y=True):
    """ggplot2's theme_bw: white panel with a thin grey20 border all round, grey92 major and minor gridlines (minor
    ones half as wide), short grey20 tick marks, axis text in grey30."""
    from matplotlib.ticker import AutoMinorLocator
    for s in ax.spines.values(): s.set_visible(True); s.set_color("#333333"); s.set_linewidth(0.8)
    if minor_x: ax.xaxis.set_minor_locator(AutoMinorLocator(2))     # a discrete axis has no minor gridlines in ggplot
    if minor_y: ax.yaxis.set_minor_locator(AutoMinorLocator(2))
    ax.grid(which="major", color="#ebebeb", lw=1.0); ax.grid(which="minor", color="#ebebeb", lw=0.5)
    ax.set_axisbelow(True)
    ax.tick_params(which="major", length=4, width=0.8, color="#333333", labelcolor="#4d4d4d", labelsize=11)
    ax.tick_params(which="minor", length=0)


# The classic strategy each chatbot strategy plays like (the article's "plays like" names), and the player that stands
# for it in Knight et al.'s field. Tit for Tat (k92r) is the main reference on every chart and is drawn anyway.
# Forgiver (1, 0, 1, 1) has no player in the field: the library's "Forgiver" is a different rule.
CLASSIC_PLAYER = {"Grudger (GRIM)": "k34r", "GTFT": "GTFT: 0.33", "WSLS": "Win-Stay Lose-Shift",
                  "Always Defect": "Defector", "Tit for Tat": "k92r"}
CLASSIC_NAMES = list(CLASSIC_PLAYER.values())
# keys: Pal et al.'s players by their results name; our models by their model name (without "LLM-mN: ")
PLAYS_LIKE = {"LLM: Llama 3.3 70B": "GTFT", "LLM: GPT-4o": "Grudger (GRIM)", "LLM: Claude Sonnet 4": "Forgiver",
              "LLM: GPT-5": "WSLS", "LLM: Gemini 2.5 Pro": "WSLS",
              "Llama 3.3 70B": "GTFT", "GPT-4o": "Grudger (GRIM)", "Claude Sonnet 4": "Forgiver", "GPT-5": "WSLS",
              "Gemini 2.5 Pro": "WSLS",
              "Claude Opus 5.5": "Forgiver", "Claude Sonnet 5.5": "Always Defect", "Claude Haiku 5.5": "Grudger (GRIM)",
              "Claude Sonnet 5.5 (effort xhigh)": "Grudger (GRIM)", "GPT-6.1 Sol": "between Tit for Tat and GRIM",
              "GPT-6.1 Terra": "Grudger (GRIM)", "GPT-6 Luna": "Always Defect",
              "Llama 3.3 70B (2026 rerun)": "WSLS", "Gemini 2.5 Pro (2026 rerun)": "Forgiver"}

# Paired colours (Amin, 2026-12-02): a chatbot and the classic it plays like share a colour; the chatbot is a solid line
# (or filled diamond), the classic is dotted. Pal et al.'s five keep their LLMS colours. The newer models take a colour
# from their classic's family (GRIM: ambers, Always Defect: maroon); Haiku is a darker amber than Terra because both
# are lines on the same chart. Models with no single classic in the field (Forgiver, Sol) stay dark grey or ink.
NEW_COLOR = "#3d3c39"
PAIR_COLOR = {"Claude Haiku 5.5": "#8f5b00", "GPT-6.1 Terra": "#eda100", "Claude Sonnet 5.5 (effort xhigh)": "#eda100",
              "Claude Sonnet 5.5": "#8c1d40", "GPT-6 Luna": "#8c1d40",
              "Llama 3.3 70B (2026 rerun)": "#1baf7a", "Gemini 2.5 Pro (2026 rerun)": "#008300"}


def color_of(model):
    """A chatbot's colour, which its classic shares."""
    if model in LLMS: return LLMS[model][2]
    if "LLM: " + model in LLMS: return LLMS["LLM: " + model][2]
    return PAIR_COLOR.get(model, NEW_COLOR)


def dotted_line(ax, xs, ys, colors, lw=4.0, turn=None, **kw):
    """A classic's line: round dots in its chatbot's colour. Shared by several chatbots, the dots take turns between
    their colours. Each dot has a white edge, so it shows as a bead where it runs along the chatbot's own line. turn=(i, n) draws one colour only, in the i-th of n turns, so that the dots
    of separate lines that nearly coincide fall between each other."""
    from matplotlib.patheffects import withStroke
    n = turn[1] if turn else len(colors)
    for i, c in enumerate(colors, start=turn[0] if turn else 0):
        ax.plot(xs, ys, color=c, lw=lw, ls=(2 * i, (0.01, 2 * n - 0.01)), dash_capstyle="round",
                path_effects=[withStroke(linewidth=lw + 1.8, foreground="white")], **kw)


def dotted_ring(ax, x, y, s, colors, lw=1.8, **kw):
    """A classic's mark on the charts without lines: a dotted ring in its chatbot's colour (or colours, in turns)."""
    n = len(colors)
    for i, c in enumerate(colors):
        ax.scatter([x], [y], s=s, facecolor="none", edgecolor=c, lw=lw,
                   linestyle=(1.8 * i, (1.0, 1.8 * n - 1.0)), **kw)


def ring_key(ax):
    """The legend entry for dotted_ring."""
    return ax.scatter([], [], s=130, facecolor="none", edgecolor=INK2, lw=1.6, linestyle=(0, (1.0, 0.8)))


def swatch(ax, x0, x1, y, kind, colors, lw=2.2):
    """The short line sample in front of an end label: solid (chatbot), dotted (classic) or dashed (Tit for Tat)."""
    if kind == "dotted":
        dotted_line(ax, [x0, x1], [y, y], colors, lw=3.2, clip_on=False, zorder=8)
    else:
        ax.plot([x0, x1], [y, y], color=colors[0], lw=lw, ls=(0, (4, 2)) if kind == "dashed" else "-",
                clip_on=False, zorder=8)


def classic_of(model):
    """The field player a model plays like, or None (Forgiver, or Sol between Tit for Tat and GRIM)."""
    return CLASSIC_PLAYER.get(PLAYS_LIKE.get(model, ""))


# Small panels (Amin, 2026-12-02: the charts were too crowded, so each chatbot is shown with only the one or two known
# strategies closest to it). One panel per chatbot: the chatbot solid, its classic dotted in the same colour, and
# Tit for Tat, the main reference, as a thin dashed grey line.
def panel_lines(panels, ticks, N, xlabel, title, sub, out, dpi=200, note=None, m1_match=False):
    """m1_match: the lines are memory-2 or -3, while PLAYS_LIKE matches memory-1 strategies, and the key says so.
    panels: dicts with name, like (text under the name), color, lines [(values, marker kind, width)] for the chatbot,
    classic (values or None), tft (values). Marker kinds: 'full', 'hollow', 'dot' (hollow with a dot)."""
    nc = 3; nr = -(-len(panels) // nc)
    W, H = 11, 2.3 + 2.95 * nr + (0.3 if note else 0)
    fig, axes = plt.subplots(nr, nc, figsize=(W, H), sharex=True, sharey=True, squeeze=False)
    bottom = (0.75 + (0.3 if note else 0)) / H
    fig.subplots_adjust(left=0.075, right=0.985, top=1 - 2.05 / H, bottom=bottom, wspace=0.09, hspace=0.42)
    lo = max([200] + [v + 10 for p in panels for s in [p["classic"] or [], p["tft"]] + [l[0] for l in p["lines"]] for v in s])
    xs = list(range(len(ticks)))
    rk = lambda v: "%d" % int(v + 0.5)
    for ax, p in zip(axes.ravel(), panels):
        col = p["color"]
        ax.plot(xs, p["tft"], color=MUTED, lw=1.2, ls=(0, (4, 3)), zorder=2)
        ends = []
        for v, kind, lw in p["lines"]:
            ax.plot(xs, v, color=col, lw=lw, zorder=3, solid_capstyle="round")
            ax.scatter(xs, v, s=60, marker="D", facecolor=col if kind == "full" else "white",
                       edgecolor="white" if kind == "full" else col, lw=1.2 if kind == "full" else 1.8, zorder=4)
            if kind == "dot": ax.scatter(xs, v, s=9, color=col, lw=0, zorder=5)
            ends.append([v[-1], True])
        if p["classic"]:
            dotted_line(ax, xs, p["classic"], [col], lw=3.4, zorder=6)
            ends.append([p["classic"][-1], False])
        # the last rank of each line, pushed apart where they would overlap
        ends.sort(); gap = lo * 0.085; pos = []
        for y, _ in ends: pos.append(max(y, pos[-1] + gap) if pos else y)
        over = max(0, pos[-1] - (lo - gap / 2)); pos = [y - over for y in pos]
        for (y, bot), yl in zip(ends, pos):
            ax.text(xs[-1] + 0.13 * xs[-1] / 2, yl, rk(y), ha="left", va="center", fontsize=10.5, color=INK if bot else INK2,
                    fontweight="bold" if bot else "normal", style="normal" if bot else "italic")
        ax.set_title(p["name"], fontsize=11.5, color=INK, fontweight="bold", loc="left", pad=21)
        ax.text(0, 1.03, p["like"], transform=ax.transAxes, fontsize=10, color=INK2, va="bottom")
        ax.set_ylim(lo, 1); ax.set_yticks([1, 50, 100, 150, 200])
        ax.set_xlim(-0.15 * xs[-1], xs[-1] * 1.22); ax.set_xticks(xs, ticks)
        theme_bw(ax, minor_x=False, minor_y=False); ax.tick_params(labelsize=10)
    for k, ax in enumerate(axes.ravel()):
        if k >= len(panels): ax.set_visible(False)
        elif k + nc >= len(panels): ax.tick_params(labelbottom=True)
    from matplotlib.lines import Line2D
    key = [Line2D([], [], color=INK2, lw=2.2, marker="D", ms=6, label="the chatbot (bold number)"),
           Line2D([], [], color=INK2, lw=3.4, ls=(0, (0.01, 1.99)), dash_capstyle="round", label="the known strategy its memory-1 version plays like" if m1_match else "the known strategy it plays like"),
           Line2D([], [], color=MUTED, lw=1.2, ls=(0, (4, 3)), label="Tit for Tat")]
    fig.legend(handles=key, loc="upper left", bbox_to_anchor=(0.068, 1 - 1.05 / H), ncol=3, frameon=False, fontsize=10.5)
    fig.supylabel(f"Mean rank out of {N} (1 = best)", fontsize=11.5, color=INK2, x=0.008)
    fig.supxlabel(xlabel, fontsize=11.5, color=INK2, y=(bottom * H - 0.62) / H)
    if note: fig.text(0.075, 0.08 / H, note, fontsize=9.5, color=MUTED, va="bottom")
    titles(fig, 0.075, 1 - 0.5 / H, title, sub, gap=0.08 / H)
    fig.savefig(out, dpi=dpi)


def plays_like(model):
    """The line under a panel's name."""
    like = PLAYS_LIKE[model]
    if like.startswith("between"): return like
    return "plays like " + like + (" (not in the field)" if like == "Forgiver" else "")


def panel_classic(model):
    """The player drawn dotted: the chatbot's classic, or Grudger for Sol, which sits between Tit for Tat and GRIM."""
    return CLASSIC_PLAYER["Grudger (GRIM)"] if PLAYS_LIKE[model].startswith("between") else classic_of(model)
