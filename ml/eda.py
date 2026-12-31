
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ml" / "reports"
OUT.mkdir(exist_ok=True)

df = pd.read_csv(ROOT / "data" / "processed" / "sales_clean.csv",
                 parse_dates=["sale_date"])
df = df.sort_values(["store_id", "product_id", "sale_date"])

def save(name, title):
    plt.title(title)
    plt.tight_layout()
    plt.savefig(OUT / name)
    plt.close()

# 1. Trend over time
df.groupby("sale_date")["units_sold"].sum().rolling(7).mean().plot(figsize=(10, 4))
save("trend.png", "Daily units sold (7-day average)")

# 2. Distribution of the target
df["units_sold"].plot(kind="hist", bins=40)
save("distribution.png", "Units sold per store-product per day")

# 3. Average sales under different conditions
df["weekday"] = df["sale_date"].dt.day_name()
for col in ["weekday", "seasonality", "promotion", "epidemic",
            "weather_condition", "discount"]:
    result = df.groupby(col)["units_sold"].mean().round(1)
    print("\n", result)
    result.plot(kind="bar")
    save(f"by_{col}.png", f"Average units sold by {col}")

# 4. Correlation with units sold
print("\nCorrelation with units_sold:")
print(df.corr(numeric_only=True)["units_sold"].sort_values().round(2))

# 5. Do past sales help predict today's?
g = df.groupby(["store_id", "product_id"])
for lag in [1, 7, 28]:
    print(f"Lag {lag} correlation:",
          round(df["units_sold"].corr(g["units_sold"].shift(lag)), 2))

# 6. Is inventory_level the stock at the start of the day?
expected = (g["inventory_level"].shift(1) - g["units_sold"].shift(1)
            + g["units_ordered"].shift(1))
valid = expected.notna()
match = (df.loc[valid, "inventory_level"] == expected[valid]).mean()
print(f"\nStock rule holds in {match:.1%} of rows")

# 7. How often does a product sell out?
print(f"Sold out rows: {(df['units_sold'] == df['inventory_level']).mean():.1%}")
