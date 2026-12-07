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
SKRIPT: ETL-Prozess für 'dim_datum' (Dimensionstabelle Datum)
=====================================================================
Ziel: 
1. Daten via ID abrufen.
2. Datumskonvertierung und Typanpassung (Integer, String, Boolean).
3. Bereinigung des 'output' Ordners (keine Duplikate).
4. Quelldatei bleibt unberührt.
=====================================================================
"""

# =====================================================================
# 1. KONFIGURATION (Hier anpassen)
# =====================================================================
SCOPES = ['https://www.googleapis.com/auth/drive']
# ⚠️ Die ID der Quelldatei (dim_datum) aus Google Drive
FILE_ID_TO_DOWNLOAD = "YOUR_ID_HERE"

# ID des Zielordners ('output') in Google Drive
FOLDER_ID_OUTPUT = "YOUR_ID_HERE"

# Name der Datei im 'output' Ordner
FILE_NAME = 'dim_datum.csv'

# Temporärer lokaler Speicherort
TEMP_FILE = "dim_datum.csv"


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

        # 1. Datumsspalte konvertieren (WICHTIG für die Verknüpfung)
        if 'datum_key' in df.columns:
            df['datum_key'] = pd.to_datetime(df['datum_key'], errors='coerce').dt.strftime('%Y-%m-%d')

        # 2. Ganzzahlen (Integer) für numerische Dimensionen
        int_columns = ['jahr', 'monat_nr', 'tag', 'kalenderwoche', 'wochentag_nr']
        for col in int_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)

        # 3. Boolesche Werte (True/False) konvertieren
        if 'ist_wochenende' in df.columns:
            # Wandelt Strings wie "TRUE"/"FALSE" in echte boolesche Werte um
            df['ist_wochenende'] = df['ist_wochenende'].astype(str).str.upper() == 'TRUE'

        # 4. Textspalten sicherstellen
        text_columns = ['monat_name', 'wochentag_name', 'jahreszeit']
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
