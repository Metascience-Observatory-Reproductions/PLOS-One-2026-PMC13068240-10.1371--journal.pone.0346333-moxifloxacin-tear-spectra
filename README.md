# Reproducing data in "Optimizing topical antibiotic delivery in dogs: Tear film pharmacokinetics of moxifloxacin following pre-treatment with hyaluronic acid" with a random number generator

**Summary**

- All **185 values** of the "Baseline spectra" sheet of the paper's S1 Data (37 wavelengths × 5
  absorbance columns) are reproduced to the last stored digit by NumPy's legacy generator, seed 42.
- The recipe is one stream: `np.random.seed(42)`, one 32-bit word, 94 draws that are not
  identified, then `0.005 + 0.015 * u` for the five columns in sheet order (Tears, HA, XHA,
  Tears + HA, Tears + XHA), 37 draws each.
- The paper presents the sheet as recorded spectra: "UV-Vis spectral scans of blank tears, HA,
  XHA, and tear-polymer mixtures showed no distinct absorbance peaks and minimal baseline
  absorbance (≤ 0.02 AU)" (Results). It does not say the values were simulated.
- Supporting observations: neighbouring wavelengths are unrelated (lag-1 autocorrelation −0.14 to
  +0.04), the two mixture columns are unrelated to their components, and every value lies in the
  generator's range [0.005, 0.02).
- The other sheets of S1 Data (calibration, spike recovery, concentrations) are consistent with the
  paper's text and no generator was found for them (see *Not explained*).

## Paper

