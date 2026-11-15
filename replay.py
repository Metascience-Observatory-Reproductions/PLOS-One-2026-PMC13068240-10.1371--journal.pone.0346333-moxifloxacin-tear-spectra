"""Regenerate the "Baseline spectra" sheet of S1 Data (pone.0346333.s001.xlsx) of
"Optimizing topical antibiotic delivery in dogs: Tear film pharmacokinetics of moxifloxacin
following pre-treatment with hyaluronic acid" (PLOS One 2026, e0346333,
https://doi.org/10.1371/journal.pone.0346333) with NumPy's legacy generator, seed 42.

The sheet has 37 wavelengths (220-400 nm in steps of 5) and five absorbance columns:
Tears, HA, XHA, Tears + HA, Tears + XHA. Each column is 37 consecutive uniform draws on
[0.005, 0.02), the five columns following one another in the stream in sheet order, after
94 earlier draws whose use is not known.

Run:  python replay.py     (NumPy only; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 1e-15            # the sheet stores 15-17 significant digits; |published - generated| must be below this

# --- the generating recipe -----------------------------------------------------------------
rs = np.random.RandomState(42)
rs.randint(0, 2**16)                      # one 32-bit word is consumed first
SKIPPED = 94                              # 94 earlier uniform draws, not identified
rs.random_sample(SKIPPED)
COLUMNS = ["Tears (AU)", "HA (AU)", "XHA (AU)", "Tears + HA (AU", "Tears + XHA (AU)"]   # sheet headers, verbatim
N = 37
generated = {c: 0.005 + 0.015 * rs.random_sample(N) for c in COLUMNS}   # uniform on [0.005, 0.02)

# --- compare with the transcribed sheet ------------------------------------------------------
with open(HERE / "s1_baseline_spectra.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == N, len(rows)

header = ["Wavelength (nm)"]
for c in COLUMNS:
    header += [f"{c}_published", f"{c}_generated", f"{c}_diff"]
out, ok_count, total, worst = [], 0, 0, 0.0
per_col = {c: 0 for c in COLUMNS}
for i, r in enumerate(rows):
    line = [r["Wavelength (nm)"]]
    for c in COLUMNS:
        pub = float(r[c])
        gen = float(generated[c][i])
        d = pub - gen
        ok = abs(d) < TOL
        ok_count += ok
        per_col[c] += ok
        total += 1
        worst = max(worst, abs(d))
        line += [repr(pub), repr(gen), "0" if d == 0 else f"{d:.2e}"]
    out.append(line)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(out)

for c in COLUMNS:
    print(f"{c:18s} {per_col[c]} of {N} reproduced")
print(f"largest |published - generated| = {worst:.2e}")
print(f"{ok_count} of {total} cells reproduced.")
sys.exit(0 if ok_count == total else 1)
