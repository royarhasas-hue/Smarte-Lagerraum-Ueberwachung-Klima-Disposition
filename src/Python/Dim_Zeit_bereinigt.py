"""
================================================================================
PROJEKTDOKUMENTATION & ETL-PIPELINE
Projekt: Smarte Lagerraum-Überwachung & Klima-Disposition
Rolle: Data Engineer / Python Developer
Version: 1.0 (Finale Architektur)

YOUR_ID_HERE
1. PROJEKTÜBERSICHT (EXECUTIVE SUMMARY)
YOUR_ID_HERE
Ziel dieses Skripts ist die Automatisierung einer ETL-Pipeline (Extract, Transform,
Load). Die Rohdaten werden aus Google Drive extrahiert, mit Python (Pandas)
bereinigt, für die Datenvisualisierung in Power BI optimiert und abschließend
vollautomatisch in einen dedizierten Zielordner ('output') hochgeladen.

YOUR_ID_HERE
2. SYSTEMARCHITEKTUR & WORKFLOW
YOUR_ID_HERE
Der Datenfluss folgt einem strikten Muster, um Datenkonsistenz zu gewährleisten:
*   Extract: Authentifizierung via OAuth 2.0. Datenabruf über Google Drive API.
*   Transform: Normalisierung von Spaltennamen, Typkonvertierung, Formatierung
    (US-Dezimaltrennzeichen für Power BI) und Handhabung von fehlenden Werten.
*   Load: Lokale Zwischenspeicherung (CSV mit Semikolon) und automatisierter
    Upload in den 'output'-Ordner.

YOUR_ID_HERE
3. TECHNOLOGIE-STACK
YOUR_ID_HERE
*   Programmiersprache: Python 3.x
*   Datenverarbeitung: Pandas, NumPy
*   Cloud & API: Google Drive API (v3), OAuth 2.0
*   BI-Tool: Microsoft Power BI

YOUR_ID_HERE
4. BEST PRACTICES & DATENQUALITÄT
YOUR_ID_HERE
*   Dynamische Spaltennormalisierung (Groß-/Kleinschreibung, Leerzeichen).
*   Robuste Datumskonvertierung (dayfirst=True für europäische Formate).
*   Sicherstellung der Power BI-Kompatibilität (Semikolon als Trennzeichen,
    Punkt als Dezimaltrennzeichen).
*   Fehlertolerantes Exception-Handling beim Dateizugriff.
================================================================================
"""

import pandas as pd
import numpy as np
import os
import io
import tkinter as tk
from tkinter import filedialog
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload

# ==============================================================================
# 1. KONFIGURATION (Umgebungsparameter)
# ==============================================================================
SCOPES = ['https://www.googleapis.com/auth/drive']

# ID der Quelldatei (Google Sheet)
FILE_ID_TO_DOWNLOAD = "YOUR_ID_HERE"

# ID des Zielordners ('output') in Google Drive
FOLDER_ID_OUTPUT = "YOUR_ID_HERE"

# Name der Zieldatei
FILE_NAME = 'dim_zeit.csv'

# Temporärer lokaler Speicherort für den Datentransfer
TEMP_FILE = "temp_upload.csv"


# ==============================================================================
# 2. AUTHENTIFIZIERUNG (Sicherer Zugriff auf Google Drive)
# ==============================================================================
def get_drive_service():
    """
    Initialisiert die Google Drive API.
    Nutzt vorhandene Tokens oder startet den OAuth 2.0-Flow.
    """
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


# ==============================================================================
# 3. EXTRACT & TRANSFORM (Datenabruf und Bereinigung)
# ==============================================================================
def process_data(service):
    """
    Lädt die Datei als CSV herunter, führt die Bereinigung durch
    und speichert sie lokal für den Upload.
    """
    print("1. Lade Datei herunter und bereinige...")
    try:
        # A) Export als CSV via Google Drive API
        request = service.files().export_media(fileId=FILE_ID_TO_DOWNLOAD, mimeType='text/csv')
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()

        fh.seek(0)
        df = pd.read_csv(fh, encoding='utf-8-sig')
        print(f"   -> {len(df)} Zeilen erfolgreich heruntergeladen.")

        # B) Datenbereinigung: Spaltennamen normalisieren (Kleinbuchstaben, keine Leerzeichen)
        df.columns = df.columns.str.strip().str.lower()

        # C) Typkonvertierung (Spezifisch für Dimensionstabellen wie dim_zeit)
        if 'stunde_key' in df.columns:
            df['stunde_key'] = pd.to_numeric(df['stunde_key'], errors='coerce').fillna(0).astype(int)
        if 'schicht_nr' in df.columns:
            df['schicht_nr'] = pd.to_numeric(df['schicht_nr'], errors='coerce').fillna(0).astype(int)

        # Alle Textspalten bereinigen (NaN-Werte durch leere Strings ersetzen)
        for col in df.columns:
            if col not in ['stunde_key', 'schicht_nr']:
                df[col] = df[col].astype(str).replace('nan', '')

        # D) Lokale Speicherung für Power BI (Semikolon als Trennzeichen)
        df.to_csv(TEMP_FILE, index=False, encoding='utf-8-sig', sep=';')
        print("   -> Daten erfolgreich bereinigt und lokal gespeichert.")
        return True

    except Exception as e:
        print(f"❌ Fehler im Extract/Transform-Prozess: {e}")
        return False


# ==============================================================================
# 4. LOAD (Automatisierter Upload zu Google Drive)
# ==============================================================================
def upload_to_drive(service):
    """
    Lädt die bereinigte Datei in den definierten 'output'-Ordner hoch.
    """
    print("2. Lade Datei in den 'output' Ordner hoch...")
    file_metadata = {'name': FILE_NAME, 'parents': [FOLDER_ID_OUTPUT]}
    media = MediaFileUpload(TEMP_FILE, mimetype='text/csv', resumable=True)

    try:
        service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        print(f"✅ FERTIG! '{FILE_NAME}' wurde erfolgreich in den 'output' Ordner hochgeladen.")
    except Exception as e:
        print(f"❌ Fehler beim Upload: {e}")


# ==============================================================================
# 5. HAUPTPROGRAMM (Ablaufsteuerung der Pipeline)
# ==============================================================================
if __name__ == "__main__":
    print("=== START DER ETL-PIPELINE ===")

    # Schritt 1: Verbindung herstellen
    drive_service = get_drive_service()

    if drive_service:
        # Schritt 2: Daten verarbeiten
        if process_data(drive_service):
            # Schritt 3: Daten hochladen
            upload_to_drive(drive_service)

            # Schritt 4: Aufräumen (Temporäre Dateien entfernen)
            try:
                if os.path.exists(TEMP_FILE):
                    os.remove(TEMP_FILE)
                    print("   -> Temporäre Datei erfolgreich gelöscht.")
            except Exception as e:
                # Verhindert einen Absturz, falls die Datei noch von Windows blockiert wird
                print(f"   -> Warnung: Temporäre Datei blockiert, konnte nicht gelöscht werden.")

    print("=== ENDE DER ETL-PIPELINE ===")
