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


def titles(fig, x, y, title, sub, gap=0.012):
    """Title with its subtitle underneath; gap is the space between them, as a fraction of the figure height."""
    fig.text(x, y, title, fontsize=16, fontweight="bold", color=INK, va="bottom")
    fig.text(x, y - gap, sub, fontsize=11, color=MUTED, linespacing=1.4, va="top")


def justify(text, width, fontsize, dpi=200):
    """Break a paragraph into lines for justified setting, width inches wide. Returns the lines, each a list of
    (word, left edge in inches from the margin). Every line but the last is spread over the full width by widening the
    gaps between its words; the last line keeps the normal gap, as in a word processor."""
    from matplotlib.backends.backend_agg import RendererAgg
    from matplotlib.font_manager import FontProperties
    r, prop = RendererAgg(1, 1, dpi), FontProperties(family="DejaVu Sans", size=fontsize)
    wide = lambda t: r.get_text_width_height_descent(t, prop, False)[0] / dpi
    space = wide("a a") - wide("aa")
    lines, line, used = [], [], 0.0
    for word in (w for w in text.split(" ") if w):   # a no-break space (\u00a0) keeps two words together
        w = wide(word)
        if line and used + space + w > width:
            lines.append(line); line, used = [], 0.0
        used += (space if line else 0.0) + w
        line.append((word, w))
    lines.append(line)
    out = []
    for i, line in enumerate(lines):
        last = i == len(lines) - 1 or len(line) == 1
        gap = space if last else (width - sum(w for _, w in line)) / (len(line) - 1)
        x, placed = 0.0, []
        for word, w in line:
            placed.append((word, x)); x += w + gap
        out.append(placed)
    return out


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
          "GPT-6 Luna": "default effort", "GPT-6.3 Astra": "default effort", "Claude Fable 5.2": "high effort",
          "Gemini 2.5 Pro (2026 rerun)": "default thinking", "Llama 3.3 70B (2026 rerun)": "no thinking"}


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
           "GPT-6 Luna": "reasoned in 100% of calls", "GPT-6.3 Astra": "reasoned in 48-51% of calls",
           "Claude Fable 5.2": "thought in 90-95% of calls",
           "Gemini 2.5 Pro (2026 rerun)": "temperature 0", "Llama 3.3 70B (2026 rerun)": "temperature 0"}


def effort_note(models, width=150, pal=False):
    """A note for the models a chart shows: what the effort in their labels means and how often they thought."""
    import textwrap
    parts = ["%s (%s)" % (label(m), THOUGHT[m]) for m in models if m in THOUGHT]
    claude = any(m.startswith("Claude") for m in models)
    gpt = any(m.startswith("GPT-6") for m in models)
    head = "Effort is each API's default unless it says xhigh" if claude or gpt else "Settings"
    if claude:
        head += "; Claude models decide for themselves whether to think"
    text = head + ". " + "; ".join(parts) + "."
    if pal:
        text += " Pal et al.'s rows use the paper's settings (temperature 0, except GPT-5 at high reasoning effort, Table S1)."
    return "\n".join(textwrap.wrap(text, width))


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
              "LLM: GPT-5": "between WSLS and Forgiver", "LLM: Gemini 2.5 Pro": "WSLS",
              "Llama 3.3 70B": "GTFT", "GPT-4o": "Grudger (GRIM)", "Claude Sonnet 4": "Forgiver", "GPT-5": "between WSLS and Forgiver",
              "Gemini 2.5 Pro": "WSLS",
              "Claude Opus 5.5": "Forgiver", "Claude Sonnet 5.5": "Always Defect", "Claude Haiku 5.5": "Grudger (GRIM)",
              "Claude Sonnet 5.5 (effort xhigh)": "Grudger (GRIM)", "GPT-6.1 Sol": "between Tit for Tat and GRIM",
              "GPT-6.1 Terra": "Grudger (GRIM)", "GPT-6 Luna": "Always Defect",
              # GPT-6.3 Astra's memory-1 answers (1, 1, 0, 0.83, 0.01) are 0.18 from Tit for Tat (summed over the five
              # chances); the next closest are Generous Tit for Tat at 0.82 and GRIM at 0.84
              "GPT-6.3 Astra": "Tit for Tat",
              "Claude Fable 5.2": "Forgiver",   # memory-1 answers 1, 1, 0, 1, 1: Forgiver exactly, as Opus 5.5
              "Llama 3.3 70B (2026 rerun)": "between WSLS and Forgiver", "Gemini 2.5 Pro (2026 rerun)": "Forgiver"}

