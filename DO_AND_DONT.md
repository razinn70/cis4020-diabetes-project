# DO AND DON'T: CIS4020 Diabetes Project

Working rulebook for the team. Three kinds of entries are kept apart:
**Confirmed** (from the course handout or the team brief), **Suggested** (good practice, open to change), and **Unresolved** (needs a team decision). Last updated 20 Oct 2026.

## Key dates (confirmed)
| Item | Due |
|---|---|
| Proposal (whole team, 1 to 2 pages) | Fri 23 Oct 2026, 5 p.m. Eastern |
| Presentation and live demo | Weeks 12 to 13, in class |
| Final report (8 to 12 pages) and repository | Fri 4 Dec 2026, 5 p.m. Eastern |

## 1. Confirmed rules

### Data and research question
- [ ] DO use `diabetes_012_health_indicators_BRFSS2015.csv` (or the identical `(1)` copy). Target column: `Diabetes_012`.
- [ ] DON'T swap in either binary file (`diabetes_binary_...`, `diabetes_binary_5050split_...`) or merge the three files.
- [ ] DO keep the research question: five health indicators versus all 21 predictors for classifying three diabetes status categories.
- [ ] DO verify shape, column names, target values, class counts, missing values, duplicates and value ranges from the CSV itself (see `outputs/inspection_report.txt`).
- [ ] DON'T invent dataset properties, outputs, citations, model scores or finished work.
- [ ] DO label planned methods as planned. Only executed work is described in past tense.
- [ ] DON'T fabricate missing values or invent cleaning steps to make the data look messy. Report what the checks actually found.
- [ ] DO investigate duplicates before removing any. Identical survey answers do not prove the same person answered twice.

### Modelling and evaluation
- [ ] DO frame the question and choose the success metric before any modelling (course pipeline step 1).
- [ ] DO include a trivial baseline plus at least one stronger, justified model (step 6).
- [ ] DO fit scaling, encoding, feature selection, resampling and tuning on training data only, inside the cross validation loop.
- [ ] DO compare the five and 21 predictor models with the same split, folds, seed, model families and tuning budget.
- [ ] DON'T touch the test set until final evaluation. One final run per model.
- [ ] DON'T rely on accuracy alone. The classes are imbalanced (84.24% / 1.83% / 13.93%).
- [ ] DO include an error analysis (step 7) and an interactive demo in the Jupyter notebook (step 8).

### Interpretation and ethics
- [ ] DON'T describe associations as causes.
- [ ] DON'T present the model as a clinical or diagnostic tool. It is coursework on self reported survey data.
- [ ] DO discuss limitations, ethics and what we would do with more time (step 9).

### Submission and integrity
- [ ] DO keep the whole team proposal within 1 to 2 pages.
- [ ] DO make all code reproducible: fixed seed, pinned dependencies, README, environment file.
- [ ] DO make sure every team member can explain every line they submit.
- [ ] DO disclose AI assistance accurately, and include a personal contribution statement in the final report.
- [ ] DON'T copy another team's work.
- [ ] DON'T say the GitHub repository exists or is shared until that has actually happened.

## 2. Suggested practice (open to team change)
- Shared random seed `4020` across all notebooks.
- 80/20 stratified train/test split, then 5 fold stratified cross validation on the training part.
- Macro F1 as the primary metric, with per class precision, recall, F1 and confusion matrices.
- Class weights first; resampling (for example SMOTE) only inside the training folds, if tried at all.
- Keep raw data out of Git (`data/raw/` is ignored) and document the download instead.

## 3. Unresolved team decisions
1. **Which five indicators** and how they are chosen (domain chosen in advance vs selected from training folds). Not found in anything supplied so far.
2. **Success threshold** for "five is good enough" (proposal: five predictor macro F1 at least 95% of the 21 predictor macro F1 on the test set, and both clearly above the baseline).
3. **Duplicates**: keep all 23,899 repeated rows, or drop them before the split. Dropping removes 11.07% of class 0 but only 0.04% of class 1, so it changes the class balance.
4. **BMI extremes**: 868 rows have BMI 60 or higher (max 98). Keep, cap, or flag.
5. **Stronger model choice** (proposal: multinomial logistic regression and histogram gradient boosting).
6. **Data in the repo**: commit the CSV (about 22 MB) or keep it out and document the download. License on the Kaggle source needs checking before committing.

## 4. Conflicts and discrepancies found (report, do not ignore)
- **"35 features" vs 21.** The course handout repeats the UCI description, which says 35 features including "lab test results". The UCI variable table and our CSV both have 21 predictors, and none are lab results (`CholCheck` only records whether cholesterol was checked). Our proposal should use 21, taken from the CSV.
- **UCI target is binary; our file is three class.** UCI #891 documents `Diabetes_binary` (0 = no diabetes, 1 = prediabetes or diabetes). The three class file comes from the Kaggle source the UCI page links to (alexteboul, "Diabetes Health Indicators Dataset"). Cite both.
- **Survey year.** File names say BRFSS 2015; the UCI page's CDC link points to the 2014 BRFSS page. Use 2015, based on the file and the Kaggle source.
- **Proposal template not yet seen.** Part 3 and Part 4 headings, and the completed Parts 1 and 2, have not been provided. Drafts stay provisional until they are.
