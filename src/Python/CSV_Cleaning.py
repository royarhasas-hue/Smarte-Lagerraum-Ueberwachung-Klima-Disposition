import pandas as pd
import numpy as np
import re
import os
import sys

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# ============================================================
# PROJEKT: Smarte Lagerraum-Überwachung & Klima-Disposition
# AUTOMATISIERTE DATENBEREINIGUNG MIT GOOGLE DRIVE
# ============================================================

# 1. KONFIGURATION

SOURCE_FILE_NAME = "Fact_Lagerraum_Messwerte.csv"

# Google Drive Zielordner (zweiter Ordner)
DESTINATION_FOLDER_ID = "YOUR_ID_HERE"

OUTPUT_NAME = "Bereinigte_Daten_Final.csv"

OUTPUT_FILE = os.path.join(
    os.getcwd(),
    OUTPUT_NAME
)

SCOPES = ["https://www.googleapis.com/auth/drive"]


# 2. GOOGLE DRIVE LOGIN

def google_drive_login():

    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.YOUR_ID_HERE(
            "token.json", SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secret.json",
                SCOPES
            )

            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build(
        "drive",
        "v3",
        credentials=creds
    )


# 3. QUELLDATEI IN GOOGLE DRIVE SUCHEN

print("\n1. Suche Quelldatei in Google Drive...")

try:

    service = google_drive_login()

    query = (
        f"name = '{SOURCE_FILE_NAME}' "
        "and trashed = false"
    )

    result = service.files().list(
        q=query,
        spaces="drive",
        pageSize=100,
        orderBy="modifiedTime desc",
        fields="files(id, name, mimeType, modifiedTime)",
        supportsAllDrives=True,
        YOUR_ID_HERE=True
    ).execute()

    source_files = result.get("files", [])

    if len(source_files) == 0:
        raise FileNotFoundError(
            f"{SOURCE_FILE_NAME} wurde nicht gefunden."
        )

    if len(source_files) > 1:

        print("Mehrere Dateien mit diesem Namen gefunden:")

        for file in source_files:
            print(file["name"], file["id"])

        raise RuntimeError(
            "Bitte Quelldatei eindeutig auswählen. "
            "Es wurden keine Daten verarbeitet."
        )

    source_file_id = source_files[0]["id"]

    print("Quelldatei gefunden!")
    print("Datei:", SOURCE_FILE_NAME)


except Exception as e:

    print("Google Drive Fehler:", e)
    sys.exit(1)


# 4. CSV AUS GOOGLE DRIVE HERUNTERLADEN

print("\n2. Lade CSV-Datei herunter...")

try:

    request = service.files().get_media(
        fileId=source_file_id,
        supportsAllDrives=True
    )

    with open("temp_raw.csv", "wb") as file:

        downloader = MediaIoBaseDownload(
            file,
            request
        )

        done = False

        while not done:
            status, done = downloader.next_chunk()

    df = pd.read_csv(
        "temp_raw.csv",
        sep=",",
        encoding="utf-8-sig"
    )

    print("Rohdaten geladen:", len(df), "Zeilen")

except Exception as e:

    print("Download Fehler:", e)
    sys.exit(1)


# 5. SPALTEN PRÜFEN

print("\n3. Prüfe Datenstruktur...")

required_columns = [
    "zeitpunkt",
    "lagerraeume",
    "messgroesse",
    "mittelwert"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Fehlende Spalten: {missing_columns}"
    )


# 6. MESSWERTE BEREINIGEN (REGEX)

print("\n4. Bereinige Messwerte...")

monate_map = {
    "Jan": "01",
    "Feb": "02",
    "Mrz": "03",
    "Apr": "04",
    "Mai": "05",
    "Jun": "06",
    "Jul": "07",
    "Aug": "08",
    "Sep": "09",
    "Okt": "10",
    "Nov": "11",
    "Dez": "12"
}


def repariere_wert(val):

    val_str = str(val).strip()

    match = re.match(
        r"^(\d{1,2})\.\s*([A-Za-z]{3})$",
        val_str
    )

    if match:

        vorkomma = match.group(1)
        monat_str = match.group(2)

        if monat_str in monate_map:

            return float(
                f"{vorkomma}.{monate_map[monat_str]}"
            )

    try:
        return float(val_str)

    except ValueError:
        return np.nan


df["wert_bereinigt"] = (
    df["mittelwert"].apply(repariere_wert)
)

df["zeitpunkt"] = pd.to_datetime(
    df["zeitpunkt"],
    format="%d.%m.%Y %H:%M",
    errors="coerce"
)

