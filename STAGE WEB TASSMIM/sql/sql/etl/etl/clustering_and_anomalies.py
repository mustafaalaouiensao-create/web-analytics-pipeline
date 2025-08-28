import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

def main():
    # 🔐 Charger les variables d’environnement
    load_dotenv()
    db_url = os.getenv("DB_URL")
    engine = create_engine(db_url)

    # 📥 Charger les données nettoyées
    df = pd.read_sql("SELECT * FROM events_cleaned", engine)

    # 🧪 Sélection des colonnes numériques pour le ML
    features = df[["response_time", "status_code"]]

    # 🎯 KMeans clustering
    kmeans = KMeans(n_clusters=3, random_state=42)
    df["cluster"] = kmeans.fit_predict(features)

    # 🚨 IsolationForest pour anomalies
    iso = IsolationForest(contamination=0.1, random_state=42)
    df["anomaly"] = iso.fit_predict(features)

    # ✅ Sauvegarde des résultats
    df[["timestamp", "referrer", "cluster"]].to_sql("clusters_resultats", engine, if_exists="replace", index=False)
    df[df["anomaly"] == -1][["timestamp", "referrer", "anomaly"]].to_sql("anomalies_detectees", engine, if_exists="replace", index=False)

    print("✅ Résultats ML insérés dans clusters_resultats et anomalies_detectees")

if __name__ == "__main__":
    main()
