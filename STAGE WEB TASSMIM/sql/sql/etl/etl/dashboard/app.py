import os
import pandas as pd
from sqlalchemy import create_engine
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DB_URL", "mysql+pymysql://user:password@localhost/analytics")
engine = create_engine(DB_URL)

st.set_page_config(page_title="Web Analytics", layout="wide")
st.title("📈 Web Analytics Dashboard")

# KPIs de base
col1, col2, col3 = st.columns(3)
df_count = pd.read_sql("SELECT COUNT(*) AS n FROM events_cleaned", engine)
col1.metric("Événements", int(df_count["n"][0]))
df_sessions = pd.read_sql("SELECT COUNT(DISTINCT session_id) AS s FROM events_cleaned", engine)
col2.metric("Sessions", int(df_sessions["s"][0]))
df_users = pd.read_sql("SELECT COUNT(DISTINCT ip) AS u FROM events_cleaned", engine)
col3.metric("IPs uniques", int(df_users["u"][0]))

st.divider()

# Visites par jour
kpi_jour = pd.read_sql("SELECT * FROM kpi_visites_par_jour ORDER BY jour", engine)
st.subheader("Visites par jour")
st.line_chart(kpi_jour.set_index("jour")["nb_visites"])

# Codes HTTP
st.subheader("Répartition des status codes")
kpi_status = pd.read_sql("SELECT * FROM kpi_status_code", engine)
st.bar_chart(kpi_status.set_index("status_code")["nb"])

# Funnel
st.subheader("Funnel simple (par session)")
funnel = pd.read_sql("SELECT * FROM funnel_simple", engine)
st.dataframe(funnel.head(50))

st.divider()
st.header("🤖 Analyses ML")
try:
    clusters = pd.read_sql("SELECT * FROM clusters_resultats", engine)
    st.subheader("Segmentation des sessions")
    st.dataframe(clusters.head(100))

    anomalies = pd.read_sql("SELECT * FROM anomalies_detectees", engine)
    st.subheader("Anomalies détectées")
    st.dataframe(anomalies.head(100))
except Exception:
    st.info("Lancez d'abord le script ML : `python ml/clustering_and_anomalies.py`")
