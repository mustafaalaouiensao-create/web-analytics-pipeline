import os
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from user_agents import parse as ua_parse
import geoip2.database

load_dotenv()

DB_URL = os.getenv("DB_URL", "mysql+pymysql://user:password@localhost/analytics")
GEOIP_DB = os.getenv("GEOIP_CITY_DB", "./GeoLite2-City.mmdb")

def infer_device(ua_str):
    try:
        ua = ua_parse(ua_str or "")
        if ua.is_mobile: return "mobile"
        if ua.is_tablet: return "tablet"
        if ua.is_pc: return "desktop"
        if ua.is_bot: return "bot"
        return "other"
    except Exception:
        return "unknown"

def geo_from_ip(reader, ip):
    if not ip: return ("", "")
    try:
        r = reader.city(ip)
        return (r.country.name or "", r.city.name or "")
    except Exception:
        return ("", "")

def build_sessions(df):
    df = df.sort_values(["ip","timestamp"])
    df["prev_ts"] = df.groupby("ip")["timestamp"].shift(1)
    gap = (df["timestamp"] - df["prev_ts"]).dt.total_seconds().div(60)
    new_session = gap.isna() | (gap > 30)
    df["session_idx"] = new_session.groupby(df["ip"]).cumsum()
    df["session_id"] = df["ip"].astype(str) + "_" + df["session_idx"].astype(str)
    return df.drop(columns=["prev_ts","session_idx"])

def main():
    engine = create_engine(DB_URL)

    # Lire les données brutes
    raw = pd.read_sql("SELECT * FROM raw_events", engine)
    if raw.empty:
        print("⚠️ Aucune donnée dans raw_events.")
        return

    raw["timestamp"] = pd.to_datetime(raw["timestamp"], errors="coerce")
    raw = raw.dropna(subset=["timestamp"]).copy()

    # Device
    raw["device"] = raw["user_agent"].apply(infer_device)

    # Géolocalisation
    pays, ville = [], []
    if os.path.exists(GEOIP_DB):
        with geoip2.database.Reader(GEOIP_DB) as reader:
            for ip in raw["ip"].fillna("").astype(str):
                cty, ci = geo_from_ip(reader, ip)
                pays.append(cty); ville.append(ci)
    else:
        pays = [""] * len(raw); ville = [""] * len(raw)
    raw["pays"] = pays; raw["ville"] = ville

    # Sessions
    raw = build_sessions(raw)

    # Colonnes finales
    keep = ["timestamp","ip","session_id","pays","ville","device","url","referrer","navigateur","os","status_code","response_time","event_type"]
    for k in keep:
        if k not in raw.columns:
            raw[k] = None
    cleaned = raw[keep]

    # Enregistrement
    cleaned.to_sql("events_cleaned", engine, if_exists="append", index=False)
    print(f"✅ {len(cleaned)} lignes insérées dans events_cleaned")

if __name__ == "__main__":
    main()
