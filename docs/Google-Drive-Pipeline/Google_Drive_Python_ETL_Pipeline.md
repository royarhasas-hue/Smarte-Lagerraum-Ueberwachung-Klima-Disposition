# Google-Drive-Python-Pipeline
## Dateien aus Google Drive abrufen, in Python verarbeiten und Ergebnisse zurückspeichern

### 1. Ziel

Dieses Dokument erklärt den technischen Datenfluss zwischen Google Drive und Python. Die Anwendung greift auf freigegebene Quelldateien zu, übernimmt deren Inhalt in die Python-Umgebung, führt die im jeweiligen Skript vorgesehenen Verarbeitungsschritte aus und speichert die erzeugten Ergebnisdateien wieder in einem festgelegten Google-Drive-Ordner.

Der Ablauf folgt dem ETL-Prinzip:

- **Extract:** Dateien aus Google Drive abrufen.
- **Transform:** Daten in Python verarbeiten.
- **Load:** Ergebnisdateien zurück nach Google Drive übertragen.

### 2. Architektur

```text
Google Drive (Quelle)
        |
        | Google Drive API + OAuth 2.0
        v
Python-Anwendung
        |
        | Datei abrufen / exportieren
        v
Arbeitsspeicher oder temporärer lokaler Speicher
        |
        | Verarbeitung in Python
        v
Ergebnisdatei
        |
        | Google Drive API + MediaFileUpload
        v
Google Drive (Zielordner: output)
```

Google Drive dient als Cloud-Speicher. Python übernimmt die programmatische Verarbeitung. Die API stellt die Verbindung zwischen beiden Systemen her.

### 3. Voraussetzungen

- Google-Konto mit Zugriff auf Quell- und Zielordner.
- Projekt in der Google Cloud Console.
- Aktivierte Google Drive API.
- OAuth-2.0-Client vom Typ **Desktop app**.
- Python 3.x und die benötigten Bibliotheken.
- Lokal und sicher gespeicherte OAuth-Clientdatei.

Das verwendete Google-Konto muss die benötigten Dateien lesen und im Zielordner neue Dateien anlegen dürfen.

### 4. Google Cloud und OAuth 2.0 konfigurieren

**Google-Cloud-Projekt erstellen**
1. https://console.cloud.google.com/ öffnen und anmelden.
2. Ein Projekt erstellen oder ein vorhandenes Projekt auswählen.
3. Prüfen, ob das richtige Projekt aktiv ist.

**Google Drive API aktivieren**
1. In der Cloud Console die API-Bibliothek öffnen.
2. Nach `Google Drive API` suchen.
3. Die API öffnen und **Enable / Aktivieren** wählen.

**OAuth einrichten**
1. Die Google Auth Platform öffnen und die App-Informationen einrichten.
2. Den passenden Nutzertyp wählen. Bei privaten Google-Konten ist üblicherweise ein externer Zugriff erforderlich.
3. Falls die Anwendung im Testmodus läuft, das verwendete Konto als Testnutzer hinzufügen.
4. Unter **Clients** einen OAuth-Client erstellen.
5. Als Anwendungstyp **Desktop app** auswählen.
6. Die von Google bereitgestellte JSON-Datei herunterladen und sicher auf dem eigenen Rechner speichern.

Die OAuth-Datei enthält vertrauliche Konfigurationsdaten und gehört niemals in ein öffentliches GitHub-Repository.

### 5. Python vorbereiten

Die benötigten Pakete lassen sich im Terminal installieren:

```bash
python -m pip install --upgrade pandas numpy google-api-python-client google-auth google-auth-oauthlib google-auth-httplib2
```

| Bibliothek | Aufgabe |
|---|---|
| `google-api-python-client` | Aufrufe der Google Drive API |
| `google-auth` | Authentifizierungsdaten verwalten |
| `google-auth-oauthlib` | OAuth-Anmeldung und Einwilligung |
| `pandas` | Tabellarische Daten einlesen und verarbeiten |
| `numpy` | Numerische Operationen |
| `tkinter` | Optionales Dateifenster zur Auswahl der OAuth-Datei |

### 6. Anmeldung und Verbindung herstellen

Das Projekt verwendet **OAuth 2.0**. Der Nutzer meldet sich im Browser bei Google an und bestätigt die angeforderten Zugriffsrechte.

Der Ablauf:
1. Das Python-Skript startet die Authentifizierungsfunktion.
2. Die OAuth-Clientdatei wird ausgewählt.
3. Das Skript prüft, ob ein gespeichertes Token verwendet werden kann.
4. Falls eine Autorisierung erforderlich ist, öffnet sich der Browser.
5. Der Nutzer wählt sein Google-Konto und stimmt den angeforderten Berechtigungen zu.
6. Die Autorisierungsdaten werden an Python zurückgegeben. Ein Token kann lokal für spätere Sitzungen gespeichert werden.
7. Mit den Zugangsdaten wird der Drive-Dienst erstellt.

Der zentrale Aufruf sieht typischerweise so aus:

```python
from googleapiclient.discovery import build

service = build("drive", "v3", credentials=creds)
```

Das Objekt `service` ermöglicht anschließend die Kommunikation mit Google Drive.

### 7. Quelldateien finden

Die Drive API kann Dateien anhand ihrer Eigenschaften suchen. Für den Zugriff wird die eindeutige Datei-ID verwendet.

```python
results = service.files().list(
    q="name='Source.csv' and trashed=false",
    fields="files(id, name, mimeType)"
).execute()

files = results.get("files", [])
```

