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
CLASSIC_STYLE = dict(color="#3d3c39", lw=1.5, ls=(0, (1, 1.6)))   # thin dotted dark: the matched classics


def classic_of(model):
    """The field player a model plays like, or None (Forgiver, or Sol between Tit for Tat and GRIM)."""
    return CLASSIC_PLAYER.get(PLAYS_LIKE.get(model, ""))
