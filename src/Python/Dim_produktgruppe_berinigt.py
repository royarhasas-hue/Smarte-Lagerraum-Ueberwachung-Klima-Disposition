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
SKRIPT: ETL-Prozess für 'dim_produktgruppe' (Dimensionstabelle Produktgruppe)
=====================================================================
Ziel: 
1. Daten via ID abrufen.
2. Typanpassung (Integer, Float, String) basierend auf dem Dateninhalt.
3. Bereinigung des 'output' Ordners (keine Duplikate).
4. Quelldatei bleibt unberührt.
=====================================================================
"""

# =====================================================================
# 1. KONFIGURATION (Hier anpassen)
# =====================================================================
SCOPES = ['https://www.googleapis.com/auth/drive']
# ⚠️ Die ID der Quelldatei (dim_produktgruppe) aus Google Drive
FILE_ID_TO_DOWNLOAD = "YOUR_ID_HERE"

# ID des Zielordners ('output') in Google Drive
FOLDER_ID_OUTPUT = "YOUR_ID_HERE"

# Name der Datei im 'output' Ordner
FILE_NAME = 'dim_produktgruppe.csv'

# Temporärer lokaler Speicherort
TEMP_FILE = "YOUR_ID_HERE.csv"


# =====================================================================
# 2. AUTHENTIFIZIERUNG
# =====================================================================
def get_drive_service():
    print("🔑 Authentifizierung läuft...")
    root = tk.Tk()
    root.withdraw()
    cred_path = filedialog.askopenfilename(title="Wählen Sie credentials.json", filetypes=[("JSON", "*.json")])

    if not cred_path:
        print("❌ Keine Datei ausgewählt. Abbruch.")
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
# 3. EXTRACT & TRANSFORM (Herunterladen und Bereinigen)
# =====================================================================
def process_data(service):
    print("1. Lade Datei herunter und bereinige...")
    try:
        # Abrufen der Google Sheet als CSV
        request = service.files().export_media(fileId=FILE_ID_TO_DOWNLOAD, mimeType='text/csv')
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()

        fh.seek(0)
        df = pd.read_csv(fh, encoding='utf-8-sig')
        print(f"   -> {len(df)} Zeilen erfolgreich heruntergeladen.")

        # A) Spaltennamen normalisieren
        df.columns = df.columns.str.strip().str.lower()

        # B) Typanpassung (Datentypen für Power BI optimieren)

        # 1. Ganzzahlen (Integer) für Keys und Toleranzen
        int_columns = ['produktgruppe_key', 'toleranz_temp_c', 'toleranz_feuchte_pct']
        for col in int_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

        # 2. Gleitkommazahlen (Float) für Messwerte (Min/Max)
        # Ersetzt Komma durch Punkt, falls die Daten im deutschen Format vorliegen
        float_columns = ['temp_min_c', 'temp_max_c', 'feuchte_min_pct', 'feuchte_max_pct']
        for col in float_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).str.replace(',', '.', regex=False)
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # 3. Textspalten (String) sicherstellen
        text_columns = ['produktgruppe_name', 'quelle']
        for col in text_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).replace('nan', '')

        # C) Lokal als CSV speichern (Semikolon für Power BI)
        df.to_csv(TEMP_FILE, index=False, encoding='utf-8-sig', sep=';')
        print("   -> Daten erfolgreich bereinigt und typisiert.")
        return True

    except Exception as e:
        print(f"❌ Fehler beim Download/Bereinigung: {e}")
        return False


# =====================================================================
# 4. LOAD (Bereinigen des Zielordners & Hochladen)
# =====================================================================
def upload_to_drive(service):
    print("2. Prüfe, ob alte Versionen im 'output' Ordner existieren...")

    try:
        # Suche nach Dateien mit demselben Namen im Zielordner
        results = service.files().list(
            q=f"name='{FILE_NAME}' and '{FOLDER_ID_OUTPUT}' in parents and trashed=false",
            fields="files(id, name)"
        ).execute()
        items = results.get('files', [])

        # Lösche alle alten Versionen, um Duplikate zu vermeiden
        if items:
            print(f"   -> {len(items)} alte Version(en) gefunden. Werden gelöscht...")
            for item in items:
                service.files().delete(fileId=item['id']).execute()
        else:
            print("   -> Keine alten Versionen gefunden.")

        # Hochladen der neuen Datei
        print("3. Lade neue Datei hoch...")
        file_metadata = {'name': FILE_NAME, 'parents': [FOLDER_ID_OUTPUT]}
        media = MediaFileUpload(TEMP_FILE, mimetype='text/csv', resumable=True)

        service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        print(f"✅ FERTIG! '{FILE_NAME}' wurde erfolgreich als EINZIGE Version hochgeladen.")

    except Exception as e:
        print(f"❌ Fehler beim Upload: {e}")


# =====================================================================
# 5. HAUPTPROGRAMM
# =====================================================================
if __name__ == "__main__":
    service = get_drive_service()

    if service:
        if process_data(service):
            upload_to_drive(service)

            # Sicheres Löschen der temporären Datei
            try:
                if os.path.exists(TEMP_FILE):
                    os.remove(TEMP_FILE)
            except Exception:
                print("   -> Warnung: Temporäre Datei konnte nicht gelöscht werden (evtl. geöffnet).")
