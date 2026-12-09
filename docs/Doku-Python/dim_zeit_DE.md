# Python-ETL-Dokumentation: `Dim_Zeit_berinigt.py`

**Dimension:** `dim_zeit`  
**Ausgabedatei:** `dim_zeit.csv`

## 1. Zweck und Ablauf

Das Skript exportiert die Zeitdimension aus Google Sheets, normalisiert die Spaltennamen, konvertiert die Stunden- und Schichtnummern in Ganzzahlen und behandelt alle übrigen Spalten als Text. Die bereinigte Datei wird lokal zwischengespeichert und in den Google-Drive-Ordner `output` hochgeladen.

## 2. Spaltenänderungen

### 2.1 Spaltennamen

Alle Spaltennamen werden mit `str.strip().str.lower()` normalisiert.

### 2.2 Ganzzahlspalten

| Spalte | Transformation |
|---|---|
| `stunde_key` | numerische Konvertierung; ungültig/fehlend → `0`; anschließend `int` |
| `schicht_nr` | gleiche Verarbeitung |

Die Konvertierung erfolgt nur, wenn die jeweilige Spalte vorhanden ist.

### 2.3 Alle übrigen Spalten

Alle Spalten außer `stunde_key` und `schicht_nr` werden zu Strings konvertiert. Der Textwert `"nan"` wird durch einen leeren String ersetzt.

Dadurch bleiben beispielsweise Bezeichnungen und Zeitbeschreibungen als Text erhalten.

## 3. Ausgabe

Die Datei wird lokal als `temp_upload.csv` mit `index=False`, UTF-8-BOM und `sep=";"` gespeichert. Anschließend wird sie unter `dim_zeit.csv` in Google Drive hochgeladen. Anders als bei den Skripten für Datum, Lagerraum und Produktgruppe wird hier keine Suche nach alten gleichnamigen Dateien und keine Duplikatbereinigung durchgeführt.

Nach dem Upload wird die temporäre Datei gelöscht, sofern dies möglich ist.

## 4. Prüfpunkte

- Fehlende oder ungültige `stunde_key`- und `schicht_nr`-Werte werden zu `0`. Prüfen, ob dies fachlich sinnvoll ist.
- Alle weiteren Spalten werden Text. Falls die Zeitdimension weitere numerische Attribute enthält, gehen deren numerische Datentypen für spätere Berechnungen verloren.
- `astype(str)` mit anschließender Ersetzung von `"nan"` ist eine einfache Behandlung fehlender Textwerte; andere Schreibweisen wie `"None"` werden nicht ersetzt.
- Bei jedem Lauf wird eine neue Datei hochgeladen. Wiederholte Läufe können gleichnamige Dateien im Zielordner erzeugen.
- Im Quelltext sind IDs Platzhalter; `Credentials.YOUR_ID_HERE(...)` muss vor Ausführung ersetzt werden.
- OAuth-Zugangsdaten dürfen nicht in GitHub veröffentlicht werden.
