import pandas as pd
import numpy as np
import sys
import os
import io
import tkinter as tk
from tkinter import filedialog
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

"""
=====================================================================
PROJEKT: Smarte Lagerraum-Überwachung & Klima-Disposition
SKRIPT: Bereinigung von Wetterdaten & Upload zu Google Drive
=====================================================================
Dieses Skript lädt die Wetterdaten direkt aus Google Sheets, bereinigt sie, 
formatiert sie für Power BI (Punkt als Dezimaltrennzeichen, Semikolon als Spaltentrenner) 
und lädt die fertige Datei direkt in den 'output' Ordner auf Google Drive hoch.
=====================================================================
"""

# =====================================================================
# 1. Konfiguration (Einstellungen)
# =====================================================================
SCOPES = ['https://www.googleapis.com/auth/drive']

# ID des Zielordners ('output') in Google Drive
FOLDER_ID_OUTPUT = "YOUR_ID_HERE"
FILE_NAME = 'dim_wetter.csv'

# Google Sheets Quell-URL (GID wurde entfernt, um die erste Tabelle standardmäßig zu laden)
sheet_id = "YOUR_ID_HERE"
url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv'

# Temporärer lokaler Speicherort
temp_file_path = "Fact_wetter.csv"

# =====================================================================
# 2. Daten herunterladen und bereinigen
# =====================================================================
print("1. Lade Rohdaten von Google Sheets herunter...")
try:
    df = pd.read_csv(url, encoding='utf-8-sig')
    print(f"   -> {len(df)} Zeilen erfolgreich geladen.")
except Exception as e:
    print(f"❌ Fehler beim Download: {e}")
    print("   -> Tipp: Stellen Sie sicher, dass die Google Sheet für 'Jeder mit dem Link' freigegeben ist.")
    sys.exit()

print("2. Bereinige Daten und formatiere Spalten...")

# A) Zeitstempel (zeitpunkt) bereinigen
df['zeitpunkt'] = pd.to_datetime(df['zeitpunkt'], errors='coerce')

# B) Numerische Spalten in Zahlen umwandeln (Komma zu Punkt für US-Format)
numerische_spalten = ['aussentemperatur', 'aussenfeuchte', 'luftdruck']
for spalte in numerische_spalten:
    if spalte in df.columns:
        # Konvertiert zu String, ersetzt Komma mit Punkt, wandelt in Float um
        df[spalte] = df[spalte].astype(str).str.replace(',', '.', regex=False)
        df[spalte] = pd.to_numeric(df[spalte], errors='coerce')

# C) Zeilen ohne gültigen Zeitstempel entfernen
df = df.dropna(subset=['zeitpunkt'])

# D) Daten nach Zeit sortieren und Duplikate entfernen
df = df.sort_values(by='zeitpunkt').reset_index(drop=True)
df = df.drop_duplicates(subset=['zeitpunkt'], keep='first')

# E) Zusätzliche Spalten für Power BI erstellen
df['Datum_Key'] = df['zeitpunkt'].dt.date
df['Stunde_Key'] = df['zeitpunkt'].dt.hour
df['sensor_status'] = np.where(df['aussentemperatur'].isna(), 'Ausfall', 'OK')

# F) Datum für Power BI formatieren (YYYY-MM-DD HH:MM:SS)
df['zeitpunkt'] = df['zeitpunkt'].dt.strftime('%Y-%m-%d %H:%M:%S')

# =====================================================================
# 3. Lokal speichern (als Zwischenschritt für den Upload)
# =====================================================================
print("3. Speichere bereinigte Datei lokal...")
# Wir speichern mit Semikolon (;) als Trennzeichen und Punkt (.) für Dezimalzahlen
df.to_csv(temp_file_path, index=False, encoding='utf-8-sig', sep=';', decimal='.')

# =====================================================================
# 4. Authentifizierung (Google Drive)
# =====================================================================
print("4. Bitte wählen Sie die Datei 'credentials.json' aus...")
root = tk.Tk()
root.withdraw()
CREDENTIALS_PATH = filedialog.askopenfilename(
    title="Wählen Sie credentials.json",
    filetypes=[("JSON files", "*.json")]
)

if not CREDENTIALS_PATH:
    print("❌ Keine Datei ausgewählt. Abbruch.")
    sys.exit()

TOKEN_PATH = os.path.join(os.path.dirname(CREDENTIALS_PATH), 'token.json')
creds = None
if os.path.exists(TOKEN_PATH):
    creds = Credentials.YOUR_ID_HERE(TOKEN_PATH, SCOPES)
if not creds or not creds.valid:
    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
    creds = flow.run_local_server(port=0)
    with open(TOKEN_PATH, 'w') as token:
        token.write(creds.to_json())

service = build('drive', 'v3', credentials=creds)

# =====================================================================
# 5. Hochladen in den 'output' Ordner
# =====================================================================
print("5. Lade Datei in den 'output' Ordner hoch...")

file_metadata = {
    'name': FILE_NAME,
    'parents': [FOLDER_ID_OUTPUT]
}
media = MediaFileUpload(temp_file_path, mimetype='text/csv', resumable=True)

try:
    new_file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()
    print(f"✅ FERTIG! Datei wurde erfolgreich in den 'output' Ordner hochgeladen.")

    # Temporäre Datei löschen
    os.remove(temp_file_path)

except Exception as e:
    print(f"❌ Fehler beim Upload: {e}")

print("=====================================================================")
print(f"📊 Neue Form: {df.shape[0]} Zeilen und {df.shape[1]} Spalten.")
print(f"⚠️ Anzahl der fehlenden Werte (Ausfall): {len(df[df['sensor_status'] == 'Ausfall'])}")
