# Python-ETL-Dokumentation: `Dim_Lagerraum_berinigt.py`

**Dimension:** `dim_lagerraum`  
**Ausgabedatei:** `dim_lagerraum.csv`

## 1. Zweck

Das Skript exportiert die Lagerraum-Dimension aus Google Sheets, standardisiert die Spaltennamen, konvertiert den Lagerraum-Schlüssel in eine Ganzzahl und behandelt alle übrigen Spalten als Text. Anschließend wird die CSV für Power BI gespeichert und in Google Drive hochgeladen.

## 2. Spaltenänderungen

### 2.1 Spaltennamen

Alle Spaltennamen werden mit `str.strip().str.lower()` normalisiert:
- äußere Leerzeichen entfernt;
- Kleinbuchstaben verwendet.

### 2.2 Schlüsselspalte

| Spalte | Änderung |
|---|---|
| `lagerraum_key` | numerische Konvertierung mit `errors="coerce"`; fehlende/ungültige Werte → `0`; anschließend `int` |

### 2.3 Alle übrigen Spalten

Jede Spalte außer `lagerraum_key` wird mit `astype(str)` in Text umgewandelt. Der Textwert `"nan"` wird durch `""` ersetzt.

Damit werden beispielsweise Namen, Sensor-IDs, technische Kennungen und Beschreibungen als Text behandelt, damit Power BI sie nicht unbeabsichtigt als Zahlen interpretiert.

## 3. Ausgabe und Upload

Die Datei wird lokal als `dim_lagerraum.csv` mit UTF-8-BOM und `sep=";"` gespeichert. Im Zielordner werden alle Dateien mit demselben Namen gesucht und gelöscht; danach wird eine neue Datei hochgeladen. Die Quelldatei wird laut Skript nicht verändert. Die temporäre Datei wird nach dem Upload gelöscht.

## 4. Prüfpunkte

- Ein fehlender `lagerraum_key` wird zu `0`. Prüfen, ob dies zulässig ist; bei einem Dimension-Key ist ein eindeutiger, gültiger Schlüssel besonders wichtig.
- `astype(str)` wandelt numerische Attribute außer dem Key ebenfalls in Text um. Das ist bewusst im Code so umgesetzt, kann aber spätere numerische Analysen auf diesen Attributen verhindern.
- Leere Strings werden nicht ausdrücklich mit `strip()` bereinigt; nur Spaltennamen werden getrimmt.
- Der Code löscht alle gleichnamigen Dateien im Output-Ordner vor dem Upload.
- IDs sind Platzhalter; `Credentials.YOUR_ID_HERE(...)` muss korrigiert werden.
- Die Dateiauswahl über `tkinter` erfordert eine Desktop-Umgebung.
