# Survival Analysis: METABRIC Breast Cancer

How long do patients survive after diagnosis, and what changes the risk?

```
python main.py
```

Data: [METABRIC on Kaggle](https://www.kaggle.com/datasets/gunesevitan/breastcancermetabric), 2,509 patients. `metabric.csv` here came from a public GitHub copy with the same 2,509 rows and 34 columns.

## Preprocessing

- **Censoring:** a patient still alive at last contact is censored. We know they survived at least that long, so they stay in the data and are not counted as deaths.
- 529 rows without a usable survival time or status were dropped. That leaves 1,980 patients: 1,144 died and 836 are censored.
- Missing numbers use the median, and missing categories use the most common value.
- Yes/No and Positive/Negative columns become 1/0.

![eda](eda.png)

## Kaplan-Meier

![km](km.png)

| Group | Median survival (months) |
|---|---|
| Everyone | 156.3 |
| ER negative | 130.9 |
| ER positive | 161.1 |
| Stage 1 | 227.8 |
| Stage 2 | 140.6 |
| Stage 3 | 64.9 |

Median survival is the time by which half the patients have died. Stage separates patients strongly (log-rank p = 1.4e-23). The ER gap is weaker (p = 0.035) and the two curves cross: ER-negative patients do worse early on, but not later. Stages 0 and 4 were skipped because they have only 12 and 10 patients.

## Cox model

![cox](cox.png)

A hazard ratio (HR) above 1 means more risk, with the other features held equal.

| Feature | HR | Meaning |
|---|---|---|
| Chemotherapy | 1.53 | See the warning below |
| HER2 positive | 1.41 | 41% more risk |
| Tumor grade | 1.14 | 14% more risk per grade |
| Positive lymph nodes | 1.05 | 5% more risk per node |
| Age | 1.04 | 4% more risk per year |
| Tumor size | 1.01 | 1% more risk per mm |
| Hormone therapy, ER status | 0.98, 0.88 | Not significant |

![impact](impact.png)

## Insights and limits

- **Chemotherapy does not cause the extra risk.** It is given to sicker patients, so the model is picking up how ill they were. This is called confounding.
- Death here means death from any cause, which partly explains the strong age effect.
- Concordance is 0.664: given two patients, the model ranks who dies first correctly about 66% of the time.
- Cox assumes each effect is constant over time. The check fails for age, ER status, hormone therapy and grade, so read those HRs as averages.

Full output: [output.txt](output.txt) and [output.png](output.png).
