-- Part E3(a): List every SKU with fewer than 4 non-festive weeks in weeks 133 to 144
SELECT
    w.sku_id,
    s.sku_name,
    s.category,
    COUNT(CASE WHEN w.is_festive_week = 0 THEN 1 END) AS non_festive_weeks
FROM weekly_demand w
INNER JOIN sku_master s
    ON w.sku_id = s.sku_id
WHERE w.week_no BETWEEN 133 AND 144
GROUP BY
    w.sku_id,
    s.sku_name,
    s.category
HAVING COUNT(CASE WHEN w.is_festive_week = 0 THEN 1 END) < 4
ORDER BY
    w.sku_id;