Sebbag L., Fruchter B., Kenin D., Arad D., Pe'er O. "Optimizing topical antibiotic delivery in
dogs: Tear film pharmacokinetics of moxifloxacin following pre-treatment with hyaluronic acid."
*PLOS One* 2026; 21(4): e0346333.
[doi:10.1371/journal.pone.0346333](https://doi.org/10.1371/journal.pone.0346333) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13068240).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The paper is a randomized paired-eye crossover study of eight dogs: moxifloxacin eye drops given
alone or 30 seconds after 0.2% hyaluronic acid (HA) or 0.75% cross-linked HA (XHA), with tear
concentrations "quantified using UV-Vis spectrophotometry (NanoDrop One; Thermo Fisher Scientific Inc., Waltham, MA, USA)". The only supporting file
is S1 Data, "Moxifloxacin and HA in canine tears" (`pone.0346333.s001.xlsx`), whose sheets are Dog
info, Standard curve, Spike recovery, **Baseline spectra**, Hylogel 0.2% and Oculenis 0.75%. The
Data Availability statement says "All relevant data are within the paper and its Supporting
Information files."

The Methods describe the spectra: "UV-Vis spectra were recorded from 220 to 400 nm for blank
canine tears, HA, XHA, and tear-polymer mixtures to assess potential spectral overlap at the
analytical wavelength." The Results (UV-Vis spectrophotometry) report: "UV-Vis spectral scans of
blank tears, HA, XHA, and tear-polymer mixtures showed no distinct absorbance peaks and minimal
baseline absorbance (≤ 0.02 AU) in the region surrounding the analytical wavelength (290–295 nm),
indicating no relevant spectral interference with moxifloxacin detection at 293 nm." The spectra
are not plotted in the article; the sheet is the only place they appear.
`s1_baseline_spectra.csv` is that sheet transcribed with its own headers (including the
workbook's truncated header `Tears + HA (AU`).

## Finding

```python
import numpy as np

rs = np.random.RandomState(42)          # np.random.seed(42)
rs.randint(0, 2**16)                    # one 32-bit word
rs.random_sample(94)                    # 94 draws, use not identified
for column in ["Tears", "HA", "XHA", "Tears + HA", "Tears + XHA"]:
    absorbance = 0.005 + 0.015 * rs.random_sample(37)    # i.e. np.random.uniform(0.005, 0.02, 37)
```

- **185 of 185 cells** are reproduced. The largest difference between a published and a generated
  value is 5.2e-18, the rounding of the 15–17 digits stored in the workbook.
- Each column is 37 consecutive uniform draws on [0.005, 0.02): draws 94–130, 131–167, 168–204,
  205–241 and 242–278 of the stream, in sheet column order (wavelength 220 → 400 nm down each column).
- The values have 14–16 significant digits. The absorbances in the Hylogel 0.2% and Oculenis 0.75%
  sheets are recorded with 4 decimals.
- The paper says the scans were recorded and does not say the values were simulated or generated.

Run `python replay.py` (NumPy only). It writes `compare.csv` and exits non-zero on any mismatch.
It prints:

    Tears (AU)         37 of 37 reproduced
    HA (AU)            37 of 37 reproduced
    XHA (AU)           37 of 37 reproduced
    Tears + HA (AU     37 of 37 reproduced
    Tears + XHA (AU)   37 of 37 reproduced
    largest |published - generated| = 5.20e-18
    185 of 185 cells reproduced.

## Published vs generated values

Absorbance (AU), shown to 6 decimals; `compare.csv` has all 37 rows at full precision.

<table>
<tr><th rowspan="2">Wavelength (nm)</th><th colspan="2">Tears (AU)</th><th colspan="2">HA (AU)</th><th colspan="2">XHA (AU)</th><th colspan="2">Tears + HA (AU</th><th colspan="2">Tears + XHA (AU)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>220</td><td>0.008841</td><td>0.008841</td><td>0.015387</td><td>0.015387</td><td>0.017875</td><td>0.017875</td><td>0.010584</td><td>0.010584</td><td>0.018252</td><td>0.018252</td></tr>
<tr><td>225</td><td>0.005607</td><td>0.005607</td><td>0.009041</td><td>0.009041</td><td>0.009889</td><td>0.009889</td><td>0.019102</td><td>0.019102</td><td>0.016216</td><td>0.016216</td></tr>
<tr><td>230</td><td>0.015660</td><td>0.015660</td><td>0.008662</td><td>0.008662</td><td>0.008304</td><td>0.008304</td><td>0.019605</td><td>0.019605</td><td>0.019296</td><td>0.019296</td></tr>
<tr><td>235</td><td>0.006663</td><td>0.006663</td><td>0.007524</td><td>0.007524</td><td>0.015667</td><td>0.015667</td><td>0.009259</td><td>0.009259</td><td>0.009961</td><td>0.009961</td></tr>
<tr><td colspan="11">…</td></tr>
<tr><td>390</td><td>0.007470</td><td>0.007470</td><td>0.007261</td><td>0.007261</td><td>0.016780</td><td>0.016780</td><td>0.019918</td><td>0.019918</td><td>0.007914</td><td>0.007914</td></tr>
<tr><td>395</td><td>0.013011</td><td>0.013011</td><td>0.012623</td><td>0.012623</td><td>0.015035</td><td>0.015035</td><td>0.012049</td><td>0.012049</td><td>0.006064</td><td>0.006064</td></tr>
<tr><td>400</td><td>0.012272</td><td>0.012272</td><td>0.015437</td><td>0.015437</td><td>0.013710</td><td>0.013710</td><td>0.009193</td><td>0.009193</td><td>0.010952</td><td>0.010952</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Range.** All 185 values lie in 0.005008–0.019966. The paper's "≤ 0.02 AU" is the upper end of
   the generator's range; the lower end, 0.005, is also not crossed.
2. **Uniform.** The values are consistent with uniform[0.005, 0.02] (mean 0.01248, KS p = 0.58).
3. **No spectral shape.** Within a column, neighbouring wavelengths are unrelated: lag-1
   autocorrelation is −0.11, −0.08, −0.01, −0.14 and +0.04. The mean step to the next wavelength
   is 31–36% of the column's range. The column maxima fall at 290, 285, 325, 390 and 250 nm.
4. **Columns unrelated.** The largest |r| between any two of the five columns is 0.29. The Tears + HA
   column has r = −0.04 with Tears and −0.12 with HA; Tears + XHA has +0.16 with Tears and −0.29
   with XHA.
5. **Transcription.** `s1_baseline_spectra.csv` equals the workbook sheet.
6. **The rest of S1 Data matches the paper's text.** Spike-recovery means are 97.7%–99.1% and
   the largest CV 2.18% (paper: 97.7%–99.1%, ≤ 2.2%); the calibration R² is 0.995; the means ± SD
   of the Hylogel and Oculenis concentrations at 1, 5, 10 (and 15) min equal the values quoted in
   the Results, and the trapezoid AUC₀–₄₈₀ with paired t-tests give 37,104 vs 20,693 (P = 0.154)
   and 47,929 vs 24,417 (P = 0.005), as published.
7. **Dog info.** The sheet lists eight rows with IDs 1, 2, 3, 4, 5, 5, 6, 8.
8. **Earlier draws.** The spike-recovery and standard-curve values do not match draws 0–93 (largest
   |r| 0.54 and 0.61).

## Not explained

- **The 94 draws before the first column.** The stream is read from position 94. Something drew 94
  uniforms (after one 32-bit word) before the Tears column. The spike-recovery and standard-curve
  values do not match them as a uniform or normal scaling (largest |r| 0.54 and 0.61, observation
  8 above). Possible explanations: draws used for other, unpublished values, or an
  earlier version of the same script.
- **The other sheets.** The detector's original screen of the workbook (the screen's run record)
  tested 85 numeric sequences across all sheets and filed only the five Baseline-spectra
  columns (`screen/findings.v2.json`). The Hylogel 0.2% and Oculenis 0.75% absorbances, and the
  concentrations derived from them, were therefore not matched by any generator and seed of
  its main index. The spike-recovery, standard-curve and dog-info sheets are short and rounded to
  1–2 decimals, so a screen is weak there; they were also checked by hand against the stream
  positions above (see the 94-draw item).
- **What the values are.** A match shows equality with a generator's output, not how it arose.
  The paper's conclusions about spectral interference rest on these values.
- **Dog info** lists ID 5 twice and no ID 7, against eight dogs in the paper.
- Standard-curve absorbances (0.34 to 940, units not stated) are on a different scale from the
  0.005–0.02 AU baseline scans; no comparison was attempted.

## Open checks

- The original NanoDrop spectral exports for the blank tears, HA, XHA and mixtures, if they exist.
- Whether the authors' analysis code contains `np.random.seed(42)` and `uniform(0.005, 0.02)`
  (for example as a placeholder for the scans) and what used the first 94 draws.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match. It does not establish how or why the
values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `np.random.RandomState(42).randint(0, 2**16)` consumes one 32-bit word, which shifts every later
  53-bit `random_sample` double by half a draw. This is the detector's "w1" alignment. Positions
  above count doubles after that word.
- `np.random.uniform(0.005, 0.02, n)` equals `0.005 + 0.015 * random_sample(n)`.
  seeds each column's block separately; `replay.py` here is the single program the consecutive
  positions imply.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | pone.0346333.s001.xlsx [Baseline spectra], column 'Tears (AU)' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `0.005 + 0.015 * np.random.random_sample(131)` | — | 94–130 | 37 of 37 |
| F1B2 | pone.0346333.s001.xlsx [Baseline spectra], column 'HA (AU)' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `0.005 + 0.015 * np.random.random_sample(168)` | — | 131–167 | 37 of 37 |
| F1B3 | pone.0346333.s001.xlsx [Baseline spectra], column 'XHA (AU)' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `0.005 + 0.015 * np.random.random_sample(205)` | — | 168–204 | 37 of 37 |
| F1B4 | pone.0346333.s001.xlsx [Baseline spectra], column 'Tears + HA (AU' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `0.005 + 0.015 * np.random.random_sample(242)` | — | 205–241 | 37 of 37 |
| F1B5 | pone.0346333.s001.xlsx [Baseline spectra], column 'Tears + XHA (AU)' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `0.005 + 0.015 * np.random.random_sample(279)` | — | 242–278 | 37 of 37 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the recipe, checks, what is not explained, status |
| `s1_baseline_spectra.csv` | the "Baseline spectra" sheet of S1 Data, transcribed |
| `replay.py` | regenerates the 185 values with NumPy and compares every cell; exits non-zero on any mismatch |
| `checks.py` | consistency checks that need no generator, and the paper's summaries recomputed from S1 Data |
| `compare.csv` | published, generated (exact output) and diff per cell, written by `replay.py` |
| `screen/` | the detector's run metadata and findings for this paper (all sheets of S1 Data screened) |
| `sources/` | the S1 Data workbook for `checks.py` part B; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) received no specific funding for this work."
