# Notes for Rajin (not for submission)

## Things to raise with the team
1. **Length.** The course limit is 1 to 2 pages. My two parts take about 1.3 pages, and Parts 1 and 2 about 0.6. The team will need to trim, or move the df.head() image to a smaller size.
2. **Part 5 roles.** The template's placeholder roles give "data acquisition, cleaning, EDA" to Tylen, but you did the data inspection and wrote the methodology. Part 5 should say what you actually own (dataset, methodology, repository).
3. **Part 7 needs your citation.** Give the Part 7 owner this:
   CDC Diabetes Health Indicators [Dataset]. (2017). UCI Machine Learning Repository. https://doi.org/10.24432/C53919. Three class file from A. Teboul, Diabetes Health Indicators Dataset, Kaggle, 2021, CC0.
4. **One model only.** Part 2 commits to a decision tree. That meets the "at least one stronger model" rule. A random forest would be an easy extra later if the team wants it.
5. **Duplicates.** Part 4 proposes reporting results both with and without them. Confirm the team is fine with that.
6. **GitHub owner.** Agree whose account owns the private repo.

## How the course rubric is covered
| Report rubric item (points) | Where the proposal sets it up |
|---|---|
| Problem and success metric (10) | Parts 1 and 2 (Sanjida) |
| Data wrangling (25) | Part 3 quality findings, Part 4 cleaning row |
| EDA (10) | Part 4 EDA row |
| Modelling and baseline (20) | Part 4 models row |
| Evaluation and error analysis (20) | Part 4 evaluation row |
| Ethics and limitations (10) | Part 3 limitations, Part 7 |
| Reproducibility (5) | Seed, SHA256 hash, repo, demo row |

## AI use disclosure (for Part 7)
Rajin Uddin used Claude (Anthropic) to help write the data inspection script, check the dataset documentation, draft Parts 3 and 4, and set up the repository. All dataset figures come from running that code on our CSV. Rajin reviewed and edited the text and can explain all of it.

## Explaining Part 3, line by line
**Source and license.** The CDC runs a yearly phone survey of US adults called BRFSS. Someone on Kaggle took the 2015 survey (441,455 people, 330 questions), kept 21 questions related to diabetes, and published the cleaned file. CC0 means anyone can use it for anything.

**Target field.** Diabetes_012 is the answer we predict. 0 means no diabetes, 1 prediabetes, 2 diabetes.

**Stored as floats.** Every value looks like 1.0 instead of 1. Harmless, but we convert them to whole numbers as a tidy cleaning step.

**Class imbalance.** 84% of people are class 0, and less than 2% are prediabetes. A model can look accurate while ignoring prediabetes completely.

**Duplicates.** The survey is mostly yes/no questions, so many healthy people give exactly the same answers. A repeated row is not proof of the same person twice. Deleting repeats would mostly shrink class 0 and change the balance, so we test both ways.

**1,834 conflicting patterns.** These are identical sets of answers with different labels. No model can get both right, so they set a ceiling on performance. Good point for the report.

**Self reported labels.** People who have diabetes but were never diagnosed are counted as class 0. The labels are not perfect.

**35 vs 21 features.** The course handout copies the UCI summary, which says 35 features with lab results. The actual file has 21 survey answers and no lab tests. We report what the file contains.

## Explaining Part 4, row by row
**Acquisition.** Already done. The SHA256 hash is like a fingerprint of the file. If anyone's copy differs, the fingerprint will not match.

**Cleaning.** Decision trees split data with questions like "is BMI above 30?". A BMI of 98 just lands on the high side of that question, so extreme values cannot drag the model the way they could in other models.

**EDA on training data only.** If you study the test data while exploring, you are peeking at the exam. That is data leakage.

**No scaling or one hot encoding.** Trees only compare a value to a cutoff, so the scale of a column does not matter, and ordered codes like Age band 1 to 13 already work as they are.

**Models and validation.**
* *Baseline:* always guess "no diabetes". It scores 0.30 macro F1 (0.91 for class 0, 0 for the other two, averaged). Any real model must beat that.
* *Decision tree:* a flowchart of yes/no questions learned from the data.
* *Tuning settings:*
  * *max_depth:* how many questions deep the flowchart can go.
  * *min_samples_leaf:* the smallest group allowed at the end of a branch.
  * *class_weight:* makes mistakes on rare classes cost more.
* *5 fold cross validation:* split the training data into 5 parts, train on 4, check on 1, and rotate. This picks the settings without touching the test set.
* *Same split, folds, seed and grid for both feature sets:* the only difference between the two models is the number of inputs, so the comparison is fair.

**Evaluation.**
* *Macro F1:* scores each class separately, then averages. The 0.03 target comes from Part 2.
* *Bootstrap 95% interval:* resample the test set many times and recompute the gap each time. This shows whether the gap is real or just luck.
* *Rows with no copy in training:* checks that the score is not inflated by duplicates the tree simply memorised.
* *Error rates by Sex, Age and Income:* checks fairness across groups.

**Demo.** A notebook where you type in the five values (age band, BMI, blood pressure, cholesterol, activity) and the tree shows its prediction and the path of questions it followed to get there.
