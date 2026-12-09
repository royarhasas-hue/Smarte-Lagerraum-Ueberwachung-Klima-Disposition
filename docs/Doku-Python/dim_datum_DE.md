# Python-ETL-Dokumentation: `Dim_Datum_berinigt.py`

**Dimension:** `dim_datum`  
**Ausgabedatei:** `dim_datum.csv`

## 1. Zweck und Ablauf

Das Skript exportiert die Datumsdimension aus Google Sheets, normalisiert die Spaltennamen, konvertiert Datum, numerische Kalenderattribute, Wochenendkennzeichen und Textattribute und lädt das Ergebnis als Semikolon-CSV in den Google-Drive-Ordner `output`.

## 2. Spaltenbereinigung im Detail

### 2.1 Spaltennamen

Alle Spaltennamen werden mit `str.strip().str.lower()` bereinigt: äußere Leerzeichen werden entfernt und Namen in Kleinbuchstaben umgewandelt.

### 2.2 Datumsschlüssel

| Spalte | Änderung |
|---|---|
| `datum_key` | Mit `pd.to_datetime(errors="coerce")` in Datum/Zeit interpretiert; danach als Text im Format `YYYY-MM-DD` gespeichert |

Ungültige Datumswerte werden zunächst `NaT` und beim `strftime` zu fehlenden Werten. Das Skript entfernt diese Zeilen nicht ausdrücklich.

### 2.3 Ganzzahlige Kalenderattribute

| Spalte | Änderung |
|---|---|
| `jahr` | numerisch konvertiert; ungültig/fehlend → `0`; anschließend `int` |
| `monat_nr` | gleiche Verarbeitung |
| `tag` | gleiche Verarbeitung |
| `kalenderwoche` | gleiche Verarbeitung |
| `wochentag_nr` | gleiche Verarbeitung |

### 2.4 Wochenendkennzeichen

`ist_wochenende` wird in String umgewandelt, mit `upper()` großgeschrieben und mit `"TRUE"` verglichen. Das Ergebnis ist ein boolescher Wert:
- `"TRUE"` → `True`
- alle anderen Werte, einschließlich `"FALSE"`, leerer Werte und anderer Schreibweisen → `False`

### 2.5 Textattribute

| Spalte | Änderung |
|---|---|
| `monat_name` | String; `"nan"` wird zu leerem Text |
| `wochentag_name` | gleiche Verarbeitung |
| `jahreszeit` | gleiche Verarbeitung |

## 3. Spalten-Lifecycle und Ausgabe

Es werden keine neuen fachlichen Spalten erzeugt und keine Spalten umbenannt, abgesehen von der Normalisierung der Spaltennamen. Die genannten Spalten werden nur typisiert bzw. formatiert; weitere Quellspalten bleiben grundsätzlich erhalten.

Die lokale Datei heißt `dim_datum.csv`, wird mit `index=False`, UTF-8-BOM und `sep=";"` gespeichert. Vor dem Upload löscht das Skript alle gleichnamigen Dateien im Zielordner und lädt anschließend eine neue Version hoch. Die Quelldatei bleibt laut Ablauf unverändert.

## 4. Prüfpunkte

- `datum_key` wird als Zeichenkette `YYYY-MM-DD` exportiert, nicht als natives Python-Datumobjekt.
- Fehlende Kalenderzahlen werden zu `0`; dies kann fehlende Werte mit einem scheinbar gültigen Zahlenwert vermischen.
- Jeder Wert von `ist_wochenende`, der nicht exakt nach Großschreibung `"TRUE"` ergibt, wird `False`. Unbekannte oder fehlende Eingaben sind damit nicht von einem bestätigten Werktag/Wochenende unterscheidbar.
- `errors="coerce"` bei Datum entfernt ungültige Werte nicht; es wandelt sie in fehlende Werte um.
- Die Datei-/Ordner-IDs sind Platzhalter. `Credentials.YOUR_ID_HERE(...)` muss durch den korrekten OAuth-Credentials-Aufruf ersetzt werden.
- Das Skript löscht gleichnamige Dateien im Output-Ordner vor dem Upload. Zielordner und Dateiname müssen geprüft werden.
