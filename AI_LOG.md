# AI Usage Log (E4)

| Task | Tool | What I Asked | What I Checked | What I Changed |
|---|---|---|---|---|
| Part A (`clean_data.py`, `sql/01_weekly_demand.sql`) | Gemini | Step-by-step code for cleaning rules 1–5 and SQL weekly aggregation | Verified exact counts: 30,374 → 30,324 rows, 96 → 33 distinct SKUs, 12 blanked errors, 254 total blanks, 4,332 weekly rows | Saved `run_sql.py` and re-ran after empty-file error |
| Part B (`forecast.py`, `sql/02_rank_forecast.sql`) | Gemini | Forecasting functions for R2–R5 and SQL window ranking | Verified 120 rows in `outputs/forecast_next4w.csv`, week 147 = Diwali, and 3 excluded cold-start SKUs (`SKU031`–`SKU033`) | None |
| Part C (`backtest.py`) | Gemini | Backtest at origins 94, 113, and 134, MAPE tables, and C3 accuracy band | Verified 360 rows in `outputs/backtest.csv`, empirical rule shares (66.94% / 96.94%), and `lower_units` / `upper_units` added to `outputs/forecast_next4w.csv` | None |
| Part D (`ai/draft_audit.md`, `ai/prompt_library.md`) | Gemini | Audit proof queries and structured prompt library entry | Executed SQL queries locally to prove all 5 defects with exact counts (50 duplicates, 2,149 unmatched `sku_id` rows, 12 entry errors, 4 festive weeks in baseline window) | Fixed PowerShell quote escaping in one-liner |
| Part E (`sql/03_cold_start.sql`, `docs/decision_memo.md`, `README.md`) | Gemini | Cold-start extension script, decision memo, and model card drafts | Verified every figure against `outputs/forecast_next4w.csv` and `outputs/forecast_cold_start.csv` (12 rows) | None |

## Analysis Limits (What the data could not tell us)
- All sales data is synthetic and fixed to one Mumbai dark-store cluster assumption; it does not reflect actual Zepto transactions.
- No promo, discount, competitor pricing, weather, or stockout logs were available to explain SKU-level festive deviations (for example, `SKU032` Navratri APE > 20%).
- Each festival occurred only 2–3 times in the 144-week history, limiting statistical confidence in the category multipliers.
- The three cold-start SKUs (`SKU031`–`SKU033`) had only 2 non-festive baseline weeks each, and their Navratri check used multipliers that already included those two weeks.