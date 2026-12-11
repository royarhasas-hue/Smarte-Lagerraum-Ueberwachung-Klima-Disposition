import os
import pandas as pd

# 1. Zielordner "output" anlegen
os.makedirs("output", exist_ok=True)

# 2. Tabellen einlesen
df_fact = pd.read_csv("Fact_messwerte_bereinigt.csv", sep=";")
df_lager = pd.read_csv("dim_lagerraum.csv", sep=";")
df_wetter = pd.read_csv("dim_wetter.csv", sep=";")

# 3. Faktentabelle vereinheitlichen (Datum, Zeit, Keys, Kommazahlen)
df_fact["datum_key"] = pd.to_datetime(
    df_fact["Datum_Key"], format="%d.%m.%Y"
).dt.strftime("%Y-%m-%d")
df_fact["stunde_key"] = df_fact["Stunde_Key"].astype(int)
df_fact["zeitpunkt"] = pd.to_datetime(
    df_fact["zeitpunkt"], format="%d.%m.%Y %H:%M"
).dt.strftime("%Y-%m-%d %H:%M:%S")

lager_map = dict(zip(df_lager["lagerraum_name"], df_lager["lagerraum_key"]))
df_fact["lagerraum_key"] = df_fact["lagerraeume"].map(lager_map)

for col in ["temperatur_c", "luftfeuchte_prozent"]:
  df_fact[col] = (
      df_fact[col]
      .astype(str)
      .str.replace(",", ".")
      .replace("nan", None)
      .astype(float)
  )

cols_fact = [
    "zeitpunkt",
    "datum_key",
    "stunde_key",
    "lagerraum_key",
    "lagerraeume",
    "temperatur_c",
    "luftfeuchte_prozent",
    "sensor_status",
]
df_fact = df_fact[cols_fact]

# 4. Wetter-Dimension um datum_key und stunde_key ergänzen
dt_wetter = pd.to_datetime(df_wetter["zeitpunkt"])
df_wetter["datum_key"] = dt_wetter.dt.strftime("%Y-%m-%d")
df_wetter["stunde_key"] = dt_wetter.dt.hour
df_wetter = df_wetter[[
    "zeitpunkt",
    "datum_key",
    "stunde_key",
    "aussentemperatur",
    "aussenfeuchte",
    "luftdruck",
]]

# 5. Alle 7 sauberen Tabellen in den Ordner "output" speichern
df_fact.to_csv("output/Fact_messwerte_final.csv", sep=";", index=False)
df_wetter.to_csv("output/dim_wetter_final.csv", sep=";", index=False)

for dim_file in [
    "dim_datum.csv",
    "dim_zeit.csv",
    "dim_lagerraum.csv",
    "dim_produktgruppe.csv",
    "dim_ampelstatus.csv",
]:
  pd.read_csv(dim_file, sep=";").to_csv(
      f"output/{dim_file}", sep=";", index=False
  )

print("Schritt 1 erledigt! Alle 7 Dateien liegen im Ordner 'output'.")