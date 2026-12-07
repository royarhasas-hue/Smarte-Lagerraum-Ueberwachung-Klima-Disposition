# Python-ETL-Dokumentation: `Dim_Wetter_bereinigt.py`

**Dimension / Wettertabelle:** `dim_wetter`  
**Ausgabedatei in Google Drive:** `dim_wetter.csv`  
**Lokale temporäre Datei:** `Fact_wetter.csv`

## 1. Zweck und Datenquelle

Das Skript liest Wetterdaten über eine Google-Sheets-CSV-Export-URL ein. Es bereinigt den Zeitstempel, konvertiert ausgewählte Wetterwerte in numerische Werte, entfernt ungültige Zeitstempel, sortiert die Daten und entfernt doppelte Zeitpunkte. Anschließend ergänzt es Datumsschlüssel, Stunden-Schlüssel und einen Sensorstatus.

## 2. Spaltenänderungen

| Spalte | Änderung |
|---|---|
| `zeitpunkt` | mit `pd.to_datetime(errors="coerce")` konvertiert; ungültige Zeitstempel werden entfernt; am Ende als Text `YYYY-MM-DD HH:MM:SS` formatiert |
| `aussentemperatur` | Komma durch Punkt ersetzt; numerisch konvertiert; ungültige Werte → `NaN` |
| `aussenfeuchte` | gleiche Verarbeitung |
| `luftdruck` | gleiche Verarbeitung |
| `Datum_Key` | neu erstellt: Datumsteil aus `zeitpunkt` via `.dt.date` |
| `Stunde_Key` | neu erstellt: Stunde des Tages via `.dt.hour` |
| `sensor_status` | neu erstellt: `Ausfall`, wenn `aussentemperatur` fehlt; sonst `OK` |

Weitere Quellspalten bleiben grundsätzlich erhalten.

## 3. Bereinigungsschritte

1. Download der CSV über die Google-Sheets-Export-URL.
2. `zeitpunkt` wird in datetime konvertiert.
3. Für `aussentemperatur`, `aussenfeuchte` und `luftdruck` wird die deutsche Dezimalkomma-Schreibweise durch einen Punkt ersetzt und anschließend `pd.to_numeric(errors="coerce")` angewendet.
4. Zeilen ohne gültigen Zeitstempel werden entfernt.
5. Die Tabelle wird nach `zeitpunkt` aufsteigend sortiert und der Index zurückgesetzt.
6. Doppelte Zeitstempel werden entfernt; `keep="first"` behält den ersten Datensatz nach der Sortierung.
7. `Datum_Key`, `Stunde_Key` und `sensor_status` werden ergänzt.
8. `zeitpunkt` wird in das Textformat `YYYY-MM-DD HH:MM:SS` umgewandelt.

## 4. Ausgabe und Upload

Der Export erfolgt lokal als `Fact_wetter.csv` mit `index=False`, UTF-8-BOM, `sep=";"` und `decimal="."`. Danach wird die Datei als `dim_wetter.csv` in den konfigurierten Google-Drive-Ordner hochgeladen. Das Skript löscht die lokale temporäre Datei nach erfolgreichem Upload.

**Wichtig:** Im Gegensatz zu mehreren anderen Dimensionsskripten sucht dieses Skript nicht nach alten gleichnamigen Dateien und löscht sie nicht. Es erstellt bei jedem Lauf eine neue Datei im Zielordner.

## 5. Prüfpunkte

- Duplikate werden ausschließlich anhand `zeitpunkt` erkannt. Mehrere Wetterstationen oder Standorte mit demselben Zeitpunkt würden dadurch auf einen Datensatz reduziert.
- `keep="first"` bedeutet, dass bei Duplikaten der erste Datensatz nach der Sortierung erhalten bleibt; es wird kein Mittelwert gebildet.
- `sensor_status` prüft nur `aussentemperatur`. Fehlende `aussenfeuchte` oder `luftdruck` führen nicht zu `Ausfall`.
- `zeitpunkt` wird am Ende als Text exportiert. Power BI sollte den Typ beim Import prüfen bzw. explizit als Datum/Uhrzeit interpretieren.
- Die Google-Sheets-ID und Zielordner-ID sind Platzhalter. Die Credentials-Ladezeile enthält ebenfalls einen Platzhalter und muss korrigiert werden.
- Die Tabelle wird direkt über eine URL geladen. Die Freigabe- und Zugriffseinstellungen des Google Sheets müssen entsprechend eingerichtet sein.
- OAuth-Tokens und vertrauliche IDs nicht öffentlich veröffentlichen.
