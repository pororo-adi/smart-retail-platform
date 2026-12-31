USE smart_retail;

-- 3.1 Reusable sales view
CREATE OR REPLACE VIEW v_sales AS
SELECT d.*, s.region, p.category,
       d.units_sold * d.price * (1 - d.discount/100) AS revenue,
       d.units_sold * d.price * (1 - d.discount/100)
         - d.units_sold * d.price * 0.70 AS est_profit
FROM daily_sales d
JOIN stores s ON s.store_id = d.store_id
JOIN store_products p
  ON p.store_id = d.store_id AND p.product_id = d.product_id;


-- 3.2 Headline KPIs
SELECT ROUND(SUM(revenue),2) AS total_revenue,
       ROUND(SUM(est_profit),2) AS total_est_profit,
       SUM(units_sold) AS total_units,
       ROUND(100 * SUM(est_profit) / SUM(revenue),2) AS margin_pct
FROM v_sales;


-- 3.3 Monthly revenue trend and growth
WITH monthly AS (
    SELECT DATE_FORMAT(sale_date,'%Y-%m') AS sales_month,
           SUM(revenue) AS revenue
    FROM v_sales
    GROUP BY sales_month
)
SELECT sales_month, ROUND(revenue,2) AS revenue,
       ROUND(100 * (revenue - LAG(revenue) OVER (ORDER BY sales_month))
             / LAG(revenue) OVER (ORDER BY sales_month), 2) AS growth_pct
FROM monthly
ORDER BY sales_month;


-- 3.4 Revenue by region
SELECT region, ROUND(SUM(revenue),2) AS revenue, SUM(units_sold) AS units
FROM v_sales
GROUP BY region
ORDER BY revenue DESC;


-- 3.4 Revenue by category
SELECT category, ROUND(SUM(revenue),2) AS revenue,
       ROUND(SUM(est_profit),2) AS est_profit
FROM v_sales
GROUP BY category
ORDER BY revenue DESC;


-- 3.5 Top 3 products in each store
WITH ranked AS (
    SELECT store_id, product_id, SUM(revenue) AS revenue,
           DENSE_RANK() OVER (PARTITION BY store_id
                              ORDER BY SUM(revenue) DESC) AS position
    FROM v_sales
    GROUP BY store_id, product_id
)
SELECT * FROM ranked
WHERE position <= 3
ORDER BY store_id, position;


-- 3.6 Inventory KPI: Days of Cover
CREATE OR REPLACE VIEW v_stock_cover AS
WITH last_day AS (SELECT MAX(sale_date) AS d FROM daily_sales),
recent AS (
    SELECT store_id, product_id, AVG(units_sold) AS avg_daily
    FROM daily_sales, last_day
    WHERE sale_date > DATE_SUB(d, INTERVAL 28 DAY)
    GROUP BY store_id, product_id
)
SELECT t.store_id, t.product_id,
       t.inventory_level - t.units_sold AS closing_stock,
       ROUND(r.avg_daily,1) AS avg_daily_sales,
       ROUND((t.inventory_level - t.units_sold) / NULLIF(r.avg_daily,0),1)
         AS days_of_cover
FROM daily_sales t
JOIN last_day l ON t.sale_date = l.d
JOIN recent r
  ON r.store_id = t.store_id AND r.product_id = t.product_id;


-- Display 10 products with the lowest days of cover
SELECT * FROM v_stock_cover
ORDER BY days_of_cover
LIMIT 10;