# Paired colours (Amin, 2026-12-02): a model and the known strategy it plays like share a colour; the model is a
# solid line (or a diamond), the known strategy is dotted. Pal et al.'s five keep their LLMS colours.
# GPT-6.3 Astra plays like Tit for Tat, which is the dashed grey line on every chart, so it has no dotted twin. Its
# navy is darker than the blue that means cooperate and was checked with the dataviz skill's validate_palette.js
# (--pairs all, light) against the colours it shares a chart with: 17.8 from Claude Sonnet 4's purple, 21.3 from
# GPT-6.1 Sol's teal, 16.5 from Opus 5.5's dark grey and 21.8 from the cooperate blue (15 is the floor).
# Claude Fable 5.2's purple (18 Dec 2026, same check, pair by pair) is at least 18.0 from every Part 2 colour with
# normal vision (Astra's navy) and at least 9.6 under colour blindness (the cooperate blue; 8 is the target).
NEW_COLOR = "#3d3c39"
PAIR_COLOR = {"Claude Haiku 5.5": "#7a4900", "GPT-6.1 Terra": "#eda100", "Claude Sonnet 5.5 (effort xhigh)": "#b5651d",
              "GPT-6.1 Sol": "#00798c", "Claude Sonnet 5.5": "#8c1d40", "GPT-6 Luna": "#c44e52",
              "GPT-6.3 Astra": "#1a2f8f",
              "Claude Fable 5.2": "#7b2cbf",
              "Llama 3.3 70B (2026 rerun)": "#1baf7a", "Gemini 2.5 Pro (2026 rerun)": "#008300"}
GREY = "#8a8985"   # Tit for Tat: one quiet dashed grey line on every chart
PARTNER_LABEL = {"k34r": "Grudger", "GTFT: 0.33": "Generous Tit for Tat", "Win-Stay Lose-Shift": "Win-Stay Lose-Shift",
                 "Defector": "Always Defect", "k92r": "Tit for Tat"}


def color_of(model):
    """A chatbot's colour, which the known strategy it plays like shares."""
    if model in LLMS: return LLMS[model][2]
    if "LLM: " + model in LLMS: return LLMS["LLM: " + model][2]
    return PAIR_COLOR.get(model, NEW_COLOR)


def classic_of(model):
    """The field player a model plays like, or None (Forgiver has no player; GPT-5 and Sol sit between two)."""
    return CLASSIC_PLAYER.get(PLAYS_LIKE.get(model, ""))


# On the line charts a known strategy is drawn next to a chatbot strategy only where the two are very similar: their
# mean ranks stay within this many places at all five game lengths without noise. Largest gaps, 307 players, memory-1:
# GPT-4o or Haiku and Grudger 1, Sonnet 5.5 (high effort) and Always Defect 1, Llama (Pal et al.) and Generous Tit for
# Tat 5, our Llama and Win-Stay Lose-Shift 5, Gemini and the same 7; too far: Luna 23, Sonnet 5.5 (xhigh) 46, Terra 58.
# Memory-2: GPT-4o 1, Sonnet 5.5 (high effort) 1 and Haiku 10 pass; every other memory-2 strategy is 25 or more away.
PARTNER_WITHIN = 10


