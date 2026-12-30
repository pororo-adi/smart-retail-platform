import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# 1. Read and rename columns
df = pd.read_csv(
    ROOT / "data" / "raw" / "sales_data.csv",
    parse_dates=["Date"]
)

df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

df = df.rename(columns={"date": "sale_date"})

# 2. Clean data
df = df.drop_duplicates()

keys = ["sale_date", "store_id", "product_id"]

df = df.dropna(subset=keys)

assert not df.duplicated(subset=keys).any(), \
    "Conflicting duplicate records"

df.to_csv(
    ROOT / "data" / "processed" / "sales_clean.csv",
    index=False
)

# 3. Split into tables
stores = df[["store_id", "region"]].drop_duplicates()

store_products = df[
    ["store_id", "product_id", "category"]
].drop_duplicates()

sales = df.drop(columns=["region", "category"])

# 4. Connect to MySQL
url = URL.create(
    "mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME")
)

engine = create_engine(url)

# 5. Load data in one transaction
with engine.begin() as conn:

    for table in ["daily_sales", "store_products", "stores"]:
        conn.execute(text(f"DELETE FROM {table}"))

    for name, data in [
        ("stores", stores),
        ("store_products", store_products),
        ("daily_sales", sales)
    ]:
        data.to_sql(
            name,
            conn,
            if_exists="append",
            index=False,
            chunksize=2000
        )

        print(name, len(data), "rows loaded")

print("Data loading completed successfully!")