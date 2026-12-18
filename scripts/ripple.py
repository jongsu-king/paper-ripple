#!/usr/bin/env python3
"""Read-only arithmetic and candidate search for a manuscript revision."""
import argparse
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

NUMBER = re.compile(
    r"(?<![\d.])[+−-]?"
    r"(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)"
    r"(?:[eE][+−-]?\d+)?(?!\d)"
)
LABEL = re.compile(r"\b(?:fig(?:ure)?\.?|table|그림|표)[ ~\t]*S?$", re.I)
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def decimal_value(raw):
    try:
        value = Decimal(raw.replace("−", "-"))
    except InvalidOperation:
        raise ValueError(f"Invalid number: {raw}") from None
    if (not value.is_finite() or abs(value.as_tuple().exponent) > 500
            or len(value.as_tuple().digits) > 500):
        raise ValueError(f"Not a finite value within the supported precision: {raw}")
    return value


def parse(raw):
    return Fraction(decimal_value(raw))


def display(x):
    if x is None:
        return "n/a"
    with localcontext() as ctx:
        ctx.prec = 16
        result = Decimal(x.numerator) / Decimal(x.denominator)
        return str(result) if result == x else "~" + str(result)


def metrics(values, controls, unit, scales):
    """Return label, before/after, and whether magnitude phrasing is possible."""
    series = [("value", values, True)]
    if controls:
        diffs = [v - c for v, c in zip(values, controls)]
        ratios = [v/c if c > 0 and v >= 0 else None for v, c in zip(values, controls)]
        series.extend([
            ("control", controls, True),
            ("difference", diffs, True),
            ("ratio", ratios, False),
            ("relative[%]", [100*(r - 1) if r is not None else None for r in ratios], True)
        ])
    result = []
    for name, pair, magnitude in series:
        if name in ("ratio", "relative[%]"):
            result.append((name, pair, magnitude))
            continue
        for factor, target in [(Fraction(1), unit)] + scales:
            suffix = "pp" if target == "%" and name == "difference" else target
            label = f"{name}[{suffix}]" if suffix else name
            result.append((label, [x * factor for x in pair], magnitude))
    return result


def paragraphs(path):
    # Main document only. Paragraph numbers include table cells and empty paragraphs.
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    for i, para in enumerate(root.iter(W + "p"), 1):
        chunks = []
        for node in para.iter():
            if node.tag == W + "t":
                chunks.append(node.text or "")
            if node.tag in (W + "tab", W + "br"):
                chunks.append(" ")
        yield f"p{i}", "".join(chunks)


def lines(path):
    if path.suffix.lower() == ".docx":
        yield from paragraphs(path)
    else:
        with path.open(encoding="utf-8-sig") as source:
            for i, line in enumerate(source, 1):
                if "\x00" in line:
                    raise ValueError("expected UTF-8 text or DOCX")
                yield f"L{i}", line.rstrip()


def matches(token, rows):
    # Keep both endpoints at a rounding tie. Spelling cannot establish the
    # author's rounding convention or the identity of the measured quantity.
    raw = token.group().replace(",", "")
    try:
        printed = decimal_value(raw)
    except ValueError:
        return []
    radius = Fraction(10) ** printed.as_tuple().exponent / 2
    actual = Fraction(printed)
    hits = []
    for name, pair, magnitude in rows:
        if pair[0] == pair[1]:
            continue
        flags = []
        for version, val in zip(("old", "new"), pair):
            if val is None:
                continue
            gap = abs(val - actual)
            tag = version
            if magnitude and actual >= 0 and val < 0:
                gap = abs(abs(val) - actual)
                tag += "(absolute)"
            if gap <= radius:
                flags.append(tag + ("?" if gap == radius else ""))
        if flags:
            hits.append(name + "=" + "/".join(flags))
    return hits


def scan(path, rows, terms):
    count = 0
    for loc, line in lines(path):
        hits = []
        for token in NUMBER.finditer(line):
            if token.group().isdigit() and LABEL.search(line[max(0, token.start()-24):token.start()]):
                continue
            labels = matches(token, rows)
            if labels:
                hits.append(f"{token.group()} {' '.join(labels)}")
        hits.extend("term=" + t for t in terms if t.casefold() in line.casefold())
        if hits:
            count += 1
            print(f"{path}:{loc}  {' | '.join(hits)}\n  {line.strip()}")
    print(f"{path}: {count} candidate lines/paragraphs")


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--value", nargs=2, type=parse, metavar=("OLD", "NEW"),
                     help="focal result in one common unit, old then new")
    cli.add_argument("--control", nargs=2, type=parse, metavar=("OLD", "NEW"),
                     help="corresponding controls, repeat if unchanged")
    cli.add_argument("--unit", default="", help="unit label, use %% for percentage inputs such as 18.2")
    cli.add_argument("--scale", nargs=2, action="append", default=[], metavar=("FACTOR", "UNIT"),
                     help="also search values and differences multiplied by FACTOR")
    cli.add_argument("--term", action="append", default=[], help="literal substring, repeatable")
    cli.add_argument("files", nargs="*", type=Path, help="UTF-8 sources or DOCX, read only")
    # Older argparse treats negative scientific notation as an option.
    argv = [("−" + x[1:]) if re.fullmatch(r"-(?:\d+\.?\d*|\.\d+)[Ee][+-]?\d+", x) else x
            for x in sys.argv[1:]]
    args = cli.parse_args(argv)
    if not args.value and (args.control or args.scale or args.unit or not (args.term and args.files)):
        cli.error("provide --value OLD NEW, or --term with at least one document")
    try:
        scales = [(parse(f), name) for f, name in args.scale]
    except ValueError as exc:
        cli.error(str(exc))
    if any(f <= 0 for f, _ in scales):
        cli.error("scale factors must be positive")
    rows = metrics(args.value, args.control, args.unit, scales) if args.value else []
    for label, pair, _ in rows:
        print(f"{label}: {display(pair[0])} -> {display(pair[1])}")
    if args.control:
        signs = [">" if v > c else "<" if v < c else "=" for v, c in zip(args.value, args.control)]
        print(f"value vs control: {signs[0]} -> {signs[1]}")
        if any(v < 0 or c <= 0 for v, c in zip(args.value, args.control)):
            print("Ratio and relative change withheld for negative value or nonpositive control.")
    if args.files:
        print("Candidates only. Check context, units and sign. ? = rounding boundary.")
    failed = False
    for path in args.files:
        try:
            scan(path, rows, args.term)
        except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError, RuntimeError) as exc:
            print(f"INCOMPLETE {path}: {exc}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
