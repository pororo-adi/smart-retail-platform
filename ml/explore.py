from pathlib import Path
import pandas as pd

# Build the path from this file's location, so it works from any folder
ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "data" / "raw" / "sales_data.csv", parse_dates=["Date"])

print("Shape (rows, columns):", df.shape)

print("\nFirst 5 rows:")
print(df.head().to_string())

print("\nData types:")
print(df.dtypes)

print("\nMissing values per column:")
print(df.isna().sum())

print("\nFully duplicated rows:", df.duplicated().sum())
print("Repeated date-store-product:",
      df.duplicated(subset=["Date", "Store ID", "Product ID"]).sum())

print("\nDate range:", df["Date"].min(), "to", df["Date"].max())
print("Stores:", df["Store ID"].nunique())
print("Products:", df["Product ID"].nunique())

print("\nNumeric summary:")
print(df.describe().T.to_string())

print("\nRows where sold exceeds inventory:",
      (df["Units Sold"] > df["Inventory Level"]).sum())


print("\nMax regions per store:",
      df.groupby("Store ID")["Region"].nunique().max())

print("Max categories per product:",
      df.groupby("Product ID")["Category"].nunique().max())

print("Max categories per store-product:",
      df.groupby(["Store ID", "Product ID"])["Category"].nunique().max())