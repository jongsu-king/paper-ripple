"""Draw the README pictures from the two synthetic examples. Needs matplotlib and Pillow.

    python docs/make_figures.py

Values come from examples/, calculations and search hits from scripts/ripple.py.
The keep/revise/hold decisions are the ones listed in the README.
"""
import csv
import difflib
from fractions import Fraction
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ripple  # noqa: E402

INK, GRAY, LINE, WASH, BLUE, ORANGE = "#191919", "#666666", "#d9d9d9", "#f5f5f5", "#257de0", "#f47230"
plt.rcParams.update({"font.family": ["Helvetica Neue", "Apple SD Gothic Neo", "Arial", "NanumGothic", "DejaVu Sans"],
                     "font.size": 11, "text.color": INK, "axes.labelcolor": GRAY, "xtick.color": GRAY, "ytick.color": GRAY,
                     "axes.edgecolor": LINE, "savefig.facecolor": "white"})


def table(path, delimiter):
    with open(ROOT / "examples" / path, encoding="utf-8") as handle:
        return {row[next(iter(row))]: row for row in csv.DictReader(handle, delimiter=delimiter)}


def hits(path, rows, terms):
    """What scripts/ripple.py reports for each line: {"L4": ["19.8 value[%]=old", ...]}."""
    found = {}
    for loc, line in ripple.lines(ROOT / path):
        labels = []
        for token in ripple.NUMBER.finditer(line):
            if not (token.group().isdigit() and ripple.LABEL.search(line[max(0, token.start() - 24):token.start()])):
                labels += [token.group() + " " + " ".join(m) for m in [ripple.matches(token, rows)] if m]
        found[loc] = labels + ["term=" + t for t in terms if t.casefold() in line.casefold()]
    return found


def canvas(height):
    fig, ax = plt.subplots(figsize=(10, height))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10 * height)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, fc="white", ec=LINE):
    ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.8", fc=fc, ec=ec, lw=1))


def save(fig, name):
    path = ROOT / "docs" / "images" / (name + ".png")
    fig.savefig(path, dpi=160)
    plt.close(fig)
    Image.open(path).convert("RGB").quantize(256).save(path, optimize=True)


def solar():
    old, new = table("solar/v1.csv", ","), table("solar/v2.csv", ",")
    pick = lambda group: [ripple.parse(t[group]["mean_stabilized_pce_pct"]) for t in (old, new)]
    return pick("X"), pick("Untreated")


