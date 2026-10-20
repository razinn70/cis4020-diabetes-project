<!-- Draft for Rajin's two proposal parts. Headings below are placeholders until the team template is confirmed. Every figure comes from src/inspect_data.py. -->

## Dataset

We use the three class file of the CDC Diabetes Health Indicators dataset (UCI #891, DOI 10.24432/C53919), `diabetes_012_health_indicators_BRFSS2015.csv`, from the Kaggle source linked on the UCI page. Each row is one adult's answers to the 2015 BRFSS telephone survey. The file has 253,680 rows and 22 columns. The target `Diabetes_012` is 0 for no diabetes (or only during pregnancy), 1 for prediabetes and 2 for diabetes, as told by a doctor. The 21 predictors are 14 binary (e.g. `HighBP`, `HighChol`, `Smoker`), four ordinal (`GenHlth`, `Age`, `Education`, `Income`), two day counts (`MentHlth`, `PhysHlth`) and `BMI`. The UCI summary lists 35 features with lab results; the file and the UCI variable table have 21 survey predictors and no lab values.

There are no missing cells and no values outside the documented codes, though every column is stored as a float. The classes are imbalanced: 84.24%, 1.83% and 13.93%. There are 23,899 exact duplicate rows (9.42%), and 1,834 predictor patterns appear with more than one label.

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

## Planned approach

**Metric.** Macro F1 on a held out test set, since it weights all three classes equally and accuracy would reward never predicting prediabetes. Per class recall and confusion matrices support it. Always predicting class 0 gives 0.30.

**Preparation.** Cast columns to integer or categorical types. Duplicates are kept by default because identical survey answers can come from different people; removing them would drop 11.07% of class 0 but 0.04% of class 1, so we will compare both. BMI values of 60 or more (868 rows) will be reviewed before any capping.

**Validation.** One stratified 80/20 split (seed 4020) before EDA. Feature selection, scaling, class weighting and tuning run on training data only, inside pipelines with 5 fold stratified cross validation. Each final model is scored on the test set once, including on test rows that have no identical copy in training.

**Five indicators.** [TEAM DECISION: fixed in advance from known risk factors, or ranked by mutual information within training folds.] The test set is not used in the choice.

**Models.** A majority class baseline, multinomial logistic regression (interpretable coefficients) and histogram gradient boosting (nonlinear effects), both with class weights. Each is trained on the five and 21 predictor sets under identical folds, seed and tuning budget.

**Evaluation.** Test macro F1 for five versus 21 predictors, with a bootstrap 95% confidence interval on the difference, plus prediabetes recall and recall by sex, age and income group. [PROPOSED: success if the five indicator model reaches 95% of the 21 predictor macro F1 and both beat the baseline.]

**Demo.** A notebook widget that takes the five indicators and shows predicted class probabilities.

**Limitations.** Labels are self reported, so undiagnosed cases sit in class 0, and conflicting patterns limit achievable performance. The data is one US survey year, findings are associations, and the model is not a clinical tool.