def very_similar(ranks, partner_ranks):
    """True if two players' ranks, setting by setting, never differ by more than PARTNER_WITHIN places."""
    return max(abs(a - b) for a, b in zip(ranks, partner_ranks)) <= PARTNER_WITHIN


def plays_like(model):
    """The line under a model's name: 'plays like Grudger (GRIM)', 'between WSLS and Forgiver'."""
    like = PLAYS_LIKE[model]
    return like if like.startswith("between") else "plays like " + like


# ---- The calmer look of 2026-12-02 (Amin: "happy with the previous plots, they were just a bit busy") ----
# One grammar on every chart: a chatbot is a solid line with diamonds, the known strategy it plays like is a row of
# small dots in the same colour, Tit for Tat is a thin dashed grey line. Nothing else is drawn.
DOTS = (0, (0.01, 2.1))   # with a round cap: dots about two line widths apart


def bw(ax, x_grid=True, y_grid=True):
    """ggplot2's theme_bw with the major gridlines only."""
    theme_bw(ax, minor_x=False, minor_y=False)
    ax.grid(which="minor", visible=False)
    if not x_grid: ax.grid(axis="x", visible=False)
    if not y_grid: ax.grid(axis="y", visible=False)


def twin_line(ax, xs, ys, color, lw=2.3, **kw):
    """The known strategy a chatbot plays like: small round dots in the chatbot's colour. Each dot has a thin white
    edge, so the dots still show, as beads, where they run along the chatbot's own line."""
    from matplotlib.patheffects import withStroke
    return ax.plot(xs, ys, color=color, lw=lw, ls=DOTS, dash_capstyle="round",
                   path_effects=[withStroke(linewidth=lw + 1.3, foreground="white")], **kw)


def tft_line(ax, xs, ys, **kw):
    """Tit for Tat, the reference on every chart."""
    return ax.plot(xs, ys, color=GREY, lw=1.4, ls=(0, (5, 3)), **kw)


def diamonds(ax, xs, ys, color, memory=1, s=58, zorder=4):
    """A chatbot's points: filled = memory-1, hollow = memory-2, hollow with a dot = memory-3."""
    if memory == 1:
        ax.scatter(xs, ys, s=s, marker="D", color=color, edgecolor="white", lw=1.3, zorder=zorder)
    else:
        ax.scatter(xs, ys, s=s * 0.86, marker="D", facecolor="white", edgecolor=color, lw=1.9, zorder=zorder)
        if memory == 3:
            ax.scatter(xs, ys, s=s * 0.14, color=color, lw=0, zorder=zorder + 0.1)


def twin_ring(ax, x, y, color, s=150, lw=1.5, **kw):
    """The known strategy's mark on the charts without lines: a dotted ring in its chatbot's colour."""
    return ax.scatter([x], [y], s=s, facecolor="none", edgecolor=color, lw=lw, linestyle=(0, (1.0, 1.1)), **kw)