def ripple_map(lang):
    i = ("en", "ko").index(lang)
    x, control = solar()
    rows = ripple.metrics(x, control, "%", [])
    pair = {name: [float(v) for v in values] for name, values, _ in rows}
    seen = hits("examples/solar/manuscript.md", rows, ["improves", "outperformed", "exceeded"])
    fig, ax = canvas(6.9)
    for px, text in ((2.5, ("Source data", "원자료")), (29, ("Recalculated", "다시 계산한 값")), (57, ("Manuscript passage", "원고 구절")), (87.3, ("Decision", "판단"))):
        ax.text(px, 66, text[i], fontsize=12.5, fontweight="bold", va="center")
    box(ax, 2.5, 51, 20, 12, "#eaf2fc", "#9dc8f7")
    ax.text(4, 51, "%s\n%.2f%% → %.2f%%" % (("Mean PCE, X", "X 평균 효율")[i], *map(float, x)), va="center", linespacing=1.6, fontsize=11.5)
    box(ax, 2.5, 35, 20, 10)
    ax.text(4, 35, "%s\n%.2f%% → %.2f%%" % (("Mean PCE, untreated", "비처리군 평균 효율")[i], *map(float, control)), va="center", linespacing=1.6, fontsize=10.5, color=GRAY)
    above = ["yes", "no"] if [float(v) > 19 for v in x] == [True, False] else None
    derived = [
        ("value", 57, ("X mean", "X 평균"), "%.2f → %.2f%%" % tuple(map(float, x))),
        ("relative", 47, ("Relative to untreated", "비처리군 대비"), "%+.1f → %+.1f%%" % tuple(pair["relative[%]"])),
        ("difference", 37, ("X minus untreated", "X − 비처리군"), "%+.2f → %+.2f %s" % (*pair["difference[pp]"], ("pp", "%p")[i])),
        ("order", 27, ("X vs untreated", "X와 비처리군"), "higher → lower" if i == 0 else "높음 → 낮음"),
        ("above", 17, ("X above 19%?", "X가 19%를 넘나?"), " → ".join(above) if i == 0 else "예 → 아니요"),
    ]
    at = {}
    arrow = lambda a, b, color="#9a9a9a": ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, color=color, lw=1.1, shrinkA=0, shrinkB=1))
    for key, y, name, text in derived:
        box(ax, 29, y, 21, 8.4, WASH)
        ax.text(30.4, y, name[i] + "\n" + text.replace("-", "−"), va="center", fontsize=10, linespacing=1.45)
        at[key] = y
        arrow((22.5, 51), (29, y))
    passages = [
        ("L1", ("Title: “improves”", "제목: “improves”"), ["order"], "revise"),
        ("L4", ("Abstract: 19.8%, 10.0% gain", "초록: 19.8%, 10.0% gain"), ["value", "relative"], "revise"),
        ("L10", ("Results: 19.80%, 1.80 points", "결과: 19.80%, 1.80 points"), ["value", "difference"], "revise"),
        ("L10", ("Results: p = 0.004", "결과: p = 0.004"), None, "hold"),
        ("L17", ("Table 1: X mean, 19.80", "표 1: X 평균 19.80"), ["value"], "revise"),
        ("L19", ("Fig. 2 caption: “Only … exceeded”", "그림 2 설명: “Only … exceeded”"), ["above"], "revise"),
        ("L22", ("Conclusion: “outperformed”", "결론: “outperformed”"), ["order"], "revise"),
        ("L7", ("Methods: film is 19.8 nm thick", "방법: 막 두께 19.8 nm"), None, "keep"),
        ("L16", ("Table 1: untreated best scan, 19.80", "표 1: 비처리군 최고 스캔 19.80"), None, "keep"),
    ]
    looks = {"revise": ("✎ ", ("revise", "수정"), "#fdeadf", ORANGE), "hold": ("? ", ("hold", "보류"), "#fff3d6", "#f2a600"), "keep": ("= ", ("keep", "유지"), WASH, "#b5b5b5")}
    for k, (loc, name, sources, decision) in enumerate(passages):
        y = 60 - 6.75 * k
        found = seen[loc]
        by_term = found and found[0].startswith("term=")
        how = ("needs the new test output", "새 검정 결과가 필요") if decision == "hold" else \
              ("found with --term", "--term으로 찾음") if by_term else ("found by number", "숫자로 찾음")
        box(ax, 57, y, 28.8, 5.7)
        ax.text(58.2, y, name[i] + "\n" + loc + " · " + how[i], va="center", fontsize=9.3, linespacing=1.35)
        _, label, fc, ec = looks[decision]
        box(ax, 87.3, y, 10.2, 5, fc, ec)
        ax.text(92.4, y, label[i], ha="center", va="center", fontsize=10.5)
        for source in sources or []:
            arrow((50, at[source]), (57, y))
    save(fig, "ripple-map." + lang)


