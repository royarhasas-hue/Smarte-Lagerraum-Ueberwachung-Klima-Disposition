# Python-ETL-Dokumentation: `Dim_produktgruppe_berinigt.py`

**Dimension:** `dim_produktgruppe`  
**Ausgabedatei:** `dim_produktgruppe.csv`

## 1. Zweck

Das Skript exportiert die Produktgruppen-Dimension aus Google Sheets, normalisiert Spaltennamen und konvertiert Schlüssel-, Toleranz-, Temperatur- und Feuchtegrenzwerte sowie Textattribute in passende Datentypen.

## 2. Spaltenänderungen

### 2.1 Spaltennamen

`df.columns.str.strip().str.lower()` entfernt äußere Leerzeichen und wandelt Spaltennamen in Kleinbuchstaben um.

### 2.2 Integer-Spalten

| Spalte | Transformation |
|---|---|
| `produktgruppe_key` | numerisch → ungültig/fehlend `0` → `int` |
| `toleranz_temp_c` | gleiche Verarbeitung |
| `toleranz_feuchte_pct` | gleiche Verarbeitung |

Implementiert mit `pd.to_numeric(errors="coerce").fillna(0).astype(int)`.

### 2.3 Float-Spalten

| Spalte | Transformation |
|---|---|
| `temp_min_c` | in String umwandeln, Komma durch Punkt ersetzen, numerisch konvertieren |
| `temp_max_c` | gleiche Verarbeitung |
| `feuchte_min_pct` | gleiche Verarbeitung |
| `feuchte_max_pct` | gleiche Verarbeitung |

Ungültige Werte werden `NaN`.

### 2.4 Textspalten

| Spalte | Transformation |
|---|---|
| `produktgruppe_name` | String; `"nan"` → leerer Text |
| `quelle` | gleiche Verarbeitung |

Nicht aufgeführte Quellspalten bleiben grundsätzlich erhalten, sofern sie nicht durch die obigen Verarbeitungsschritte verändert werden.

## 3. Ausgabe und Drive-Verhalten

Die Datei wird als `dim_produktgruppe.csv` lokal mit `index=False`, UTF-8-BOM und `sep=";"` gespeichert. Im Zielordner werden alle gleichnamigen Dateien gelöscht; danach wird die bereinigte Datei neu hochgeladen. Die Quelldatei bleibt laut Skript unberührt. Die temporäre Datei wird anschließend gelöscht, sofern möglich.

## 4. Fachliche und technische Prüfpunkte

- Fehlende oder ungültige Schlüssel- und Toleranzwerte werden zu `0`. Besonders bei Toleranzgrenzen kann `0` eine echte fachliche Aussage darstellen und sollte nicht automatisch als Ersatz für „unbekannt“ verwendet werden.
- Bei Float-Spalten wird die Komma-Punkt-Ersetzung durchgeführt. Tausendertrennzeichen oder andere länderspezifische Schreibweisen werden nicht gesondert behandelt.
- `astype(str)` kann fehlende Werte in `"nan"` umwandeln; dieser Text wird danach durch `""` ersetzt.
- Das Skript löscht gleichnamige Dateien im Zielordner, bevor die neue Version hochgeladen wird.
- IDs und temporärer Dateiname enthalten im bereitgestellten Code Platzhalter.
- `Credentials.YOUR_ID_HERE(...)` ist kein regulärer Credentials-Aufruf und muss korrigiert werden.
