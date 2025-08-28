import argparse, os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

def clean_dataframe(csv_path):
    df = pd.read_csv(csv_path, sep=";")
    df.columns = df.columns.str.strip().str.lower()

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], dayfirst=True, errors="coerce")
    else:
        print("❌ Colonne 'timestamp' introuvable.")
        exit()

    df = df.dropna(subset=["timestamp"])
    df = df.dropna(how="all")

    # Si 'ip' contient des actions, on le renomme
    if "ip" in df.columns:
        df = df.rename(columns={"ip": "event_type"})

    # Colonnes minimales
    required_cols = ["timestamp", "event_type", "url", "referrer", "user_agent", "navigateur", "os", "status_code", "response_time"]
    for col in required_cols:
        if col not in df.columns:
            df[col] = None

    return df[required_cols]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Chemin vers logs.csv")
    args = parser.parse_args()

    load_dotenv()
    db_url = os.getenv("DB_URL", "mysql+pymysql://root:mustafa31@localhost/analytics")
    engine = create_engine(db_url)

    df = clean_dataframe(args.csv)

    print("📊 Aperçu des données nettoyées :")
    print(df.head())


     # ✅ AJOUTE CETTE LIGNE ICI
    df = df.loc[:, ~df.columns.duplicated()]

   

    df.to_sql("raw_events", engine, if_exists="append", index=False)
    print(f"✅ {len(df)} lignes insérées dans raw_events")

if __name__ == "__main__":
    main()
