-- Part B3: Top 3 SKUs per category by 4-week INR value and share of category value
WITH sku_totals AS (
    SELECT
        s.category,
        f.sku_id,
        s.sku_name,
        SUM(f.forecast_units) AS total_units_4w,
        SUM(f.value_inr) AS total_inr_4w
    FROM forecast_next4w f
    INNER JOIN sku_master s
        ON f.sku_id = s.sku_id
    GROUP BY
        s.category,
        f.sku_id,
        s.sku_name
),
ranked AS (
    SELECT
        category,
        sku_id,
        sku_name,
        ROUND(total_units_4w, 2) AS total_units_4w,
        ROUND(total_inr_4w, 2) AS total_inr_4w,
        SUM(total_inr_4w) OVER (PARTITION BY category) AS category_inr_4w,
        RANK() OVER (PARTITION BY category ORDER BY total_inr_4w DESC) AS category_rank
    FROM sku_totals
)
SELECT
    category,
    category_rank,
    sku_id,
    sku_name,
    total_units_4w,
    total_inr_4w,
    ROUND(100.0 * total_inr_4w / category_inr_4w, 2) AS pct_share_of_category
FROM ranked
WHERE category_rank <= 3
ORDER BY
    category,
    category_rank;