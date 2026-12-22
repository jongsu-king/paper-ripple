# paper-ripple

**English** · [한국어](README.ko.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25510781.svg)](https://doi.org/10.5281/zenodo.25510781)

**Trace a revised result through a scientific manuscript.** This Codex skill helps authors find numbers, comparisons, and claims that need another look after a correction or reanalysis.

A manuscript can be internally consistent and still describe an earlier result. In the [solar-cell example](examples/solar/), the revised efficiency changes a **10% gain** into a **2% decrease**. The title still says *improves*, and the conclusion still says *outperformed*. Neither sentence contains the old number.

![Map from one revised source value to five recalculated results, nine manuscript passages and the decision for each: six passages to revise, one on hold and two to keep](docs/images/ripple-map.en.png)

*One changed mean in the synthetic solar-cell example and the passages it reaches. The locations and the way each passage was found come from `scripts/ripple.py`. The decisions are explained in [the worked example](#1-when-a-benefit-changes-direction).*

[Quick start](#quick-start) · [Using Codex](#using-codex) · [Worked examples](#worked-examples) · [How it works](#how-it-works) · [Command reference](#command-reference) · [Limitations](#limitations) · [Troubleshooting](#troubleshooting) · [Tests and source](#tests-and-source) · [Citation](#citation) · [License](#license)

## Quick start

You can use the [Codex skill](SKILL.md) for a manuscript review or run the [Python helper](scripts/ripple.py) on its own for calculations and text searches. The helper uses the Python standard library. It has no package dependencies and reads files without changing them.

### Install for Codex

The following commands use Git and a POSIX shell, such as Bash or Zsh. The helper has been tested with Python 3.9 and 3.14.

```sh
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills_dir"
git clone https://github.com/jongsu-king/paper-ripple.git "$skills_dir/paper-ripple"
cd "$skills_dir/paper-ripple"
```

If you already installed the skill from a ZIP, check that folder for local changes before replacing it. If you installed with Git, you can update a clean checkout from its root with `git pull --ff-only`.

Open a new Codex session and invoke `$paper-ripple`. The [skill instructions](SKILL.md) and [Codex interface text](agents/openai.yaml) are in Korean. The example prompts below request an English review.

### Try the helper without Codex

If you already installed the skill above, run the examples from that checkout. Otherwise, clone the repository into your working directory.

```sh
git clone https://github.com/jongsu-king/paper-ripple.git
cd paper-ripple
```

Run this calculation from the repository root. Both pairs are in **old, new** order. The control stayed at 18.00% in both analyses.

```sh
python3 scripts/ripple.py --value 19.80 17.64 --control 18.00 18.00 --unit '%'
```

Expected output

```text
value[%]: 19.8 -> 17.64
control[%]: 18 -> 18
difference[pp]: 1.8 -> -0.36
ratio: 1.1 -> 0.98
relative[%]: 10 -> -2
value vs control: > -> <
```

The last line tells you that the treatment mean went from above the control mean to below it. That reversal is a reason to revisit the title and conclusion.

## Using Codex

Provide the manuscript and identify the evidence behind each version. Attach any captions, supplementary files, or reviewer responses you want included. For a small correction, you can paste the original passage and the corrected result directly into the conversation.

### Request a review

From a Codex workspace containing this repository, try the following prompt.

```text
$paper-ripple Review examples/solar/manuscript.md in English.
The draft used examples/solar/v1.csv. Treat examples/solar/v2.csv as final.
Start with any conclusions that change. For each affected passage, give
the location, evidence, and a minimal replacement in manuscript style.
Identify similar-looking values that should stay and any claims that
need more evidence. Leave the original files untouched.
```

The skill asks Codex to match observations by sample, condition, metric definition, and aggregation method. It also checks units, reference points, and batch or replicate IDs when relevant. This matters when rows move between versions or one table contains several ways of measuring the same sample.

For each comparison, Codex works from the source values to the derived quantities, then checks how the manuscript describes them. It reviews rankings, thresholds, claims of uniqueness, and causal language even when no number appears in a sentence.

### Request an edited copy

```text
$paper-ripple Compare examples/energy/v1.tsv with examples/energy/v2.tsv.
Use v2 as final. Revise examples/energy/draft.tex and save a separate
copy as checked.tex. Preserve the displayed precision and citation keys.
Recheck the edited copy and explain in English why any old values remain.
```

A review request leaves the manuscript unchanged. An editing request can specify the output file, scope, and formatting constraints. For preliminary or unconverged results, identify that status so the review can distinguish a conditional draft from a final correction.

## Worked examples

All data and passages in the examples are synthetic.

### 1. When a benefit changes direction

The [original data](examples/solar/v1.csv) and [revised data](examples/solar/v2.csv) list the groups in different orders. Match the group and illumination before comparing the mean stabilized power conversion efficiency (PCE). The best reverse-scan PCE is a separate measurement.

| Quantity | Original analysis | Revised analysis |
|---|---:|---:|
| Mean stabilized PCE, interlayer X | 19.80% | 17.64% |
| Mean stabilized PCE, untreated | 18.00% | 18.00% |
| X minus untreated | +1.80 percentage points | −0.36 percentage points |
| Relative difference from untreated | +10.0% | −2.0% |

![Line chart of mean stabilized PCE: interlayer X falls from 19.80% to 17.64% and crosses below the untreated devices, which stay at 18.00%](docs/images/solar-change.en.png)

*The two means in both versions of the synthetic data. X was 10.0% above the untreated devices and is now 2.0% below them. It also drops under the 19% named in the Figure 2 caption.*

The correction to X itself is **−2.16 percentage points** across versions. The revised comparison between groups is **−0.36 percentage points**. To report the relative difference, use the unrounded means, `(17.64 − 18.00) / 18.00 × 100 = −2.0%`. Rounding 17.64% to 17.6% before calculating would give about −2.2%.

Search the manuscript for numerical candidates and a claim that contains no number.

```sh
python3 scripts/ripple.py --value 19.80 17.64 --control 18 18 --unit '%' \
  --term 'outperformed' --term 'improves' examples/solar/manuscript.md
```

The calculation summary is the same as in [Quick start](#try-the-helper-without-codex). The candidates follow it. The helper also prints the source line under each one, which is left out here.

```text
examples/solar/manuscript.md:L1  term=improves
examples/solar/manuscript.md:L4  19.8 value[%]=old | 10.0 relative[%]=old
examples/solar/manuscript.md:L7  19.8 value[%]=old
examples/solar/manuscript.md:L10  19.80 value[%]=old | 1.80 difference[pp]=old
examples/solar/manuscript.md:L16  19.80 value[%]=old
examples/solar/manuscript.md:L17  19.80 value[%]=old
examples/solar/manuscript.md:L22  term=outperformed
examples/solar/manuscript.md: 7 candidate lines/paragraphs
```

Two of the seven are false leads. Line 7 is a film thickness of 19.8 nm, and line 16 is the best scan of the untreated group. The search also misses one passage. The Figure 2 caption on line 19 says that only X *exceeded* 19%, and neither search term occurs there. This is why the manuscript has to be read again with the numbers set aside.

A review of the [draft](examples/solar/manuscript.md) should distinguish these decisions.

| Location | Decision | Reason or proposed wording |
|---|---|---|
| Title | Revise | “Mean stabilized efficiency of thin-film solar cells with and without interlayer X” avoids implying a benefit. |
| Abstract | Revise | “Devices with interlayer X had a mean stabilized PCE of 17.6%, 2.0% lower than that of untreated devices.” |
| Methods | Keep | The 19.8 nm value describes film thickness. |
| Results | Hold for evidence | The revised means and sample sizes alone cannot establish whether the previous *p* = 0.004 still applies. Obtain the revised test output or the data needed to rerun it. |
| Table 1 | Revise one cell | Replace 19.80 with 17.64 in the X mean column. Keep the untreated group's best reverse-scan PCE of 19.80. |
| Figure 2 caption | Revise | Neither group exceeds 19% mean stabilized PCE. The figure itself is absent from the example and remains unchecked. |
| Conclusion | Revise | X has the lower stabilized mean and the higher best reverse-scan PCE. Describe the two outcomes separately. |

### 2. When rounding hides a threshold crossing

The [energy example](examples/energy/) defines the criterion as `abs(E_A − E_B) < 50 meV`, evaluated before rounding. The dry model changes from −0.0496 to −0.0504 eV. Both display as −0.05 eV, yet their magnitudes fall on opposite sides of the threshold.

![Number line in meV: the dry model moves from 49.6 to 50.4 and crosses the 50 meV criterion, while both values lie in the band that prints as 0.05 eV; the wet model stays at 30.2](docs/images/energy-threshold.en.png)

*The dry model crosses the criterion, and the printed −0.05 eV does not change. The data are synthetic.*

```sh
python3 scripts/ripple.py --value -0.0496 -0.0504 --unit eV \
  --scale 1000 meV --term 'criterion' \
  examples/energy/draft.tex examples/energy/revised.tex
```

```text
value[eV]: -0.0496 -> -0.0504
value[meV]: -49.6 -> -50.4
```

![Line-by-line comparison of draft.tex and revised.tex with the matches that ripple.py reports under each line; the title, the dry-model value and the last claim change, and the 49.6 meV from prior work stays](docs/images/energy-before-after.png)

*The two excerpts compared line by line. Red lines are the draft and green lines are the revision. The blue text is what `ripple.py` reports for that line with the command above.*

Compare the [draft](examples/energy/draft.tex) and [revised excerpt](examples/energy/revised.tex). Only the wet model now meets the criterion. Model A still has lower energy in both environments. The separate 49.6 meV barrier quoted from prior work stays in place, so a correct revision still produces a match for the old magnitude.

## How it works

The skill and the helper divide the work. The helper calculates and searches. Choosing the evidence and judging each sentence stay with Codex and the author.

```mermaid
flowchart LR
    A["Old and new values<br/>--value, --control"] --> B["Exact arithmetic<br/>metrics()"]
    B --> C["Value, difference,<br/>ratio, relative change"]
    D["Manuscript<br/>UTF-8 text or DOCX"] --> E["Numbered lines<br/>or paragraphs"]
    C --> F["Compare printed numbers<br/>matches()"]
    E --> F
    E --> G["Find literal words<br/>--term"]
    F --> H["Candidate list"]
    G --> H
    H --> I{"Read in context"}
    I --> J["Revise"]
    I --> K["Keep"]
    I --> L["Hold for evidence"]
```

| Step | Who does it | Where |
|---|---|---|
| Match rows by sample, condition, metric and aggregation | Codex or the author | [`SKILL.md`](SKILL.md) |
| Recalculate differences, ratios and relative changes in each version | Helper | `metrics()` in [`scripts/ripple.py`](scripts/ripple.py) |
| Number the lines or the DOCX paragraphs | Helper | `lines()`, `paragraphs()` |
| Find printed numbers that could be the old or the new result | Helper | `matches()`, `scan()` |
| Find claims without numbers | Codex or the author. `--term` helps with known words. | [`SKILL.md`](SKILL.md) |
| Decide to revise, keep or hold | Codex proposes, the author decides | – |

A printed number `p` matches a result `x` when they differ by at most half a unit in the last printed digit. With `d` decimal places that is `|x − p| ≤ 0.5 × 10^(−d)`. So `17.6` matches 17.64, and `17.60` does not. Thousands separators, the Unicode minus sign and scientific notation such as `1.2e-3` are read. If a result is negative and the text prints a positive number, the magnitudes are compared as well, because authors write "lower by 50.4 meV". A pair that did not change between versions is left out of the search.

## Command reference

Run `python3 scripts/ripple.py --help` for the full syntax. Supply one comparison per invocation. Without file paths, a numerical invocation prints only the calculations.

| Argument | Meaning |
|---|---|
| `--value OLD NEW` | Focal result in a common unit across both versions. Enter 18% as `18` when using `--unit '%'`. |
| `--control OLD NEW` | Reference value in each version. Repeat the value if the control did not change. |
| `--unit UNIT` | Label for the supplied values. The literal `%` labels absolute differences in percentage points (`pp`). |
| `--scale FACTOR UNIT` | Also search values, controls, and differences multiplied by a positive factor. Repeat for additional units. |
| `--term TEXT` | Case-insensitive literal substring. Each term adds matches independently of numerical hits. Term-only searches require a file. |
| `files` | One or more UTF-8 text files or DOCX documents to inspect. Quote paths that contain spaces. |

For a quick check of qualitative claims, use a term-only search.

```sh
python3 scripts/ripple.py --term 'exceeded' --term 'outperformed' examples/solar/manuscript.md
```

### Calculations

For each version, let `V` be the focal value and `C` the control. The helper calculates `V − C`, `V / C`, and `100 × (V / C − 1)`. It withholds the ratio and relative change for a version with a negative focal value or a nonpositive control. Confirm that ratios make sense for the measurement scale before reporting them.

The helper converts decimal inputs to exact fractions for comparisons. A leading `~` marks an approximate decimal rendering in the calculation summary. The manuscript search uses the precision of each printed number to find possible rounded matches. For example, `17.6` admits values within 0.05 of 17.6. The two endpoints are flagged because rounding conventions differ.

### Reading search results

| Marker | Interpretation |
|---|---|
| `L22` or `p19` | Line 22 in a text file or XML paragraph 19 in the DOCX main document. The count includes empty paragraphs and paragraphs inside table cells. |
| `old` or `new` | The printed number could represent that version's result. Check the sample, column, unit, and surrounding text. |
| `old/new` | Both versions fit the displayed precision. Check claims against the unrounded values. |
| `(absolute)` | A positive magnitude may describe a negative result, as in “lower by 50.4 meV.” |
| `?` | The value lies exactly on a rounding boundary. |
| `INCOMPLETE` | A file could not be fully inspected. The helper reports the error on standard error and continues with the remaining files. |

The final count is the number of matching lines or paragraphs. Several matches on the same line count once. Exit status `0` means the invocation completed, including searches with no hits. Status `1` indicates a file-processing error, and `2` indicates invalid command-line arguments.

### Inputs and outputs

| File | How it is read | Location shown |
|---|---|---|
| `.docx` | Text of every paragraph in the main document, including table cells | `p19` |
| Any other file, such as `.tex`, `.md`, `.txt` or `.csv` | UTF-8 text, one line at a time | `L22` |

Results go to standard output and file errors to standard error. The helper writes no files.

## Limitations

- **Evidence selection.** The standalone helper takes explicit values. Codex or the author must identify the relevant rows and columns in the source data. Passing a CSV as a search target scans its text without interpreting its schema.
- **Candidate matches.** The helper skips unchanged numerical pairs and some common figure and table labels. It cannot determine the meaning of a number or infer units from the surrounding prose. Check each match before editing.
- **Document coverage.** The helper reads UTF-8 source lines and ordinary text in DOCX body paragraphs and tables. Supply included LaTeX files separately. Review equations, tracked changes, headers, footnotes, figure artwork, scanned pages, and PDFs separately.
- **Scientific interpretation.** A changed mean alone does not establish significance, uncertainty, or causation. The examples exercise specific failure modes. Accuracy on real manuscripts has not been measured.

## Troubleshooting

| What you see | Cause and fix |
|---|---|
| `INCOMPLETE …: No such file or directory` | The path is wrong. The examples assume that you run the command from the repository root. |
| `INCOMPLETE …: 'utf-8' codec can't decode …` or `expected UTF-8 text or DOCX` | The file is a PDF, an old `.doc` or text in another encoding. Save it as UTF-8 text or `.docx`. |
| `INCOMPLETE …: File is not a zip file` | The file is named `.docx` but is not one. |
| `provide --value OLD NEW, or --term with at least one document` | `--control`, `--unit` or `--scale` needs `--value`, and a search by `--term` alone needs a file. |
| `ratio: n/a` | The focal value is negative or the control is zero or negative in that version. The ratio is withheld on purpose. |
| A phrase is in the text but `--term` misses it | Each line is searched separately, so a phrase that wraps onto the next line is not found. Search for one distinctive word. |
| Many unrelated matches | Numbers with few digits, such as `2` or `20`, fit many results. Use the column, unit and surrounding words to decide. |

To report a problem, please [open an issue](https://github.com/jongsu-king/paper-ripple/issues) with the command, the output and a short invented passage that shows it. Do not post unpublished text or data.

## Tests and source

Run the regression suite from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
```

The [12 tests](tests/test_ripple.py) cover comparisons, changing controls, withheld ratios, rounding boundaries, scientific notation, input errors, text searches, and DOCX tables. The DOCX test builds its own temporary document and checks that the search preserves the file. The tests exercise the Python helper. Review the worked examples separately when evaluating Codex's editorial decisions.

| Item | Status |
|---|---|
| Helper tests | 12 pass with Python 3.9.6 and 3.14.7 on macOS |
| Commands and output in this README | Run on the files in `examples/` |
| Windows and Linux | No test run is recorded in this repository |
| Editorial decisions made with the skill | Not measured |
| Accuracy on real manuscripts | Not measured |

The pictures are drawn from the example files and the helper's own functions. To redraw them, install `matplotlib` and Pillow and run:

```sh
python3 docs/make_figures.py
```

| File | Purpose |
|---|---|
| [SKILL.md](SKILL.md) | When to invoke the skill, how to trace evidence, and how to report edits |
| [agents/openai.yaml](agents/openai.yaml) | Display name, short description, and suggested prompt |
| [scripts/ripple.py](scripts/ripple.py) | Standard-library arithmetic and document search |
| [examples/](examples/) | Two synthetic datasets with manuscript excerpts |
| [tests/test_ripple.py](tests/test_ripple.py) | Reproducible command-line and calculation checks |
| [docs/](docs/) | Pictures for the two READMEs and the script that draws them |

## Citation

If you use this software, please cite it:

> Lim, J. (2026). *paper-ripple: tracing revised results through a scientific manuscript* (v0.1.0). Zenodo. https://doi.org/10.5281/zenodo.25510782

- All versions (always resolves to the latest): [10.5281/zenodo.25510781](https://doi.org/10.5281/zenodo.25510781)
- Version 0.1.0: [10.5281/zenodo.25510782](https://doi.org/10.5281/zenodo.25510782)
- Machine-readable metadata: [CITATION.cff](CITATION.cff)

## License

[MIT License](LICENSE) · Copyright (c) 2026 jongsu-king
