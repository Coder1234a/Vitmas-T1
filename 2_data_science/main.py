"""Survival analysis on METABRIC breast cancer data. Run: python main.py [file.csv]"""
import sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter, CoxPHFitter
from lifelines.exceptions import ConvergenceError
from lifelines.statistics import multivariate_logrank_test, proportional_hazard_test

T, E = "Overall Survival (Months)", "Overall Survival Status"
N = ["Age at Diagnosis", "Tumor Size", "Lymph nodes examined positive", "Neoplasm Histologic Grade"]
G = {"ER Status": "Positive", "HER2 Status": "Positive", "Chemotherapy": "YES", "Hormone Therapy": "YES"}


# Read the file and drop patients with no usable survival time or status
def load(f):
    d = pd.read_csv(f)
    m = {T, E, "Tumor Stage", *N, *G} - set(d.columns)
    if m:
        raise KeyError(f"missing columns: {', '.join(sorted(m))}")
    a = len(d)
    d[T] = pd.to_numeric(d[T], errors="coerce")
    d["e"] = d[E].astype(str).str.upper().str.contains("DECEASED").astype(int)  # 1 = died, 0 = censored
    d = d[d[E].notna() & (d[T] > 0)].copy()
    if len(d) < 50 or d["e"].nunique() < 2:
        raise ValueError("need 50+ patients, with both deaths and censored cases")
    print(f"Rows {a} -> {len(d)} with known survival; died {d.e.sum()}, censored {(d.e == 0).sum()}")
    return d


# Fill missing numbers with the median, missing categories with the most common, then encode as 0/1
def clean(d):
    x = d[[T, "e"]].copy()
    print("\nMissing values filled:")
    for c in N:
        v = pd.to_numeric(d[c], errors="coerce")
        print(f"  {c}: {v.isna().sum()} (median {v.median():.1f})")
        x[c] = v.fillna(v.median())
    for c, p in G.items():
        print(f"  {c}: {d[c].isna().sum()} (most common: {d[c].mode()[0]})")
        x[f"{c} = {p}"] = (d[c].fillna(d[c].mode()[0]) .str.upper() == p.upper()).astype(int)
        if x[f"{c} = {p}"].nunique() < 2:
            raise ValueError(f"{c} never varies, so it cannot be used")
    return x


# Basic look at the data
def eda(d):
    f, a = plt.subplots(1, 3, figsize=(15, 4.5))
    a[0].hist(d[N[0]].dropna(), bins=30)
    a[0].set(title="Age at diagnosis", xlabel="Age (years)", ylabel="Patients")
    a[1].hist([d[T][d.e == 1], d[T][d.e == 0]], bins=30, stacked=True, label=["Died", "Censored"])
    a[1].set(title="Follow-up time", xlabel="Months", ylabel="Patients")
    a[1].legend()
    d["Tumor Stage"].value_counts().sort_index().plot.bar(ax=a[2], rot=0)
    a[2].set(title="Tumor stage (known only)", xlabel="Stage", ylabel="Patients")
    f.tight_layout()
    f.savefig("eda.png", dpi=130)


# Draw Kaplan-Meier curves for column c (or everyone), print medians and the log-rank p-value
def km(d, c, a):
    k = KaplanMeierFitter()
    g = d.dropna(subset=[c]).groupby(c) if c else [("All patients", d)]
    for n, v in g:
        if len(v) < 20:
            print(f"  {c} {n}: skipped, only {len(v)} patients")
            continue
        k.fit(v[T], v["e"], label=f"{n} (n={len(v)})").plot_survival_function(ax=a)
        print(f"  {c or 'Overall'} {n}: median survival {k.median_survival_time_:.1f} months")
    if c:
        v = d[d.groupby(c)[c].transform("size") >= 20]
        p = multivariate_logrank_test(v[T], v[c], v["e"]).p_value
        print(f"  {c} log-rank p = {p:.2g}")
    a.axhline(0.5, color="grey", ls=":")
    a.set(title=f"Survival by {c}" if c else "Overall survival", xlabel="Months", ylabel="Survival probability", ylim=(0, 1))


# Cox model: hazard ratios, assumption check, and two plots
def cox(x):
    m = CoxPHFitter().fit(x, T, "e")
    s = m.summary[["exp(coef)", "exp(coef) lower 95%", "exp(coef) upper 95%", "p"]].sort_values("exp(coef)")
    print("\nCox hazard ratios (above 1 = more risk):")
    print(s.set_axis(["HR", "low", "high", "p"], axis=1).to_string(float_format=lambda v: f"{v:.3g}"))
    print(f"Concordance {m.concordance_index_:.3f}")
    p = proportional_hazard_test(m, x, time_transform="rank").summary["p"]
    print("Effect changes over time (p < 0.05):", ", ".join(p[p < 0.05].index) or "none")
    f, a = plt.subplots(figsize=(9, 5))
    h = s["exp(coef)"]
    a.errorbar(h, s.index, xerr=[h - s.iloc[:, 1], s.iloc[:, 2] - h], fmt="o", capsize=3)
    a.axvline(1, color="red", ls="--", label="No effect")
    a.set(title="Cox hazard ratios with 95% intervals", xlabel="Hazard ratio (per year / mm / node / grade)")
    a.legend()
    f.tight_layout()
    f.savefig("cox.png", dpi=130)
    f, a = plt.subplots(figsize=(9, 5))
    m.plot_partial_effects_on_outcome(N[2], [0, 3, 10], ax=a, plot_baseline=False)
    a.set(title="Feature impact: predicted survival by positive lymph nodes", xlabel="Months", ylabel="Survival probability")
    f.tight_layout()
    f.savefig("impact.png", dpi=130)


# Run each step in order
def main(f):
    d = load(f)
    x = clean(d)
    eda(d)
    print("\nKaplan-Meier:")
    g, a = plt.subplots(1, 3, figsize=(17, 5))
    for c, b in zip([None, "ER Status", "Tumor Stage"], a):
        km(d, c, b)
    g.tight_layout()
    g.savefig("km.png", dpi=130)
    cox(x)


if __name__ == "__main__":
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "metabric.csv")
    except FileNotFoundError as e:
        sys.exit(f"File not found: {e.filename}")
    except (PermissionError, IsADirectoryError) as e:
        sys.exit(f"Cannot open file: {e}")
    except UnicodeDecodeError:
        sys.exit("The file is not plain text")
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as e:
        sys.exit(f"Broken CSV: {e}")
    except KeyError as e:
        sys.exit(f"Wrong dataset: {e.args[0]}")
    except ConvergenceError as e:
        sys.exit(f"Cox model could not be fitted: {e}")
    except ValueError as e:
        sys.exit(f"Bad data: {e}")
