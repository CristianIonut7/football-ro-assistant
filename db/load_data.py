import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

LUNI_RO = {
    'ian': '01', 'feb': '02', 'mar': '03', 'apr': '04',
    'mai': '05', 'iun': '06', 'iul': '07', 'aug': '08',
    'sep': '09', 'oct': '10', 'nov': '11', 'dec': '12'
}

def parse_data(data_str):
    if not data_str:
        return None
    try:
        parts = str(data_str).split(',')[0].strip().split()
        zi, luna, an = parts[0], parts[1], parts[2]
        luna_nr = LUNI_RO.get(luna.lower(), '01')
        return f"{an}-{luna_nr}-{zi.zfill(2)}"
    except:
        return None

conn = psycopg2.connect(
    dbname="football_ro",
    user="football",
    password="football123",
    host="localhost"
)
cur = conn.cursor()

# 1. Meciuri
print("Încarc meciuri...")
df = pd.read_csv("scraper/raw_data/meciuri_sezon_55.csv")
df = df.where(pd.notnull(df), None)
df['data'] = df['data'].apply(parse_data)

records = [(
    row['id_meci'],
    row['etapa'],
    row['data'],
    row['echipa_acasa'],
    row['echipa_deplasare'],
    row['scor_acasa'],
    row['scor_deplasare'],
    'sezon_regular'
) for _, row in df.iterrows()]

execute_values(cur, """
    INSERT INTO meciuri (id_meci, etapa, data, echipa_gazda, echipa_oaspeti, goluri_gazda, goluri_oaspeti, faza)
    VALUES %s ON CONFLICT DO NOTHING
""", records)
print(f"  {cur.rowcount} meciuri inserate")

# 2. Evenimente
print("Încarc evenimente...")
df_ev = pd.read_csv("scraper/raw_data/evenimente_sezon_55.csv")
df_ev = df_ev.where(pd.notnull(df_ev), None)

records = [tuple(row) for row in df_ev.itertuples(index=False)]
execute_values(cur, """
    INSERT INTO evenimente (id_meci, tip, echipa, minut, jucator, jucator_in)
    VALUES %s ON CONFLICT DO NOTHING
""", records)
print(f"  {cur.rowcount} evenimente inserate")

# 3. Avancronici
print("Încarc avancronici...")
df_av = pd.read_csv("scraper/raw_data/avancronici_sezon_55.csv")
df_av = df_av.where(pd.notnull(df_av), None)

records = [tuple(row) for row in df_av.itertuples(index=False)]
execute_values(cur, """
    INSERT INTO avancronici (id_meci, text)
    VALUES %s ON CONFLICT DO NOTHING
""", records)
print(f"  {cur.rowcount} avancronici inserate")

conn.commit()
cur.close()
conn.close()
print("\nGata!")