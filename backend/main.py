import sys
from typing import Literal, Optional
import joblib
import pandas as pd
from fastapi import APIRouter, Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .database import ROOT, query
from .auth import current_user, router as auth_router
from .data import router as data_router
from .insights import router as insights_router

sys.path.append(str(ROOT / "ml"))
from features import FEATURES, add_features

sales_model = joblib.load(ROOT / "ml" / "models" / "sales_model.joblib")
stockout = joblib.load(ROOT / "ml" / "models" / "stockout_model.joblib")

app = FastAPI(title="Smart Retail API")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])

api = APIRouter(dependencies=[Depends(current_user)])

@app.get("/api/health")
def health():
    return {"status": "ok"}

@api.get("/api/kpis")
def kpis():
    return query("""SELECT SUM(revenue) AS revenue,
                    SUM(est_profit) AS est_profit,
                    SUM(units_sold) AS units FROM v_sales""")[0]

@api.get("/api/trend")
def trend():
    return query("""SELECT DATE_FORMAT(sale_date,'%Y-%m') AS month,
                    SUM(revenue) AS revenue FROM v_sales
                    GROUP BY month ORDER BY month""")

@api.get("/api/regions")
def regions():
    return query("""SELECT region, SUM(revenue) AS revenue FROM v_sales
                    GROUP BY region ORDER BY revenue DESC""")

@api.get("/api/low-stock")
def low_stock(limit: int = 10):
    limit = max(1, min(limit, 100))
    return query("""SELECT * FROM v_stock_cover
                    ORDER BY days_of_cover LIMIT :n""", n=limit)

class PredictRequest(BaseModel):
    store_id: str
    product_id: str
    inventory_level: int = Field(ge=0)
    price: Optional[float] = Field(default=None, ge=0)
    discount: Optional[float] = Field(default=None, ge=0, le=100)
    promotion: Optional[Literal[0, 1]] = None

@app.post("/api/predict")
def predict(req: PredictRequest):
    rows = query("""SELECT d.*, p.category, s.region FROM daily_sales d
        JOIN store_products p USING (store_id, product_id)
        JOIN stores s USING (store_id)
        WHERE d.store_id = :s AND d.product_id = :p
        ORDER BY d.sale_date DESC LIMIT 60""",
        s=req.store_id, p=req.product_id)
    if len(rows) < 28:
        raise HTTPException(404, "Not enough history for this store and product")

    history = pd.DataFrame(rows)
    history["sale_date"] = pd.to_datetime(history["sale_date"])
    for col in ["price", "discount", "competitor_pricing"]:
        history[col] = history[col].astype(float)

    # Add a row for the next day, then build its features from history
    latest = history.sort_values("sale_date").iloc[-1]
    new = latest.to_dict()
    new["sale_date"] = latest["sale_date"] + pd.Timedelta(days=1)
    new["units_sold"] = None
    new.update(req.model_dump(exclude_none=True))
    full = pd.concat([history, pd.DataFrame([new])], ignore_index=True)
    full["units_sold"] = pd.to_numeric(full["units_sold"])
    x = add_features(full).tail(1)[FEATURES]

    units = max(0.0, float(sales_model.predict(x)[0]))
    risk = float(stockout["model"].predict_proba(x)[0, 1])
    return {"date": str(new["sale_date"].date()),
            "predicted_units": round(units, 1),
            "stockout_risk_score": round(risk, 3),
            "stockout_alert": risk >= stockout["threshold"]}

app.include_router(auth_router)
app.include_router(api)
app.include_router(data_router)
app.include_router(insights_router)