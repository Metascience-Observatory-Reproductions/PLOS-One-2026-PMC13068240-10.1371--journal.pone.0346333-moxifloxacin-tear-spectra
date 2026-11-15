"""Consistency checks that need no random-number generator.

Part A uses only s1_baseline_spectra.csv (the transcribed "Baseline spectra" sheet).
Part B recomputes summaries the paper reports from the other sheets of S1 Data; it needs
sources/pone.0346333.s001.xlsx (the article's open-access supplementary file, kept out of git).
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "s1_baseline_spectra.csv", encoding="utf-8")))
cols = [k for k in rows[0] if k != "Wavelength (nm)"]
wl = np.array([float(r["Wavelength (nm)"]) for r in rows])
V = np.array([[float(r[c]) for c in cols] for r in rows])

print("== A. The Baseline spectra sheet ==")
print(f"1. wavelengths {wl[0]:.0f}-{wl[-1]:.0f} nm in steps of {np.unique(np.diff(wl))} nm, {len(wl)} rows, {len(cols)} columns, {V.size} values")
print(f"2. range of all values: min {V.min():.6f}, max {V.max():.6f} (paper: baseline absorbance '<= 0.02 AU');"
      f" per column max: " + ", ".join(f"{m:.4f}" for m in V.max(0)))
u = (V - 0.005) / 0.015
ks = stats.kstest(u.ravel(), "uniform")
print(f"3. all values vs uniform[0.005, 0.02]: mean {V.mean():.5f} (expected 0.0125), KS statistic {ks.statistic:.3f}, p = {ks.pvalue:.2f}")
# a recorded spectrum is a smooth curve of wavelength; here neighbouring wavelengths are unrelated
ac = [np.corrcoef(V[:-1, j], V[1:, j])[0, 1] for j in range(V.shape[1])]
print("4. lag-1 autocorrelation across wavelength, per column: " + ", ".join(f"{a:+.2f}" for a in ac))
md = np.abs(np.diff(V, axis=0)).mean(0) / (V.max(0) - V.min(0))
print("   mean |step to the next wavelength| as a fraction of the column's range: " + ", ".join(f"{m:.2f}" for m in md))
C = np.corrcoef(V.T)
off = np.abs(C[np.triu_indices(5, 1)])
print(f"5. correlation between the five columns: largest |r| = {off.max():.2f} (10 pairs; the two mixtures are not related to their parts)")
for mix, a in (("Tears + HA (AU", "HA (AU)"), ("Tears + XHA (AU)", "XHA (AU)")):
    j, k, t = cols.index(mix), cols.index(a), cols.index("Tears (AU)")
    print(f"   {mix}: r with Tears {C[j, t]:+.2f}, r with {a} {C[j, k]:+.2f}, mean {V[:, j].mean():.4f} vs Tears {V[:, t].mean():.4f} / {a} {V[:, k].mean():.4f}")
print(f"6. column maxima at wavelengths (nm): " + ", ".join(f"{wl[i]:.0f}" for i in V.argmax(0)) + "; minima: " + ", ".join(f"{wl[i]:.0f}" for i in V.argmin(0)))
ndig = [len(r[c].replace("0.", "", 1).lstrip("0")) for r in rows for c in cols]
print(f"7. significant digits per value: min {min(ndig)}, max {max(ndig)}")

print("\n== B. The other sheets of S1 Data, against the paper's text ==")
xl = HERE / "sources" / "pone.0346333.s001.xlsx"
try:
    import openpyxl
    wb = openpyxl.load_workbook(xl)
except Exception as e:  # noqa: BLE001
    print(f"(skipped: {xl.name} not available: {e})")
    raise SystemExit(0)

# the transcription equals the workbook
ws = wb["Baseline spectra"]
wbv = np.array([[c for c in r[1:6]] for r in list(ws.iter_rows(values_only=True))[1:]], float)
print(f"8. s1_baseline_spectra.csv equals the workbook sheet: {bool(np.array_equal(wbv, V))}")

ws = wb["Spike recovery"]
sp = [(ws.cell(r, 1).value, ws.cell(r, 2).value, np.array([ws.cell(r, c).value for c in (3, 4, 5)], float)) for r in range(2, 11)]
means = [v.mean() for _, _, v in sp]
cvs = [v.std(ddof=1) / v.mean() * 100 for _, _, v in sp]
print(f"9. spike recovery: mean recoveries {min(means):.1f}%-{max(means):.1f}% (paper 97.7%-99.1%), largest CV {max(cvs):.2f}% (paper <= 2.2%)")

ws = wb["Standard curve"]
x = np.array([ws.cell(r, 6).value for r in range(2, 10)], float)
y = np.array([ws.cell(r, 7).value for r in range(2, 10)], float)
r2 = np.corrcoef(x, y)[0, 1] ** 2
print(f"10. calibration: R^2 of mean absorbance vs concentration = {r2:.3f} (paper 0.995)")

def blocks(name):
    rws = list(wb[name].iter_rows(values_only=True))
    out, cur = {}, None
    for r in rws:
        if r[6] in ("Control", "Hylogel", "Oculenis"):
            cur = r[6]; out[cur] = {}
        elif cur and isinstance(r[6], (int, float)) and r[7] is not None:
            out[cur][r[6]] = np.array(r[7:15], float)
    return out

def auc(b):
    t = np.array(sorted(b)); m = np.array([b[k] for k in t])        # (times, dogs)
    return np.trapezoid(m, t, axis=0) if hasattr(np, "trapezoid") else np.trapz(m, t, axis=0)

paper = {"Hylogel 0.2%": {1: ((1070, 369), (893, 325)), 5: ((719, 279), (446, 208)), 10: ((533, 196), (341, 176))},
         "Oculenis 0.75%": {1: ((1222, 131), (985, 240)), 5: ((772, 103), (570, 158)), 10: ((585, 44), (393, 108)), 15: ((377, 50), (250, 62))}}
n = 11
for sheet, trt in (("Hylogel 0.2%", "Hylogel"), ("Oculenis 0.75%", "Oculenis")):
    b = blocks(sheet)
    for t, (pt, pc) in paper[sheet].items():
        a, c = b[trt][t], b["Control"][t]
        ok = (round(a.mean()), round(a.std(ddof=1)), round(c.mean()), round(c.std(ddof=1))) == (*pt, *pc)
        print(f"{n}. {trt} {t} min: treated {a.mean():.0f} ± {a.std(ddof=1):.0f}, control {c.mean():.0f} ± {c.std(ddof=1):.0f}; paper {pt[0]} ± {pt[1]} vs {pc[0]} ± {pc[1]}: {'match' if ok else 'DIFFERENT'}")
        n += 1
    A, Cn = auc(b[trt]), auc(b["Control"])
    p = stats.ttest_rel(A, Cn).pvalue
    print(f"{n}. {trt} AUC 0-480 (trapezoid): {A.mean():.0f} ± {A.std(ddof=1):.0f} vs control {Cn.mean():.0f} ± {Cn.std(ddof=1):.0f}, paired t-test p = {p:.3f}")
    n += 1
print("   paper: Hylogel 37,104 ± 34,774 vs 20,693 ± 13,891, p = 0.154; Oculenis 47,929 ± 15,451 vs 24,417, p = 0.005")

# concentration is a linear function of absorbance on the treatment sheets
rws = [r for r in wb["Hylogel 0.2%"].iter_rows(values_only=True)][1:] + [r for r in wb["Oculenis 0.75%"].iter_rows(values_only=True)][1:]
ab = np.array([(r[3], r[4]) for r in rws if isinstance(r[3], (int, float))], float)
pf = np.polyfit(ab[:, 0], ab[:, 1], 1)
print(f"{n}. concentration = {pf[0]:.4f} * absorbance {pf[1]:+.3f} on the two treatment sheets ({len(ab)} rows, largest residual {np.abs(np.polyval(pf, ab[:, 0]) - ab[:, 1]).max():.3f} ug/mL)")
n += 1
dog = [r for r in wb["Dog info"].iter_rows(values_only=True)][1:]
ids = [r[0] for r in dog if r[0] is not None]
print(f"{n}. Dog info IDs: {ids} (paper: eight dogs; ID 5 listed twice, ID 7 absent)")

# Could the 94 draws before the first spectrum column be the spike-recovery or standard-curve values?
n += 1
rs = np.random.RandomState(42); rs.randint(0, 2**16); uni = rs.random_sample(94)
rs = np.random.RandomState(42); nrm = rs.standard_normal(94)
spike = np.array([v for _, _, vv in sp for v in vv])
std = np.array([wb["Standard curve"].cell(r, c).value for r in range(2, 10) for c in (2, 3, 4)], float)
best = {}
for name, vals in (("spike recovery (27 values)", spike), ("standard curve (24 values)", std)):
    m = 0.0
    for s in (uni, nrm):
        for st in range(0, 94 - len(vals) + 1):
            for v in (vals, vals.reshape(-1, 3).T.ravel()):
                m = max(m, abs(np.corrcoef(s[st:st + len(v)], v)[0, 1]))
    best[name] = m
print(f"{n}. largest |r| between draws 0-93 (uniform or normal) and " + "; ".join(f"{k}: {v:.2f}" for k, v in best.items()) + " (a match would give ~1.0)")