- `files().list()` sucht nach zugänglichen Dateien.
- `q` enthält die Suchbedingungen.
- `fields` begrenzt die zurückgegebenen Informationen.
- `execute()` führt die Anfrage aus.
- Die Datei-ID identifiziert die Datei eindeutig.

Bei mehrfach vorkommenden Dateinamen sollte zusätzlich der übergeordnete Ordner in die Suche einbezogen werden.

### 8. Dateien abrufen: CSV und Google Sheets

Die Abrufmethode richtet sich nach dem tatsächlichen Dateityp:

- **Reguläre CSV-Datei:** Der Dateiinhalt wird über die Drive API heruntergeladen. `MediaIoBaseDownload` kann den Inhalt beispielsweise in einen Speicherpuffer oder eine lokale Datei übertragen.
- **Google-Sheets-Dokument:** Ein natives Sheets-Dokument wird mit der Exportfunktion der Drive API in ein gewünschtes Format, beispielsweise `text/csv`, exportiert.

Ein Download und ein Export sind unterschiedliche Vorgänge. Das Skript muss die passende Methode für den jeweiligen Dateityp verwenden.

### 9. Daten in Python übernehmen

Nach dem Abruf kann der Inhalt in Python eingelesen werden. Bei CSV-Daten wird dafür häufig `pandas` verwendet.

Wenn die Datei bytes im Arbeitsspeicher enthält:

```python
import io
import pandas as pd

df = pd.read_csv(io.BytesIO(file_bytes))
```

Wenn die Datei lokal zwischengespeichert wurde:

```python
df = pd.read_csv("local_file.csv")
```

Die Daten stehen danach als DataFrame für die im Skript vorgesehenen Verarbeitungsschritte zur Verfügung.

### 10. Ergebnisdatei erzeugen

Nach der Verarbeitung wird das Ergebnis in einem geeigneten Format gespeichert. Für tabellarische Daten kann CSV verwendet werden.

```python
df.to_csv(
    "result.csv",
    index=False,
    encoding="utf-8"
)
```

Die Ergebnisdatei kann anschließend in den Cloud-Speicher übertragen und in nachfolgenden Projektphasen verwendet werden.

### 11. Ergebnis in den Drive-Zielordner hochladen

`MediaFileUpload` stellt die lokale Ergebnisdatei für den Upload bereit. `files().create()` legt sie im angegebenen Drive-Ordner an.

```python
from googleapiclient.http import MediaFileUpload

file_metadata = {
    "name": "result.csv",
    "parents": [OUTPUT_FOLDER_ID]
}

media = MediaFileUpload(
    "result.csv",
    mimetype="text/csv",
    resumable=True
)

uploaded_file = service.files().create(
    body=file_metadata,
    media_body=media,
    fields="id, name"
).execute()
```

- `name`: Name der Datei in Google Drive.
- `parents`: ID des Zielordners.
- `MediaFileUpload`: stellt den Dateiinhalt für den Upload bereit.
- `files().create()`: erstellt die Datei im Drive-Ordner.
- Die Antwort enthält unter anderem die ID und den Namen der hochgeladenen Datei.

Die Ordner-ID wird als Konfigurationswert im Skript verwendet. Projektspezifische IDs sollten nicht unnötig öffentlich geteilt werden.

### 12. Upload kontrollieren

Nach dem Upload sollte geprüft werden:
1. Wurde der API-Aufruf ohne Fehler beendet?
2. Wurde eine Datei-ID zurückgegeben?
3. Ist die Datei im richtigen Zielordner sichtbar?
4. Stimmen Name und Format?
5. Entstehen bei wiederholten Läufen unerwünschte Duplikate?

Das Verhalten bei bereits vorhandenen Dateien muss in der Anwendung festgelegt sein: Eine Ausführung kann eine neue Datei erstellen, eine vorhandene Datei aktualisieren oder eine weitere Version ablegen.

### 13. Gesamtablauf

1. Python-Skript starten.
2. OAuth-Autorisierung prüfen und bei Bedarf durchführen.
3. Verbindung zur Google Drive API aufbauen.
4. Quelldatei anhand von ID oder Suchkriterien finden.
5. CSV-Datei herunterladen oder Google Sheets exportieren.
6. Dateiinhalt in Python übernehmen.
7. Die im Skript vorgesehenen Verarbeitungsschritte ausführen.
8. Ergebnisdatei erzeugen.
9. Ergebnis in den festgelegten `output`-Ordner hochladen.
10. Gespeicherte Datei kontrollieren.

### 14. Sicherheit und Fehlerkontrolle

- OAuth-Clientdateien und Token-Dateien niemals veröffentlichen.
- Zugangsdaten nicht direkt in den Quellcode schreiben.
- Geheimnisse und temporäre Dateien über `.gitignore` vom Git-Tracking ausschließen.
- Nur erforderliche Zugriffsrechte vergeben.
- Bei Fehlern Dateiberechtigungen, Konto, Datei-ID, Ordner-ID und Dateityp kontrollieren.
- Vor erneutem Upload prüfen, ob eine gleichnamige Datei bereits existiert.
- Nur Daten veröffentlichen, deren Weitergabe ausdrücklich erlaubt ist.

### 15. Ergebnis

Die Pipeline verbindet Google Drive und Python über die Google Drive API und OAuth 2.0. Python kann damit Dateien aus dem Cloud-Speicher abrufen, in der eigenen Laufzeitumgebung verarbeiten und die erzeugten Ergebnisse wieder in einem festgelegten Drive-Ordner speichern.

Google Drive übernimmt die Speicherung, Python die Verarbeitung und die Drive API den Datentransfer zwischen beiden Systemen. Der Ablauf ist damit nachvollziehbar und kann bei Bedarf erneut ausgeführt werden.