def sample(parent, x0, x1, y, kind, color, transform, lw=None):
    """A short sample for keys and end labels. kind: 'llm', 'llm2', 'llm3' (solid line with a filled, hollow or dotted
    diamond), 'line' (solid), 'twin' (dots), 'tft' (dashes), 'm1', 'm2', 'm3' (the diamond alone), 'ring' (the dotted
    ring), 'dot' (a field player)."""
    from matplotlib.lines import Line2D
    kw = dict(transform=transform, clip_on=False, zorder=8)
    xm = (x0 + x1) / 2
    if kind == "twin":
        parent.add_artist(Line2D([x0, x1], [y, y], color=color, lw=2.3, ls=DOTS, dash_capstyle="round", **kw))
    elif kind == "tft":
        parent.add_artist(Line2D([x0, x1], [y, y], color=color, lw=1.4, ls=(0, (5, 3)), **kw))
    elif kind == "ring":
        from matplotlib.patches import Ellipse
        f = parent if hasattr(parent, "dpi") else parent.figure
        rx, ry = 5.6 / 72 / f.get_size_inches()   # a 5.6 pt radius, whatever the transform's units
        if transform is not f.transFigure:           # axes fractions horizontally, data vertically
            pos = parent.get_position(); lo, hi = sorted(parent.get_ylim())
            rx, ry = rx / pos.width, ry / pos.height * (hi - lo)
        parent.add_artist(Ellipse((xm, y), 2 * rx, 2 * ry, facecolor="none", edgecolor=color, lw=1.5,
                                  linestyle=(0, (1.0, 1.1)), **kw))
    elif kind == "dot":
        parent.add_artist(Line2D([xm], [y], marker="o", ms=4.2, mfc=color, mec=color, ls="", **kw))
    else:
        if kind in ("llm", "llm1", "llm2", "llm3", "line"):
            parent.add_artist(Line2D([x0, x1], [y, y], color=color, lw=lw or 2.2, solid_capstyle="round", **kw))
        mk = dict(marker="D", ls="", transform=transform, clip_on=False, zorder=9)
        if kind in ("llm", "llm1", "m1"):
            parent.add_artist(Line2D([xm], [y], ms=6.6, mfc=color, mec="white", mew=1.0, **mk))
        elif kind in ("llm2", "llm3", "m2", "m3"):
            parent.add_artist(Line2D([xm], [y], ms=6.0, mfc="white", mec=color, mew=1.7, **mk))
            if kind in ("llm3", "m3"):
                parent.add_artist(Line2D([xm], [y], marker="o", ms=2.0, mfc=color, mec=color, ls="", transform=transform,
                                         clip_on=False, zorder=10))


def key_row(fig, x, y, items, fontsize=10.5, color=MUTED, gap=0.3, width=0.36, right=0.975):
    """A one-line key drawn with the marks themselves: items = (sample kind, colour, text). x, y and right are figure
    fractions; gap (between items) and width (of a line sample) are inches. The row always ends before right: the
    gaps close up first, then the type gets a little smaller."""
    r = fig.canvas.get_renderer(); W = fig.get_size_inches()[0]
    wide = lambda kind: width if kind in ("llm", "llm1", "llm2", "llm3", "line", "twin", "tft") else 0.2 if kind == "ring" else 0.14
    while True:
        probes = [fig.text(0, 0, text, fontsize=fontsize) for _, _, text in items]
        widths = [t.get_window_extent(r).width / fig.dpi for t in probes]
        for t in probes: t.remove()
        room = (right - x) * W - sum(wide(kind) + 0.08 for kind, _, _ in items) - sum(widths)
        fit = min(gap, room / max(len(items) - 1, 1))
        if fit >= 0.16 or fontsize <= 9: break
        fontsize -= 0.5
    for (kind, col, text), w_text in zip(items, widths):
        w = wide(kind)
        sample(fig, x, x + w / W, y, kind, col, fig.transFigure)
        fig.text(x + (w + 0.08) / W, y, text, fontsize=fontsize, color=color, va="center_baseline", ha="left")
        x += (w + 0.08 + w_text + max(fit, 0.1)) / W


def header(fig, x, title, sub, key=None, pad=0.24):
    """Title, subtitle (one or more lines) and an optional key row (see key_row), at fixed distances from the top
    edge whatever the figure's height. Returns the figure fraction where the panels should start; pad is the space
    left under the header, in inches."""
    H = fig.get_size_inches()[1]
    y = lambda inch: 1 - inch / H
    fig.text(x, y(0.52), title, fontsize=16.5, fontweight="bold", color=INK, va="baseline")
    fig.text(x, y(0.70), sub, fontsize=11.5, color=MUTED, va="top", linespacing=1.4)
    down = 0.70 + 0.224 * (sub.count("\n") + 1)
    if key:
        down += 0.21
        key_row(fig, x + 0.002, y(down), key)
    return y(down + pad)