def solar_change(lang):
    i = ("en", "ko").index(lang)
    x, control = solar()
    relative = [float(100 * (a / b - 1)) for a, b in zip(x, control)]
    fig, ax = plt.subplots(figsize=(10, 4.1))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.87, bottom=0.12)
    for values, color, name in ((x, BLUE, ("Interlayer X", "중간층 X")), (control, "#8a8a8a", ("Untreated", "비처리군"))):
        ax.plot([0, 1], [float(v) for v in values], color=color, lw=2.2, marker="o", ms=9, mec="white", mew=1.6)
        ax.text(1.04, float(values[1]), "%s  %.2f%%" % (name[i], values[1]), va="center")
        ax.text(-0.04, float(values[0]), "%.2f%%" % values[0], va="center", ha="right")
    for px, change, y in ((0, relative[0], 18.42), (1, relative[1], 17.24)):
        text = ("X is %+.1f%% relative to untreated" % change if i == 0 else "비처리군 대비 X %+.1f%%" % change).replace("-", "−")
        ax.text(px + (0.03 if px == 0 else 0.04), y, text, color=GRAY, va="center", fontsize=11)
    ax.axhline(19, color=GRAY, lw=1.2, ls=(0, (6, 4)), zorder=0)
    ax.text(1.62, 19.09, ("19% in the Figure 2 caption", "그림 2 설명에 나오는 19%")[i], ha="right", color=GRAY, fontsize=10)
    ax.set_xlim(-0.2, 1.64)
    ax.set_ylim(16.8, 20.3)
    ax.set_xticks([0, 1], (["Original analysis (v1.csv)", "Revised analysis (v2.csv)"], ["원래 분석 (v1.csv)", "재분석 (v2.csv)"])[i], color=INK)
    ax.set_yticks([17, 18, 19, 20])
    ax.grid(axis="y", color="#ececec", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.set_title(("Mean stabilized PCE (%), synthetic data", "안정화 효율 평균 (%), 합성 자료")[i], loc="left", fontsize=12.5, fontweight="bold")
    save(fig, "solar-change." + lang)


def energy_threshold(lang):
    i = ("en", "ko").index(lang)
    old, new = table("energy/v1.tsv", "\t"), table("energy/v2.tsv", "\t")
    mev = lambda t, m: abs(1000 * ripple.parse(t[m]["value_eV"]))
    fig, ax = plt.subplots(figsize=(10, 3.6))
    fig.subplots_adjust(left=0.14, right=0.98, top=0.86, bottom=0.17)
    ax.axvspan(45, 55, color="#eaf2fc", lw=0, zorder=0)
    ax.text(44.7, -0.62, ("Every value in the blue band prints as 0.05 eV", "파란 구간의 값은 모두 0.05 eV로 적힌다")[i], ha="right", fontsize=10, color=GRAY, va="center")
    ax.axvline(50, color=GRAY, lw=1.5, ls=(0, (6, 4)), zorder=1)
    ax.text(49.8, 1.62, ("< 50 meV: met", "50 meV 미만: 만족")[i], ha="right", color=GRAY, fontsize=10, va="center")
    ax.text(50.2, 1.62, ("not met", "불만족")[i], color=GRAY, fontsize=10, va="center")
    for y, model in enumerate(("dry-A", "wet-A")):
        a, b = float(mev(old, model)), float(mev(new, model))
        if a != b:
            ax.scatter([a], [y], s=95, color="white", edgecolor=BLUE, lw=2.2, zorder=4)
        ax.scatter([b], [y], s=95, color=BLUE, edgecolor="white", lw=1.2, zorder=5)
        if a != b:
            ax.text(a - 0.35, y, "v1  %.1f" % a, ha="right", va="center")
            ax.text(b + 0.35, y, "v2  %.1f" % b, va="center")
        else:
            ax.text(a + 0.45, y, "v1 = v2  %.1f" % a, va="center")
    ax.set_yticks([0, 1], (["Dry model", "Wet model"], ["건조 모델", "습윤 모델"])[i], color=INK)
    ax.set_ylim(1.9, -0.9)
    ax.set_xlim(28, 57)
    ax.set_xlabel("|E_A − E_B| (meV)")
    ax.tick_params(length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.set_title(("Same printed value, different side of the threshold", "적힌 값은 같은데 기준의 반대편으로 넘어갔다")[i], loc="left", fontsize=12.5, fontweight="bold")
    save(fig, "energy-threshold." + lang)


def before_after():
    old, new = table("energy/v1.tsv", "\t")["dry-A"], table("energy/v2.tsv", "\t")["dry-A"]
    rows = ripple.metrics([ripple.parse(r["value_eV"]) for r in (old, new)], None, "eV", [(Fraction(1000), "meV")])
    names = ["examples/energy/draft.tex", "examples/energy/revised.tex"]
    text = [(ROOT / n).read_text(encoding="utf-8").splitlines() for n in names]
    found = [hits(n, rows, ["criterion"]) for n in names]
    lines, a, b = [], 0, 0
    for entry in difflib.ndiff(*text):
        if entry[0] == "?":
            continue
        a, b = a + (entry[0] in " -"), b + (entry[0] in " +")
        side, number = (1, b) if entry[0] == "+" else (0, a)
        lines.append((entry[0], number, entry[2:], found[side]["L%d" % number]))
    fig, ax = canvas(0.42 * len(lines) + 0.35)
    y = ax.get_ylim()[1] - 2.4
    ax.text(2, y, names[0] + "  →  " + names[1], fontsize=11, fontweight="bold", va="center")
    for sign, number, line, labels in lines:
        y -= 4.05
        fc = {"-": "#fdebec", "+": "#e6f6e9"}.get(sign)
        if fc:
            ax.add_patch(plt.Rectangle((1.5, y - 1.95), 97, 3.9, color=fc, lw=0))
        ax.text(2.2, y + (0.85 if labels else 0), "%s %d" % (sign, number), family="Menlo", fontsize=8.4, va="center", color=GRAY)
        ax.text(6.2, y + (0.85 if labels else 0), line, family="Menlo", fontsize=8.4, va="center", parse_math=False)
        ax.text(6.2, y - 0.95, "ripple.py:  " + "   |   ".join(labels) if labels else "", fontsize=8.4, va="center", color="#1b64be")
    save(fig, "energy-before-after")


if __name__ == "__main__":
    for language in ("en", "ko"):
        ripple_map(language)
        solar_change(language)
        energy_threshold(language)
    before_after()
