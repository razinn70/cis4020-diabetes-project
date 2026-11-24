**[Transition from your teammate's EDA section]**

Thank you. Now that we've discussed the dataset and the exploratory findings, I'll explain how we developed and validated our models.

**My main responsibility was feature preparation, model development, and validation.**

First, I prepared two feature sets. The first contained five selected health indicators: **Age, BMI, High Blood Pressure, High Cholesterol, and Physical Activity**. The second contained all 21 available predictors.

Both models used the same **202,945 training records**, allowing us to compare the effect of using fewer indicators fairly.

Next, I created a **majority-class baseline** using DummyClassifier. This model simply predicts the most common class, which is class 0.

Although it achieved approximately **84% training accuracy**, its macro F1 was only **0.3048**, because it failed to identify the minority classes. This showed why macro F1 was more suitable than accuracy for our imbalanced dataset.

After that, I trained **two Decision Tree classifiers**, initially setting their maximum depth to five. We chose Decision Trees because they can capture complex relationships, work with our existing numerical and coded features without scaling, and are relatively easy to interpret.

To evaluate the models, I used **five-fold cross-validation**. We used the same predefined folds for both models, originally created using StratifiedGroupKFold and saved in a CSV file.

This helped maintain class proportions, kept identical complete 21-feature patterns together, and ensured consistent comparisons.

I then performed **hyperparameter tuning using GridSearchCV**, testing 30 combinations for each model. Both models selected the same settings: a maximum depth of five, at least ten samples per leaf, and balanced class weights.

The best cross-validation macro-F1 scores were **0.3825 for the five-indicator model** and **0.4043 for the 21-indicator model**, compared with **0.3048 for the baseline**.

The difference was approximately **0.0218**, suggesting that the five selected indicators retained much of the predictive performance of all 21 indicators.

Finally, I verified the feature alignment and validation folds and saved both tuned models for evaluation on the untouched test set.

**Overall, the five-indicator model performed relatively close to the full model during cross-validation, despite using considerably fewer inputs.**

I'll now hand over to my teammate, who will explain the final test results and error analysis.
