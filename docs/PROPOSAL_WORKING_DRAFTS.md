# Rajin's Proposal Work: Parts 3 and 4 (PROVISIONAL)

> **Status, 20 Oct 2026.** The team template `CIS4020_Project_Proposal.docx` and the completed Parts 1 and 2 have not been seen yet. The text below is written as **content blocks** that match what the course handout requires. They are **not** yet placed under Part 3 or Part 4 because those headings are unconfirmed. Once the template arrives, the blocks get the exact headings, are trimmed to fit, and are checked against Parts 1 and 2.
>
> Every number below comes from `src/inspect_data.py` (see `outputs/inspection_report.txt`). No models have been trained.

---

## Block A: Dataset (about 190 words plus sample)

We use the three class version of the CDC Diabetes Health Indicators dataset (UCI #891, DOI 10.24432/C53919), distributed as `diabetes_012_health_indicators_BRFSS2015.csv` through the Kaggle source linked from the UCI page. Each row is one adult's answers to the CDC's 2015 Behavioral Risk Factor Surveillance System (BRFSS) telephone survey. The file has **253,680 rows and 22 columns**: the target `Diabetes_012` (0 = no diabetes or diabetes only during pregnancy, 1 = prediabetes, 2 = diabetes) and **21 predictors**. Fourteen are binary (e.g., HighBP, HighChol, Smoker, PhysActivity, DiffWalk, Sex), four are ordinal codes (GenHlth 1 to 5, Age in 13 five year bands, Education 1 to 6, Income 1 to 8), two count days in the past month (MentHlth, PhysHlth, 0 to 30), and BMI is numeric (12 to 98). The UCI summary mentions 35 features including lab results; its variable table and our file contain 21 survey predictors and no lab values.

Our checks found no missing cells and every value inside its documented coding. The classes are imbalanced: 213,703 (84.24%), 4,631 (1.83%) and 35,346 (13.93%). There are 23,899 exact duplicate rows (9.42%), almost all in class 0. Because most answers are yes/no or banded, identical rows may be different people, so we will compare results with and without them. We will also review the 868 rows with BMI of 60 or more rather than drop them automatically.

**Loaded sample** (paste as monospaced text, about 7 pt, so all 22 columns fit):
```
>>> df.shape
(253680, 22)
>>> df.head()
   Diabetes_012  HighBP  HighChol  CholCheck   BMI  Smoker  Stroke  HeartDiseaseorAttack  PhysActivity  Fruits  Veggies  HvyAlcoholConsump  AnyHealthcare  NoDocbcCost  GenHlth  MentHlth  PhysHlth  DiffWalk  Sex   Age  Education  Income
0           0.0     1.0       1.0        1.0  40.0     1.0     0.0                   0.0           0.0     0.0      1.0                0.0            1.0          0.0      5.0      18.0      15.0       1.0  0.0   9.0        4.0     3.0
1           0.0     0.0       0.0        0.0  25.0     1.0     0.0                   0.0           1.0     0.0      0.0                0.0            0.0          1.0      3.0       0.0       0.0       0.0  0.0   7.0        6.0     1.0
2           0.0     1.0       1.0        1.0  28.0     0.0     0.0                   0.0           0.0     1.0      0.0                0.0            1.0          1.0      5.0      30.0      30.0       1.0  0.0   9.0        4.0     8.0
3           0.0     1.0       0.0        1.0  27.0     0.0     0.0                   0.0           1.0     1.0      1.0                0.0            1.0          0.0      2.0       0.0       0.0       0.0  0.0  11.0        3.0     6.0
4           0.0     1.0       1.0        1.0  24.0     0.0     0.0                   0.0           1.0     1.0      1.0                0.0            1.0          0.0      2.0       3.0       0.0       0.0  0.0  11.0        5.0     4.0
```

---

## Block B: Planned approach (about 260 words)

*All steps below are planned, not yet done.*

1. **Fix the metric first.** Primary metric: macro F1 on a held out test set, supported by per class precision, recall, F1 and a confusion matrix. Accuracy alone would reward a model that never predicts prediabetes.
2. **Split once.** 80/20 stratified train/test split with seed 4020. The test set stays untouched until final evaluation. All tuning uses 5 fold stratified cross validation on the training set.
3. **Prepare and explore (training data only).** Decide how to handle duplicates and extreme BMI values; compare each predictor's distribution across the three classes.
4. **Choose the five indicators without the test set** (method to be agreed; see options below).
5. **Feature engineering.** Keep ordinal codes in order; scale inside a scikit learn Pipeline so scaling is learned from training folds only; try BMI categories if EDA supports it.
6. **Model.** Baseline: a DummyClassifier that always predicts the majority class (its macro F1 is about 0.30, worked out from the class shares alone). Stronger models: multinomial logistic regression with class weights (interpretable) and histogram gradient boosting with class weights (captures nonlinear effects, fast on 250k rows). Each model is trained on the 5 and the 21 predictor sets with the same folds, seed and tuning budget. Any resampling happens only inside training folds.
7. **Evaluate the trade off.** Report test macro F1 for 5 vs 21 predictors, their difference with a bootstrap 95% confidence interval, and prediabetes recall separately. Error analysis focuses on which classes get confused, especially prediabetes vs no diabetes.
8. **Demo and reflection.** A notebook widget takes the five indicators and shows predicted class probabilities. We will discuss self reported answers, a single US survey year, recall gaps across Sex, Age and Income groups, and that this is not a diagnostic tool.

**Proposed success criterion (needs team agreement):** the five indicator model reaches at least 95% of the 21 predictor model's test macro F1, and both beat the baseline.

---

## Options for choosing the five indicators (team decision)

| Option | How | Strength | Risk |
|---|---|---|---|
| A. Fixed in advance | Pick from commonly cited risk factors, e.g. HighBP, HighChol, BMI, GenHlth, Age | Simple, explainable, no leakage at all | Needs a citation; may not be the best five |
| B. Learned from training folds | Rank predictors by mutual information or L1 logistic weights inside each training fold, keep the top five | Data driven | Must be done inside CV to avoid leakage; the five may differ by fold |
| C. A as main, B as a check (**suggested**) | Report A, then show whether B picks the same five | Best of both, strong talking point | Slightly more work |

The example five in Option A are a suggestion only, not a team decision.

---

## Unresolved team decisions
1. Which five indicators, and selection method (A, B or C above).
2. Success threshold (95% of 21 predictor macro F1 is a proposal).
3. Keep or drop the 23,899 duplicate rows (dropping removes 11.07% of class 0 but only 0.04% of class 1).
4. Keep, cap or flag BMI values of 60 or more (868 rows).
5. Which stronger models to commit to.
6. Whose GitHub account owns the private repo, and whether the CSV is committed.
7. Whether Parts 1 and 2 already state a metric or the five indicators (would override the above).

---

## Requirement checklist

| Proposal requirement (course handout) | Status | Owner |
|---|---|---|
| Task and success measure | Pending: metric proposed, threshold unagreed; may sit in Parts 1 to 2 | Teammate / team |
| Dataset: source, size, key fields, how obtained | Drafted (Block A) | Rajin |
| Loaded sample, `df.head()` and `df.shape` | Done, real output | Rajin |
| Planned approach | Drafted (Block B) | Rajin |
| Team and roles | Outside my scope | Parts 5 to 7 owner |
| Timeline | Outside my scope | Parts 5 to 7 owner |
| Whole proposal 1 to 2 pages | Pending: needs full document | Team |
| Exact Part 3 and Part 4 headings | **Blocked: template not seen** | Rajin |
| Consistency with Parts 1 and 2 | **Blocked: not seen** | Rajin |
| Repo skeleton (README, env file, inspection code) | Done locally | Rajin |
| Private GitHub repo created | **Blocked** (see below) | Rajin |
| AI use disclosure | Drafted below | Rajin |

**GitHub blocker.** This session is signed in to GitHub as `razinn70` but is not permitted to create new repositories. The repository is committed locally and ready to push. Next step: create an empty **private** repository on github.com (no README, no .gitignore), then either push it yourself (commands in the reply) or send me its name and I can attach it and push. Collaborators should only be invited once the team confirms usernames.

---

## AI use disclosure (draft)

> Rajin Uddin used Claude (Anthropic) to help write the data inspection script and notebook, check the dataset's documentation (UCI, Kaggle and the BRFSS 2015 codebook), draft the dataset description and planned approach, and set up the repository files. All dataset figures come from running that code on our CSV. Rajin reviewed, edited and can explain all submitted text and code.

---

## Plain language explanation (for defending this in class)

**What the script does.** It opens the CSV and only looks; it never changes anything. `df.shape` tells you the size (rows, columns). `df.head()` shows the first five rows. `value_counts()` counts how many people are in each diabetes class. `isna()` looks for blank cells, and there are none. For each column it checks that values stay inside the codes the survey uses, for example yes/no columns only hold 0 or 1 and Age only goes from 1 to 13. `duplicated()` finds rows that are exact copies of an earlier row.

**Why duplicates are not deleted yet.** Think of a quiz with 21 mostly yes/no questions. Many healthy young people will give the exact same answers, so a copy does not mean the same person answered twice. Deleting them would remove about 11% of the "no diabetes" group but almost none of the other groups, which changes the balance. So we test both ways.

**Why not accuracy.** 84% of people have no diabetes. A model that always says "no diabetes" is 84% accurate and completely useless. Macro F1 scores each class separately and averages them, so doing badly on prediabetes pulls the score down.

**Why the test set is locked away.** It is like the final exam. If you peek at it while studying (choosing features, tuning), your grade stops meaning anything. That peeking is called data leakage.

**Why a Pipeline.** Steps like scaling learn numbers (averages) from data. Putting them inside a Pipeline makes sure those numbers come only from training data in each fold.

**Why two stronger models.** Logistic regression is easy to explain (each feature gets a weight). Gradient boosting builds many small decision trees that fix each other's mistakes, so it catches patterns like "BMI matters more at older ages". Using both shows whether five indicators hold up for a simple and a flexible model.

**Why class weights.** Prediabetes is under 2% of rows. Class weights tell the model that a mistake on a rare class costs more, so it does not just ignore that class.

**Baseline 0.30.** If you always guess class 0, F1 for class 0 is about 0.91 and F1 for the other two is 0, so the average is about 0.30. Any real model has to clearly beat that.
