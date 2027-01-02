# Smart Retail Intelligence Platform

An end-to-end retail analytics platform that combines **data engineering, SQL analytics, machine learning, and interactive dashboards** to help monitor retail performance, forecast product demand, and identify potential stockouts.

The platform processes retail sales and inventory data to generate business insights and predictive results through a React-based web application and Power BI reports.

## Key Features

- **Retail Performance Dashboard:** Monitor key business metrics, revenue trends, and regional performance.
- **Sales Forecasting:** Predict next-day product demand using machine learning regression models.
- **Stockout Prediction:** Estimate stockout risk and generate alerts to highlight products that may require replenishment.
- **Inventory Analytics:** Track inventory levels, identify low-stock products, and monitor stock-related indicators.
- **Automated Business Insights:** Highlight declining sales, unusual sales patterns, and low-stock conditions.
- **CSV Data Upload:** Upload retail sales data through the application.
- **Power BI Reporting:** Explore retail performance through interactive, multi-page reports.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, JavaScript, CSS |
| Backend | Python, FastAPI |
| Database | MySQL |
| Data Processing | Pandas, NumPy |
| Machine Learning | scikit-learn |
| Visualization | Power BI, Recharts |
| Tools | Git, GitHub, VS Code |

## Machine Learning Results

Models were evaluated on the latest 90-day holdout test period.

### 1. Sales Forecasting — Regression

The forecasting pipeline compares Linear Regression and Random Forest Regressor models against a 28-day average baseline.

**Selected model: Random Forest Regressor**

| Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 20.35 |
| R² Score | 0.582 |
| Baseline MAE (28-day average) | 32.05 |

The selected model achieved a lower MAE than the baseline, indicating improved demand forecasting performance on the holdout period.

### 2. Stockout Prediction — Classification

A Logistic Regression model estimates the probability of a potential stockout using historical retail and inventory features.

| Metric | Result |
|---|---:|
| PR-AUC | 0.793 |
| Precision | 0.65 |
| Recall | 0.78 |

The model identifies potential stockout cases and provides a risk score that can be used to support inventory monitoring and replenishment decisions.

## Project Workflow

1. **Data Collection:** Obtain the retail inventory and demand dataset from Kaggle.
2. **Data Processing:** Clean and prepare the data using Python and Pandas.
3. **Database Management:** Store retail, product, store, and daily sales information in MySQL.
4. **SQL Analytics:** Create analytical views and queries to calculate business metrics and identify inventory trends.
5. **Machine Learning:** Train and evaluate demand forecasting and stockout classification models.
6. **Backend Development:** Build FastAPI endpoints to serve dashboard data, predictions, insights, and upload functionality.
7. **Frontend Development:** Develop an interactive React application for retail monitoring and prediction.
8. **Business Intelligence:** Build Power BI reports to explore sales performance and inventory analytics.

## Getting Started

### Prerequisites

- Python 3.12
- Node.js and npm
- MySQL 8.0
- Git

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/pororo-adi/smart-retail-platform.git
cd smart-retail-platform
```

**2. Create and activate a Python virtual environment**

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

**3. Install Python dependencies**

```bash
pip install -r requirements.txt
```

**4. Prepare the dataset**

Download the Kaggle retail inventory and demand forecasting dataset and place `sales_data.csv` inside:

```text
data/raw/
```

**5. Configure MySQL**

- Execute `database/schema.sql`.
- Create the `retail_app` MySQL user and grant the required database permissions.
- Configure the database credentials in your `.env` file.

**6. Configure environment variables**

Copy `.env.example` to `.env` and fill in the required configuration values.

**7. Load and process the data**

Create the processed data directory if it does not exist:

```bash
mkdir data/processed
```

Then run:

```bash
python database/load_data.py
```

**8. Create analytical SQL views**

Execute the two `CREATE OR REPLACE VIEW` statements in:

```text
database/analytics.sql
```

**9. Train the machine learning models**

```bash
python ml/train.py
python ml/train_stockout.py
```

**10. Start the FastAPI backend**

From the project root:

```bash
uvicorn backend.main:app --reload
```

The backend API documentation is available at:

`http://127.0.0.1:8000/docs`

**11. Start the React frontend**

Open a separate terminal:

```bash
cd frontend
npm install
npm run dev
```


## Project Structure

```text
smart-retail-platform/
│
├── backend/              # FastAPI backend and API endpoints
├── database/             # MySQL schema, data loading and SQL analytics
├── data/
│   ├── raw/              # Source dataset
│   └── processed/        # Cleaned and processed data
├── frontend/             # React application
├── ml/                   # Model training and prediction pipelines
│   └── models/           # Saved machine learning models
├── powerbi/              # Power BI reports
├── .env.example          # Environment configuration template
└── requirements.txt      # Python dependencies
```

## Limitations

- The project uses a synthetic retail dataset; results may differ from real-world retail operations.
- Profit calculations assume product cost is 70% of selling price.
- Machine learning models require manual retraining; automatic retraining is not implemented.
- The forecasting pipeline assumes there are no missing dates in the historical time series.
- Predictions are estimates and should be used as decision-support indicators rather than guaranteed outcomes.

## Future Improvements

- Automated model retraining and performance monitoring.
- Integration with real-time retail sales and inventory systems.
- More advanced demand forecasting approaches.
- Improved inventory replenishment recommendations.

## Author

**Aditi Yuvraj Kakade**

Electronics and Telecommunication Engineering  
GitHub: [@pororo-adi](https://github.com/pororo-adi)