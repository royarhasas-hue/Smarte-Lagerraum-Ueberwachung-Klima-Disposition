import pandas as pd
import os
import io
import tkinter as tk
from tkinter import filedialog
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload

"""
=====================================================================
PROJEKT: Smarte Lagerraum-Überwachung & Klima-Disposition
SKRIPT: Bereinigung 'dim_ampelstatus' via ID & Upload zu Google Drive
=====================================================================
"""

# =====================================================================
# 1. Konfiguration (Einstellungen)
# =====================================================================
SCOPES = ['https://www.googleapis.com/auth/drive']
# ⚠️ Die ID der Quelldatei (dim_ampelstatus) aus Google Drive
FILE_ID_TO_DOWNLOAD = "YOUR_ID_HERE"  # BITTE HIER DIE KORREKTE ID EINFÜGEN!

# ID des Zielordners ('output') in Google Drive
FOLDER_ID_OUTPUT = "YOUR_ID_HERE"

# Name der Datei im 'output' Ordner
FILE_NAME = 'dim_ampelstatus.csv'

# Temporärer lokaler Speicherort (wird nach dem Upload gelöscht)
TEMP_FILE = "temp_ampel.csv"


# =====================================================================
# 2. Authentifizierung (Anmeldung bei Google Drive)
# =====================================================================
def get_drive_service():
    print("🔑 Authentifizierung läuft...")
    root = tk.Tk()
    root.withdraw()
    cred_path = filedialog.askopenfilename(title="Wählen Sie credentials.json", filetypes=[("JSON", "*.json")])

    if not cred_path:
        return None

    token_path = os.path.join(os.path.dirname(cred_path), 'token.json')
    creds = Credentials.YOUR_ID_HERE(token_path, SCOPES) if os.path.exists(token_path) else None

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(cred_path, SCOPES)
        creds = flow.run_local_server(port=0)
        with open(token_path, 'w') as f:
            f.write(creds.to_json())

    return build('drive', 'v3', credentials=creds)


# =====================================================================
# 3. Herunterladen (via Export für Google Sheets) & Bereinigen
# =====================================================================
print("1. Lade Datei herunter und bereinige...")
service = get_drive_service()

if service:
    try:
        # 🛠️ WICHTIG: 'export_media' anstelle von 'get_media' für Google Sheets!
        request = service.files().export_media(fileId=FILE_ID_TO_DOWNLOAD, mimeType='text/csv')

        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()

        # Daten in Pandas laden
        fh.seek(0)
        df = pd.read_csv(fh, encoding='utf-8-sig')
        print(f"   -> {len(df)} Zeilen erfolgreich heruntergeladen.")

        # A) Spaltennamen normalisieren (Kleinbuchstaben, keine Leerzeichen)
        df.columns = df.columns.str.strip().str.lower()

        # B) Datentypen für dim_ampelstatus anpassen
        # 'ampel_key' und 'sortierung' müssen Ganzzahlen (Integer) sein
        df['ampel_key'] = pd.to_numeric(df['ampel_key'], errors='coerce').fillna(0).astype(int)
        df['sortierung'] = pd.to_numeric(df['sortierung'], errors='coerce').fillna(0).astype(int)

        # 'ampel_status', 'farbe_hex', 'bedeutung' bleiben Text (String)
        text_columns = ['ampel_status', 'farbe_hex', 'bedeutung']
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).replace('nan', '')

        # C) Lokal als CSV speichern (Semikolon für Power BI)
        df.to_csv(TEMP_FILE, index=False, encoding='utf-8-sig', sep=';')
        print("   -> Daten erfolgreich bereinigt.")

    except Exception as e:
        print(f"❌ Fehler beim Download/Bereinigung: {e}")
        exit()

    # =================================================================
    # 4. In den 'output' Ordner hochladen
    # =================================================================
    print("2. Lade Datei in den 'output' Ordner hoch...")

    file_metadata = {'name': FILE_NAME, 'parents': [FOLDER_ID_OUTPUT]}
    media = MediaFileUpload(TEMP_FILE, mimetype='text/csv', resumable=True)

    try:
        service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        print(f"✅ FERTIG! '{FILE_NAME}' wurde erfolgreich in den 'output' Ordner hochgeladen.")

        # 🛠️ Sicheres Löschen der temporären Datei (verhindert WinError 32)
        try:
            if os.path.exists(TEMP_FILE):
                os.remove(TEMP_FILE)
                print("   -> Temporäre Datei erfolgreich gelöscht.")
        except Exception as e:
            print(f"   -> Warnung: Temporäre Datei konnte nicht gelöscht werden (evtl. noch geöffnet).")

    except Exception as e:
        print(f"❌ Fehler beim Upload: {e}")
