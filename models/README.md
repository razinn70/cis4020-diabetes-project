
# Trained Decision Tree Models

**Course:** CIS*4020 – Data Science  
**Project:** Diabetes Status Classification (5 vs. 21 Indicators)  
**Model Development:** Sanjida Rahman Supti

## Model Files

- `decision_tree_5.joblib` – Tuned Decision Tree classifier trained using Age, BMI, HighBP, HighChol, and PhysActivity.
- `decision_tree_21.joblib` – Tuned Decision Tree classifier trained using all 21 available health indicators.

Both models were trained on the same 202,945 observations using the official split defined in `data/splits/test_row_ids.csv`.

## Training Configuration

- Algorithm: DecisionTreeClassifier (scikit-learn)
- Random seed: 4020
- Environment: Google Colab, scikit-learn 1.6.1 (the version stored in the saved files). Other versions load them with a warning but give the same predictions. Cross-validation reads the fixed folds in `data/splits/cv_folds.csv`, so retraining in any scikit-learn version reproduces these models and scores.
- Validation: 5-fold StratifiedGroupKFold
- Hyperparameter optimization: GridSearchCV
- Scoring metric: Macro F1

**Best hyperparameters (both models):**
- `max_depth = 5`
- `min_samples_leaf = 10`
- `class_weight = "balanced"`

## Cross-Validation Results

| Model | Best CV Macro F1 |
|---|---|
| Majority-class baseline | 0.3048 |
| Five indicators | 0.3825 |
| All 21 indicators | 0.4043 |

The difference between the two tuned models is approximately 0.0218, below the team's 0.03 reference threshold (set before modelling; not part of the submitted proposal).

These are cross-validation results from the training data, not final held-out test results.

## Loading the Models

```python
import joblib

model_5 = joblib.load("models/decision_tree_5.joblib")
model_21 = joblib.load("models/decision_tree_21.joblib")

five_features = ["Age", "BMI", "HighBP", "HighChol", "PhysActivity"]

# Use the official held-out test data for final evaluation.
# Preserve the original feature names and ordering.
predictions_5 = model_5.predict(X_test[five_features])
predictions_21 = model_21.predict(X_test[model_21.feature_names_in_])
```

The final evaluation should use the official held-out test split without retraining or tuning the saved models.

**Note:** Only load `.joblib` files from trusted sources. The models were created using the team's modelling notebook and should be used with a compatible scikit-learn environment.

## Related Files

- `notebooks/Group_23_Team_Notebook.ipynb` – Model training, tuning, and validation.
- `data/splits/test_row_ids.csv` – Official shared test split.
