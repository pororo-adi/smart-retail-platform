
import math
import pandas as pd
from fastapi import APIRouter, Depends
from fastapi.responses import Response
from .auth import current_user
from .database import query

router = APIRouter(prefix="/api", dependencies=[Depends(current_user)])


def build_insights():
    out = []

    def add(kind, r_store, r_product, message, action):
        out.append({
            "type": kind,
            "store_id": r_store,
            "product_id": r_product,
            "message": message,
            "recommendation": action
        })

    df = pd.DataFrame(query("""
        SELECT sale_date, store_id, product_id, units_sold
        FROM daily_sales
        WHERE sale_date >
        (SELECT DATE_SUB(MAX(sale_date), INTERVAL 97 DAY)
         FROM daily_sales)
    """))

    if df.empty:
        return out

    df["sale_date"] = pd.to_datetime(df["sale_date"])
    age = (df["sale_date"].max() - df["sale_date"]).dt.days

    for (store, product), g in df.groupby(["store_id", "product_id"]):
        days = age[g.index]

        recent = g.loc[days < 28, "units_sold"].mean()
        before = g.loc[days.between(28, 55), "units_sold"].mean()

        if pd.notna(before) and before > 0 and pd.notna(recent):
            if recent < 0.8 * before:
                add(
                    "Declining sales",
                    store,
                    product,
                    f"Down {1 - recent / before:.0%} on the previous 28 days",
                    "Check price, promotion and availability"
                )

        base = g.loc[days >= 7, "units_sold"]
        mean, std = base.mean(), base.std()

        if pd.notna(std) and std > 0:
            for row in g[days < 7].itertuples():
                z = (row.units_sold - mean) / std

                if abs(z) > 3:
                    add(
                        "Unusually high" if z > 0 else "Unusually low",
                        store,
                        product,
                        f"{row.units_sold} units on {row.sale_date.date()}",
                        "Verify the record and check for an event"
                    )

    for r in query("""
        SELECT *
        FROM v_stock_cover
        WHERE days_of_cover < 1
    """):
        need = math.ceil(
            7 * float(r["avg_daily_sales"]) - float(r["closing_stock"])
        )

        add(
            "Low stock",
            r["store_id"],
            r["product_id"],
            f"{r['closing_stock']} units left",
            f"Consider ordering about {need} units to cover 7 days"
        )

    return out


@router.get("/insights")
def insights():
    return build_insights()


@router.get("/report")
def report():
    df = pd.DataFrame(build_insights(), columns=[
        "type", "store_id", "product_id", "message", "recommendation"
    ])

    for col in ["store_id", "product_id"]:
        df[col] = df[col].str.replace(
            r"^([=+\-@])", r"'\1", regex=True
        )

    return Response(
        df.to_csv(index=False),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=report.csv"
        }
    )
