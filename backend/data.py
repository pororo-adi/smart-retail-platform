from io import BytesIO
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from .auth import admin_only, current_user
from .database import engine, execute, query

router = APIRouter(prefix="/api", dependencies=[Depends(current_user)])
admin = [Depends(admin_only)]

KEYS = ["sale_date", "store_id", "product_id"]
TEXT = {"store_id": 10, "product_id": 10, "category": 50,
        "region": 30, "seasonality": 20}
INTS = ["inventory_level", "units_sold", "units_ordered",
        "promotion", "epidemic"]
DECIMALS = ["price", "discount", "competitor_pricing"]
REQUIRED = ["sale_date", *TEXT, *INTS, *DECIMALS]
SALES = [*KEYS, *INTS, *DECIMALS, "seasonality",
         "weather_condition", "demand"]

def clean(df):
    df.columns = (df.columns.astype(str).str.strip().str.lower()
                  .str.replace(" ", "_"))
    df = df.rename(columns={"date": "sale_date"})
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise HTTPException(422, f"Missing columns: {missing}")
    for col in ["weather_condition", "demand"]:
        if col not in df.columns:
            df[col] = None
    df = df[[*REQUIRED, "weather_condition", "demand"]]
    received = len(df)
    df = df.drop_duplicates().copy()
    duplicates = received - len(df)
    before = len(df)

    df = df.dropna(subset=REQUIRED)
    df["sale_date"] = pd.to_datetime(df["sale_date"], format="%Y-%m-%d",
                                     errors="coerce")
    ok = df["sale_date"].notna()
    for col, size in TEXT.items():
        df[col] = df[col].astype(str).str.strip()
        ok &= df[col].str.len().between(1, size)
    for col in INTS + DECIMALS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        ok &= df[col].between(0, 99999999)
    for col in INTS:
        ok &= df[col] % 1 == 0
    ok &= df["discount"] <= 100
    ok &= df["promotion"].isin([0, 1]) & df["epidemic"].isin([0, 1])
    df = df[ok].copy()
    df["demand"] = pd.to_numeric(df["demand"], errors="coerce").round()
    df["sale_date"] = df["sale_date"].dt.date
    invalid = before - len(df)

    # Reject records that contradict each other
    if df.duplicated(KEYS, keep=False).any():
        raise HTTPException(422, "Same date, store and product with different values")
    for keys, col in [(["store_id"], "region"),
                      (["store_id", "product_id"], "category")]:
        if (df.groupby(keys)[col].nunique() > 1).any():
            raise HTTPException(422, f"Conflicting {col} values in file")
    if df.empty:
        raise HTTPException(422, "No valid rows found")
    return df, {"received": received, "duplicates_removed": duplicates,
                "invalid_removed": invalid, "loaded": len(df)}

def records(df):
    return df.astype(object).where(df.notna(), None).to_dict("records")

def save(df):
    stores = df[["store_id", "region"]].drop_duplicates()
    products = df[["store_id", "product_id", "category"]].drop_duplicates()
    cols = ", ".join(SALES)
    values = ", ".join(f":{c}" for c in SALES)
    updates = ", ".join(f"{c}=VALUES({c})" for c in SALES if c not in KEYS)
    with engine.begin() as conn:
        old_regions = dict(conn.execute(text(
            "SELECT store_id, region FROM stores")).all())
        old_categories = {(s, p): c for s, p, c in conn.execute(text(
            "SELECT store_id, product_id, category FROM store_products"))}
        for r in records(stores):
            if old_regions.get(r["store_id"], r["region"]) != r["region"]:
                raise HTTPException(422, f"Region conflict: {r['store_id']}")
        for r in records(products):
            key = (r["store_id"], r["product_id"])
            if old_categories.get(key, r["category"]) != r["category"]:
                raise HTTPException(422, f"Category conflict: {key}")
        conn.execute(text("""INSERT INTO stores VALUES (:store_id, :region)
            ON DUPLICATE KEY UPDATE store_id=store_id"""), records(stores))
        conn.execute(text("""INSERT INTO store_products
            VALUES (:store_id, :product_id, :category)
            ON DUPLICATE KEY UPDATE store_id=store_id"""), records(products))
        conn.execute(text(f"""INSERT INTO daily_sales ({cols})
            VALUES ({values}) ON DUPLICATE KEY UPDATE {updates}"""),
            records(df[SALES]))

@router.post("/upload", dependencies=admin)
def upload(file: UploadFile):
    name = (file.filename or "").lower()
    content = file.file.read(10_000_001)
    if len(content) > 10_000_000:
        raise HTTPException(413, "File is larger than 10 MB")
    if not name.endswith((".csv", ".xlsx")):
        raise HTTPException(415, "Upload a .csv or .xlsx file")
    try:
        reader = pd.read_csv if name.endswith(".csv") else pd.read_excel
        raw = reader(BytesIO(content))
    except Exception:
        raise HTTPException(400, "Could not read the file")
    df, report = clean(raw)
    save(df)
    return report

class Category(BaseModel):
    category: str = Field(min_length=1, max_length=50)

class Product(Category):
    store_id: str = Field(min_length=1, max_length=10)
    product_id: str = Field(min_length=1, max_length=10)

def find(store_id, product_id):
    if not query("""SELECT 1 FROM store_products
                 WHERE store_id=:s AND product_id=:p""",
                 s=store_id, p=product_id):
        raise HTTPException(404, "Product not found")

@router.get("/products")
def list_products():
    return query("SELECT * FROM store_products ORDER BY store_id, product_id")

@router.post("/products", status_code=201, dependencies=admin)
def add_product(p: Product):
    try:
        execute("""INSERT INTO store_products
                VALUES (:store_id, :product_id, :category)""", **p.model_dump())
    except IntegrityError:
        raise HTTPException(409, "Product exists or store is unknown")
    return p

@router.put("/products/{store_id}/{product_id}", dependencies=admin)
def update_product(store_id: str, product_id: str, body: Category):
    find(store_id, product_id)
    execute("""UPDATE store_products SET category=:c
            WHERE store_id=:s AND product_id=:p""",
            c=body.category, s=store_id, p=product_id)
    return {"message": "Updated"}

@router.delete("/products/{store_id}/{product_id}", dependencies=admin)
def delete_product(store_id: str, product_id: str):
    find(store_id, product_id)
    try:
        execute("""DELETE FROM store_products
                WHERE store_id=:s AND product_id=:p""",
                s=store_id, p=product_id)
    except IntegrityError:
        raise HTTPException(409, "Product has sales history")
    return {"message": "Deleted"}