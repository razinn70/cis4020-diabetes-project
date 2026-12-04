# Preprocessing log

**Owner:** Tylen Callander · **Scripts:** `src/preprocessing/00_inspection.py` to `05_cv_folds.py`, `src/eda/01` to `03` · **Seed:** 4020

This log records every data preparation decision, the evidence behind it and where it comes from. Each number is copied from a script report in `outputs/preprocessing/` or `outputs/eda/`, so the final report can cite this file and anyone can re-run the scripts to check it.

**Data:** `diabetes_012_health_indicators_BRFSS2015.csv`, 253,680 rows × 22 columns, SHA256 `a971809d…9f78f9861`.

## Summary of decisions

| # | Issue | Decision | Reason | Script |
|---|---|---|---|---|
| 1 | All 22 columns load as `float64` | Cast to `int64` | Every value is a whole number, so nothing is lost | 01 |
| 2 | Values outside the codebook | None found; nothing changed | Every column is inside its documented range, there are no missing cells, and no BRFSS "don't know / refused" codes remain | 01 |
| 3 | 23,899 exact repeated rows (9.42%) | **Keep all rows** and group identical answer patterns | Dropping them would remove 11.07% of class 0 but only 0.04% of prediabetes, distorting the class mix | 02 |
| 4 | 1,834 patterns with identical answers but different labels (6,120 rows) | Keep; record as unavoidable error | These rows are real, irreducible label noise | 02 |
| 5 | Extreme BMI (868 rows ≥ 60, 54 rows ≥ 90) | **Keep as recorded** | A decision tree is not pulled by extreme values, and any cut-off would be arbitrary | 03 |
| 6 | Shared train/test split | Stratified, grouped 80/20 split saved to `data/splits/test_row_ids.csv` | Class shares are preserved, and no answer pattern appears in both partitions | 04 |
| 7 | Encoding | None applied | Trees need no scaling, binaries are already 0/1, and ordinal codes keep their order as integers | — |
| 8 | Class imbalance | Not resampled; handled in modelling with `class_weight="balanced"`, selected by tuning for both trees | Reweighting happens inside training only, and macro-F1 is the main metric | — |
| 9 | Reproducible tuning | Fixed cross-validation folds saved to `data/splits/cv_folds.csv` | Newer scikit-learn versions shuffle groups differently, so saving the folds keeps tuning identical in any version | 05 |

## 00 · Inspection (proposal stage, Rajin)

`00_inspection.py` produced the figures quoted in the proposal:
- 253,680 × 22, with a class mix of 84.24 / 1.83 / 13.93%
- 0 missing cells
- 23,899 repeated rows
- 1,834 conflicting predictor patterns

It changes nothing. Steps 01 to 05 below act on its findings.

## 01 · Validation

- The file matches the expected SHA256.
- It has the target `Diabetes_012` plus the 21 documented predictors.
- It has 0 missing cells and 0 non-whole numbers.
- Every column is inside its codebook range:

  | Columns | Allowed | Observed |
  |---|---|---|
  | `Diabetes_012` | 0–2 | 0–2 |
  | 14 binary columns | 0–1 | 0–1 |
  | `GenHlth` | 1–5 | 1–5 |
  | `Age` | 1–13 | 1–13 |
  | `Education` | 1–6 | 1–6 |
  | `Income` | 1–8 | 1–8 |
  | `MentHlth`, `PhysHlth` | 0–30 | 0–30 |
  | `BMI` | numeric | 12–98 |

- 0 BRFSS non-response codes (7, 9, 77, 99, …) remain where they would be illegal values.

**Decision:** the only cleaning step is converting every column from `float64` to `int64`. No rows are dropped, and no values are capped, scaled or encoded.

## 02 · Repeated records

| Measure | Value |
|---|---|
| Extra copies (`duplicated(keep="first")`) | 23,899 (9.42%) |
| Rows involved in any repeat group | 35,086 |
| Rows left if deduplicated | 229,781 |
| Largest identical group | 59 rows |
| Groups with ≥ 10 rows | 339 |
| Distinct 21-answer patterns | 227,908 |