# Ungültige Zeitpunkte entfernen
df = df.dropna(subset=["zeitpunkt", "lagerraeume"])


# 7. LONG FORMAT IN WIDE FORMAT UMWANDELN

print("\n5. Erstelle Wide-Format...")

df_wide = df.pivot_table(
    index=["zeitpunkt", "lagerraeume"],
    columns="messgroesse",
    values="wert_bereinigt",
    aggfunc="mean"
).reset_index()

df_wide.columns.name = None

df_wide = df_wide.rename(
    columns={
        "Temperatur": "temperatur_c",
        "Luftfeuchte": "luftfeuchte_prozent"
    }
)

# Fehlende Messspalten ergänzen
for col in ["temperatur_c", "luftfeuchte_prozent"]:

    if col not in df_wide.columns:
        df_wide[col] = np.nan


# 8. VOLLSTÄNDIGES STUNDEN-RASTER

print("\n6. Erstelle vollständiges Stunden-Raster...")

if df_wide.empty:
    raise ValueError("Keine gültigen Daten vorhanden.")

alle_stunden = pd.date_range(
    start=df_wide["zeitpunkt"].min(),
    end=df_wide["zeitpunkt"].max(),
    freq="h"
)

alle_raeume = sorted(
    df_wide["lagerraeume"].unique()
)

raster = pd.MultiIndex.from_product(
    [alle_stunden, alle_raeume],
    names=["zeitpunkt", "lagerraeume"]
).to_frame(index=False)

df_clean = pd.merge(
    raster,
    df_wide,
    on=["zeitpunkt", "lagerraeume"],
    how="left"
)


# 9. SENSOR STATUS UND ZEITSCHLÜSSEL

print("\n7. Erstelle Status und Schlüssel...")

df_clean["sensor_status"] = np.where(
    df_clean["temperatur_c"].isna()
    | df_clean["luftfeuchte_prozent"].isna(),
    "Ausfall",
    "OK"
)

df_clean["Datum_Key"] = (
    df_clean["zeitpunkt"].dt.date
)

df_clean["Stunde_Key"] = (
    df_clean["zeitpunkt"].dt.hour
)


# 10. CSV LOKAL SPEICHERN

print("\n8. Speichere bereinigte CSV...")

df_clean.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("Lokale Datei gespeichert!")


# 11. GOOGLE DRIVE ZIELDATEI SUCHEN

print("\n9. Suche vorhandene Datei im Zielordner...")

try:

    destination_query = (
        f"name = '{OUTPUT_NAME}' "
        f"and '{DESTINATION_FOLDER_ID}' in parents "
        "and trashed = false"
    )

    result = service.files().list(
        q=destination_query,
        spaces="drive",
        pageSize=100,
        fields="files(id, name)",
        supportsAllDrives=True,
        YOUR_ID_HERE=True
    ).execute()

    existing_files = result.get("files", [])

    media = MediaFileUpload(
        OUTPUT_FILE,
        mimetype="text/csv",
        resumable=True
    )

    if existing_files:

        # Vorhandene Datei aktualisieren

        file_id = existing_files[0]["id"]

        service.files().update(
            fileId=file_id,
            media_body=media,
            supportsAllDrives=True
        ).execute()

        print("Bestehende Datei aktualisiert!")

        # Eventuelle doppelte Dateien entfernen
        for duplicate in existing_files[1:]:

            service.files().delete(
                fileId=duplicate["id"],
                supportsAllDrives=True
            ).execute()

    else:

        # Neue Datei erstellen

        file_metadata = {
            "name": OUTPUT_NAME,
            "parents": [DESTINATION_FOLDER_ID]
        }

        service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id, name",
            supportsAllDrives=True
        ).execute()

        print("Neue Datei in Google Drive erstellt!")


except Exception as e:

    print("Upload Fehler:", e)
    print("Die lokale Datei bleibt erhalten.")
    sys.exit(1)


# 12. ABSCHLUSSKONTROLLE

ausfaelle_count = (
    df_clean["sensor_status"] == "Ausfall"
).sum()

print("\n" + "=" * 55)
print("DATENBEREINIGUNG ERFOLGREICH!")
print("=" * 55)

print("Quelldatei:", SOURCE_FILE_NAME)
print("Zieldatei:", OUTPUT_NAME)
print("Zeilen:", len(df_clean))
print("Spalten:", len(df_clean.columns))
print("Sensor-Ausfälle:", ausfaelle_count)

print("Google Drive Upload: ERFOLGREICH")
print("Lokale Speicherung: ERFOLGREICH")

print("=" * 55)