def spread(vals, gap, lo=None, hi=None):
    """Label positions for values sorted ascending: as close to the values as they can be while staying gap apart.
    A run of crowded labels ends up centred on its values (least squares, by pooling neighbours that would overlap),
    so no label sits further from its line than it has to. lo and hi keep them inside the axis."""
    blocks = []   # [sum of (value - index * gap), count] for each run of labels that moves together
    for i, y in enumerate(vals):
        blocks.append([y - i * gap, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            total, count = blocks.pop()
            blocks[-1][0] += total; blocks[-1][1] += count
    out = []
    for total, count in blocks:
        first = len(out)
        out += [total / count + (first + j) * gap for j in range(count)]
    for i in range(len(out)):                      # push down from the top edge
        floor = lo if i == 0 else out[i - 1] + gap
        if floor is not None and out[i] < floor: out[i] = floor
    for i in reversed(range(len(out))):            # and up from the bottom edge
        ceil = hi if i == len(out) - 1 else out[i + 1] - gap
        if ceil is not None and out[i] > ceil: out[i] = ceil
    return out


def end_labels(ax, x_end, entries, fontsize=11.5, pad=0.17, key=0.3, line=1.5):
    """Direct labels right of the panel, in the order the lines end. entries: dicts with y (the line's last value),
    name, value (text after the name, or None), kind (a sample kind), color, and optionally bold, ink, lw. Each label
    has a short sample of its line in front; a thin leader joins it to the line's end where it had to move away.
    pad and key are inches; line is the spacing in text lines."""
    fig = ax.figure; r = fig.canvas.get_renderer()
    W, H = fig.get_size_inches(); pos = ax.get_position()
    aw, ah = pos.width * W, pos.height * H
    lo, hi = sorted(ax.get_ylim()); x0, x1 = ax.get_xlim()
    gap = fontsize * line / 72 * (hi - lo) / ah                # one label, in data units
    es = sorted(entries, key=lambda e: e["y"])
    ys = spread([e["y"] for e in es], gap, lo + 0.35 * gap, hi - 0.35 * gap)
    tr = ax.get_yaxis_transform()                              # x in axes fractions, y in data
    fx = lambda inch: 1 + inch / aw
    xe = (x_end - x0) / (x1 - x0)
    for e, yl in zip(es, ys):
        sample(ax, fx(pad), fx(pad + key), yl, e["kind"], e["color"], tr, lw=e.get("lw"))
        t = ax.text(fx(pad + key + 0.09), yl, e["name"], transform=tr, ha="left", va="center_baseline",
                    fontsize=fontsize, color=e.get("ink", INK), fontweight="bold" if e.get("bold") else "normal",
                    clip_on=False)
        if e.get("value"):
            xr = (t.get_window_extent(r).x1 / fig.dpi / W - pos.x0) / pos.width      # the name's right end
            ax.text(xr + 0.06 / aw, yl, e["value"], transform=tr, ha="left", va="center_baseline", fontsize=fontsize,
                    color=MUTED, clip_on=False)
        if abs(yl - e["y"]) > 0.45 * gap:
            ax.plot([xe + 0.1 / aw, fx(pad - 0.04)], [e["y"], yl], transform=tr, color=LINE, lw=0.8, clip_on=False,
                    solid_capstyle="round", zorder=1)


def number_spots(a, b, apart, lo, hi):
    """Where to write two ranks above their diamonds: over each diamond, nudged apart (keeping their order) when the
    diamonds are closer than apart, and kept between lo and hi so that no number leaves the panel."""
    xa, xb = a, b
    if abs(a - b) < apart:
        mid, sign = (a + b) / 2, (1 if b >= a else -1)
        xa, xb = mid - sign * apart / 2, mid + sign * apart / 2
    shift = max(lo - min(xa, xb), 0) + min(hi - max(xa, xb), 0)
    return xa + shift, xb + shift


def rank_text(v):
    """A mean rank as a whole number, halves rounded up (100.5 -> 101), as in the article's tables."""
    return "%d" % int(v + 0.5)