| Class | Rows | Extra copies | % of class | Class % now | Class % if deduplicated |
|---|---|---|---|---|---|
| no diabetes | 213,703 | 23,648 | 11.07 | 84.24 | 82.71 |
| prediabetes | 4,631 | 2 | 0.04 | 1.83 | 2.01 |
| diabetes | 35,346 | 249 | 0.70 | 13.93 | 15.27 |

**Who the copies are.** Compared with all rows, the copies report:
- far fewer bad physical health days (0.08 vs 4.24) and mental health days (0.10 vs 3.18)
- lower BMI (25.5 vs 28.4) and better general health (1.65 vs 2.51)
- less high blood pressure (0.18 vs 0.43) and more physical activity (0.98 vs 0.76)
- higher income (7.63 vs 6.05) and education (5.72 vs 5.05)

These are healthy profiles at the floor or ceiling of most scales, so different people easily give identical answers. BRFSS has no respondent ID, so a true duplicate cannot be told apart from a coincidence.

**Decision:** keep every row. Give each distinct 21-answer pattern a `group_id`, so the split keeps it inside one partition. This is the proposal's "keep identical records within one partition". Grouping on the 21 predictors, not all 22 columns, also keeps the conflicting patterns together.

**Conflicting patterns as a ceiling.** For rows with identical answers, a model can only predict that pattern's most common label.

| Class | Rows in a conflicting pattern | Wrong even for a perfect model | % of class |
|---|---|---|---|
| no diabetes | 4,096 | 43 | 0.02 |
| prediabetes | 338 | 309 | 6.67 |
| diabetes | 1,686 | 1,593 | 4.51 |

Overall accuracy is capped at 99.23%, which barely matters. **Prediabetes recall from the 21 indicators, however, is capped near 93%.** With only five indicators, far more respondents share identical answers, so the cap is lower. This belongs in the report's limitations and error analysis.

## 03 · Unusual values (BMI)

Every other column is a bounded code already checked in 01, so BMI is the only column that can hold implausible values. BMI runs from 12 to 98, with a median of 27 and a mean of 28.38.

| Class | ≥ 50 | ≥ 60 | ≥ 70 | ≥ 80 | ≥ 90 |
|---|---|---|---|---|---|
| no diabetes | 1,617 | 651 | 506 | 235 | 44 |
| prediabetes | 79 | 21 | 12 | 4 | 1 |
| diabetes | 851 | 196 | 81 | 42 | 9 |
| total | 2,547 | 868 | 599 | 281 | 54 |
| % of all rows | 1.00 | 0.34 | 0.24 | 0.11 | 0.02 |

BRFSS computes BMI from self-reported height and weight, so some of the top values are probably reporting errors.

**Decision:** keep BMI as recorded, for three reasons:
- A decision tree splits on thresholds, so a BMI of 98 lands in the same branch as any value above the top split.
- Any cap would be an arbitrary cut-off.
- The extreme values are a small share of rows (0.34% at 60 or more).

If the team later decides to cap, the cut-off must be chosen from the training set only.

## 04 · Shared train/test split

The split uses `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=4020)`, with the first fold as the test set.

| | All | Train | Test |
|---|---|---|---|
| Rows | 253,680 | 202,945 (80.00%) | 50,735 (20.00%) |
| % no diabetes | 84.24 | 84.24 | 84.24 |
| % prediabetes | 1.83 | 1.83 | 1.83 |
| % diabetes | 13.93 | 13.93 | 13.93 |

- **Answer patterns in both train and test: 0.** The script asserts this.
- The test rows are saved to `data/splits/test_row_ids.csv`. `row_id` is the 0-based row position in the raw CSV. Everyone uses this file, and nobody re-splits. The test set stays locked until final evaluation.
- The split was reproduced on a second machine with identical test rows.
- **Overlap on the five indicators.** Only 4,663 distinct combinations of the five indicators exist, so 99.5% of test rows have five-indicator values that also occur in training. This is unavoidable and is not leakage: the rows belong to different respondents, and their full 21-answer patterns never cross partitions.

## 05 · Fixed cross-validation folds

