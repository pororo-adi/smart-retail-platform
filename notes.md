
# Smart Retail Intelligence Platform

## Decisions and findings

- Data: 76,000 rows, 5 stores, 20 products, synthetic (Kaggle).
- Schema: Category varies by product ID across stores, so store_products table.
- Profit: Estimated, assuming cost = 70% of price.
- EDA: Promotion 103.1 vs 81.8 average units sold; epidemic 60.9 vs 95.8.
- Leakage: Excluded demand because it is not known in advance.
- Limitation: Stock rule holds in only 68.8% of rows; 11.4% of rows sold out.
- Split: By date, not random.

## Model results

- Baseline (28-day average) validation MAE: 31.70
- Linear Regression validation MAE: 25.45
- Random Forest validation MAE: 20.79
- Baseline (28-day average) test MAE: 32.05
- Random Forest test MAE: 20.35
- Random Forest test RMSE: 27.03
- Random Forest test R²: 0.582

## Best model

Random Forest Regressor.

The Random Forest model outperformed the baseline and Linear Regression on validation data. It achieved a test MAE of 20.35 units.


## Stockout Risk Classification

- Target: Stockout (1) if units_sold >= inventory_level, otherwise 0.
- Validation stockout rate: 10.7%.
- Baseline PR-AUC: 0.682.
- Logistic Regression validation PR-AUC: 0.775.
- Random Forest validation PR-AUC: 0.746.
- Selected model: Logistic Regression.
- Selected threshold: 0.771.
- Test PR-AUC: 0.793.
- Test precision (stockout): 0.65.
- Test recall (stockout): 0.78.
- Test F1-score (stockout): 0.71.

The Logistic Regression model outperformed Random Forest on validation PR-AUC.
The selected model detected 808 actual stockouts and missed 229.

