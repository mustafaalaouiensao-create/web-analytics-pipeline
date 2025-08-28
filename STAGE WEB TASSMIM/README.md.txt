 python -m venv .venv
.venv\Scripts\activate    # Windows
pip install -r requirements.txt
mysql -u root -p analytics < sql\01_schema.sql
mysql -u root -p analytics < sql\02_indexes.sql
python etl\load_csv_to_raw.py --csv logs.csv
python etl\enrich_and_clean.py
python ml\clustering_and_anomalies.py
streamlit run dashboard\app.py