Section 6 of the team notebook tunes both trees with 5-fold cross-validation on the training set, grouping identical 21-answer patterns so none is in both a training fold and its validation fold. The folds were drawn in Colab with `StratifiedGroupKFold(5, shuffle=True, random_state=4020)` under scikit-learn 1.6.1.

scikit-learn 1.8 changed how `StratifiedGroupKFold` shuffles groups, so the same seed gives different folds in newer versions. The top settings for the 21-indicator tree are a near tie, so different folds select a different tree: under scikit-learn 1.9.1 the notebook picked a depth 30 unweighted tree, and the test gap changed from 0.0039 to 0.0133.

**Decision:** save the original folds to `data/splits/cv_folds.csv` (202,945 training rows, fold 1 to 5) and have the notebook read them, like the test split. `05_cv_folds.py` reproduces the scikit-learn 1.6.1 shuffle exactly and checks the result.

| Fold | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Rows | 40,708 | 40,351 | 40,846 | 40,302 | 40,738 |

Class shares stay within 0.3 percentage points of the training set in every fold, and no answer pattern appears in two folds. With the saved folds, a full rerun reproduces the published results in any scikit-learn version (best CV macro F1 0.3825 and 0.4043, the same tuned settings, and test macro F1 0.3943 and 0.3982).

## Input sets for modelling

`src/preprocessing/common.py` defines:
- `FIVE = ["Age", "BMI", "HighBP", "HighChol", "PhysActivity"]`
- `ALL_21`: all 21 predictors, in file order

No encoding is needed for decision trees:
- The 14 binary columns are already 0/1.
- `Age`, `GenHlth`, `Education` and `Income` are ordinal codes whose integer order is meaningful; one-hot encoding would discard that order.
- `BMI`, `MentHlth` and `PhysHlth` are numeric. Trees are unaffected by scale, so they are not standardised.

## EDA findings (training set only)

1. **Imbalance.** The training classes are 170,963 / 3,705 / 28,277 (84.24 / 1.83 / 13.93%). Always predicting "no diabetes" scores 84.2% accuracy with 0 recall on the other two classes, which supports macro-F1 as the main metric.
2. **Prediabetes sits between the other two classes, closer to diabetes, on every selected indicator.**

   | Indicator | No diabetes | Prediabetes | Diabetes |
   |---|---|---|---|
   | High blood pressure | 37.1% | 62.7% | 75.4% |
   | High cholesterol | 37.9% | 62.4% | 67.0% |
   | Physically active | 77.9% | 68.0% | 63.4% |
   | Median BMI | 27 | 30 | 31 |

   Expect many prediabetes rows to be predicted as diabetes. This is a key point for the error analysis.
3. **Age.** The diabetes share climbs from 1.33% at 18–24 to a peak of 21.87% at 70–74, then falls to 18.48% at 80+. The prediabetes share stays between 0.40% and 2.67% in every age band.
4. **Strength of each indicator** (mutual information with the class).
   - GenHlth is strongest, at 0.047.
   - Four of the five selected indicators rank 2nd to 5th: HighBP (0.038), BMI (0.030), Age (0.022) and HighChol (0.022).
   - **PhysActivity ranks only 11th (0.007)**, below DiffWalk, Income, PhysHlth and HeartDiseaseorAttack.
   - So the 21-indicator model has a stronger signal available, GenHlth above all, which suggests the 21 − 5 gap will be positive.
   - Spearman correlations with the class put the same three on top: GenHlth (0.296), HighBP (0.272) and BMI (0.236).
5. **Overlap among the 21 indicators.** The strongest correlations are moderate, and no pair is close to duplicating another:
   - Education–Income: 0.454
   - GenHlth–PhysHlth: 0.451
   - GenHlth–DiffWalk: 0.422
   - PhysHlth–DiffWalk: 0.415
   - HighBP–Age: 0.345

   Decision trees handle correlated inputs without problems.

The figures are in `outputs/eda/figures/`:
- `01_class_counts.png`
- `02_binary_indicators_by_class.png`
- `03_age_by_class.png`
- `04_bmi_by_class.png`
- `05_mutual_information.png`
- `06_spearman_heatmap.png`
