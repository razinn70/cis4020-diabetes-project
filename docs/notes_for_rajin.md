# Notes for Rajin (not for submission)

## Open team decisions
1. Which five indicators, and whether they are fixed in advance or ranked inside training folds.
2. Success threshold. The draft proposes 95% of the 21 predictor macro F1.
3. Duplicates: keep, drop, or compare both (draft says compare).
4. BMI of 60 or more (868 rows): keep, cap or flag.
5. Who owns the private GitHub repo, and whether the CSV is committed.
6. Whether Parts 1 and 2 already fix the metric or the five indicators. If so, the draft follows them.

## How the draft maps to the report rubric
| Rubric item (points) | Where the proposal sets it up |
|---|---|
| Problem and success metric (10) | Metric paragraph, proposed threshold |
| Data wrangling (25) | Type casting, duplicate comparison, BMI review, 1,834 conflicting patterns |
| EDA (10) | Done after the split, on training data only |
| Modelling and baseline (20) | Majority baseline, logistic regression, gradient boosting, same conditions for 5 vs 21 |
| Evaluation and error analysis (20) | Macro F1, CI on the difference, prediabetes recall, group recall, duplicate free test rows |
| Ethics and limitations (10) | Self reported labels, one survey year, association only, not clinical |
| Reproducibility (5) | Seed 4020, pipelines, repo with pinned environment |

## Requirement status
| Requirement | Status |
|---|---|
| Dataset, size, fields, source, loaded sample | Drafted from real output |
| Planned approach | Drafted |
| Exact Part 3 and Part 4 headings, consistency with Parts 1 and 2 | Blocked until the template is shared |
| Team, roles, timeline | Teammate's parts |
| Two page limit | Check once all parts are in one document |
| Private GitHub repo | Committed locally; this session cannot create new GitHub repos |

## AI use disclosure (draft)
Rajin Uddin used Claude (Anthropic) to help write the data inspection script and notebook, check the dataset documentation (UCI, Kaggle, BRFSS 2015 codebook), draft the dataset and planned approach sections, and set up the repository. All dataset figures come from running that code on our CSV. Rajin reviewed and edited the text and can explain all of it.

## What each part means, in plain terms
**The inspection script** only reads the file. `df.shape` gives rows and columns, `df.head()` shows the first five rows, `value_counts()` counts each class, `isna()` looks for blanks, and the range checks confirm each column only holds the codes the survey uses (yes/no columns hold 0 or 1, Age runs 1 to 13). `duplicated()` flags rows that exactly copy an earlier row.

**Duplicates are kept for now** because the survey is mostly yes/no questions. Lots of healthy people answer identically, so a repeat is not proof of the same person twice. Deleting them would mostly shrink the no diabetes group and change the balance, so we test both ways.

**Conflicting patterns** are identical answers with different labels. No model can get both right, so they set a ceiling on performance. That is a good point to raise in the report.

**Macro F1 instead of accuracy.** 84% of people have no diabetes, so always guessing "no diabetes" is 84% accurate but useless. Macro F1 scores each class on its own and averages them. Always guessing class 0 gives about 0.91 for class 0 and 0 for the other two, so the average is 0.30.

**Locking the test set** is like not looking at the final exam while studying. If feature choice or tuning sees the test data, the score stops meaning anything. That is data leakage. Pipelines prevent it by learning things like scaling averages from training folds only.

**Testing on rows with no copy in training** matters because a duplicate in both train and test is an easy, memorised answer that inflates the score.

**Two models.** Logistic regression gives each feature a weight you can explain. Gradient boosting stacks many small decision trees, each fixing the last one's mistakes, so it picks up patterns like BMI mattering more at older ages. If five indicators hold up for both, the result is more convincing.

**Class weights** make mistakes on rare classes cost more, so the model cannot just ignore prediabetes (under 2% of rows).

**Bootstrap confidence interval.** Resample the test set many times, recompute the 5 vs 21 difference each time, and see how much it moves. If the interval is narrow and small, the five indicators really are close.
