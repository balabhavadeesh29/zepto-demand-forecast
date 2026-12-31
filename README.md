# Zepto SKU-Level Demand-Forecasting Model (Mumbai Dark-Store Cluster)

Program: Applied AI & Data Intelligence · Vishlesan i-hub - IIT Patna · Batch: WE-DA-EN-II-2608  
All monetary values are in **INR**. Data is synthetic and generated locally.

## Run Order (reproduces all outputs from scratch)

```bash
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python run_sql.py sql/02_rank_forecast.sql
python backtest.py
python run_sql.py sql/03_cold_start.sql