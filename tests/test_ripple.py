"""Check the calculations and the read-only search against synthetic examples."""

from fractions import Fraction
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SOLAR = ROOT / "examples" / "solar" / "manuscript.md"
ENERGY = ROOT / "examples" / "energy" / "revised.tex"
sys.path.insert(0, str(ROOT / "scripts"))
import ripple


def run_cli(*args, check=True):
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", ripple.__file__, *args],
        cwd=ROOT, capture_output=True, encoding="utf-8", check=check,
    )


def metrics(values, controls, unit):
    rows = ripple.metrics(
        [ripple.parse(x) for x in values],
        [ripple.parse(x) for x in controls],
        unit, [],
    )
    return {name: pair for name, pair, _ in rows}


def search(word, old, new):
    values = [ripple.parse(old), ripple.parse(new)]
    rows = ripple.metrics(values, None, "u", [])
    return ripple.matches(ripple.NUMBER.fullmatch(word), rows)


class Calculations(unittest.TestCase):
    def test_reversal(self):
        pairs = metrics(("19.8", "17.64"), ("18", "18"), "%")
        self.assertEqual(pairs["difference[pp]"], [Fraction(9, 5), Fraction(-9, 25)])
        self.assertEqual(pairs["relative[%]"], [10, -2])
        self.assertEqual(pairs["ratio"], [Fraction(11, 10), Fraction(49, 50)])

    def test_variable_baseline(self):
        pairs = metrics(("12", "12"), ("8", "16"), "m")
        self.assertEqual(pairs["relative[%]"], [50, -25])

    def test_invalid_ratio(self):
        pairs = metrics(("4", "-2"), ("0", "-1"), "m")
        self.assertEqual(pairs["relative[%]"], [None, None])
        self.assertEqual(pairs["difference[m]"], [4, -1])

    def test_shared_display(self):
        self.assertEqual(search("−0.05", "-0.0496", "-0.0504"), ["value[u]=old/new"])

    def test_tie_boundary(self):
        self.assertIn("?", search("1.0", "1.05", "2.0")[0])
        self.assertFalse(search("1.0", "1.051", "2.0"))

    def test_scientific(self):
        self.assertTrue(search("−3.40e−5", "-0.000034", "0.045"))
        self.assertIn("-0.000034", run_cli("--value", "-3.4e-5", "-5e-5").stdout)

    def test_unchanged(self):
        self.assertFalse(search("14", "14", "14"))

    def test_bad_input(self):
        for value in ("NaN", "Inf", "5e10000", "abc"):
            with self.subTest(value=value):
                result = run_cli("--value", value, "4", check=False)
                self.assertEqual(result.returncode, 2)


class ManuscriptSearch(unittest.TestCase):
    def test_terms(self):
        result = run_cli("--term", "OUTPERFORMED", SOLAR).stdout
        self.assertIn(":L22 ", result)
        self.assertIn("outperformed", result)

    def test_tex(self):
        result = run_cli(
            "--value", "-0.0496", "-0.0504", "--scale", "1000", "meV", ENERGY,
        ).stdout
        self.assertIn("50.4 value[meV]=new(absolute)", result)
        self.assertIn("49.6 value[meV]=old(absolute)", result)

    def test_bad_file(self):
        with TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.docx"
            result = run_cli("--term", "efficiency", missing, SOLAR, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("INCOMPLETE", result.stderr)
        self.assertIn(":L1 ", result.stdout)

    def test_docx_and_table(self):
        # Include a number split between runs, two table cells, and numeric labels.
        xml = """<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
        <w:body>
          <w:p><w:r><w:t>Mean 19.</w:t></w:r><w:r><w:t>80%, gain 10.0%</w:t></w:r></w:p>
          <w:p><w:r><w:t>Table 1. Results</w:t></w:r></w:p>
          <w:tbl><w:tr>
            <w:tc><w:p><w:r><w:t>19.80</w:t></w:r></w:p></w:tc>
            <w:tc><w:p><w:r><w:t>19.80</w:t></w:r></w:p></w:tc>
          </w:tr></w:tbl>
          <w:p><w:r><w:t>Figure 2. Comparisons</w:t></w:r></w:p>
        </w:body></w:document>"""
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo.docx"
            with ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            original = path.read_bytes()
            result = run_cli(
                "--value", "19.8", "17.64", "--control", "18", "18", "--unit", "%", path,
            ).stdout
            self.assertEqual(path.read_bytes(), original)
        self.assertEqual(result.count("19.80 value[%]=old"), 3)
        self.assertIn("relative[%]=old", result)
        self.assertNotIn("Table 1.", result)
        self.assertNotIn("Figure 2.", result)


if __name__ == "__main__":
    unittest.main()
