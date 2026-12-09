# Python-ETL-Dokumentation: `CSV_Cleaning.py`

**Bereich:** Faktentabelle `Fact_messwerte_bereinigt`  
**Ausgabedatei:** `Bereinigte_Daten_Final.csv`  
**Quelle:** `Fact_Lagerraum_Messwerte.csv` in Google Drive

## 1. Zweck

Das Skript lädt stündliche bzw. zeitgestempelte Lagerraum-Messungen aus Google Drive, bereinigt Zeitstempel und Messwerte, wandelt das Datenformat von Long nach Wide um und erzeugt ein vollständiges Zeitraster je Lagerraum. Fehlende Messungen werden als `Ausfall` gekennzeichnet.

## 2. Eingabespalten

| Eingabespalte | Verwendung |
|---|---|
| `zeitpunkt` | Messzeitpunkt; wird in `datetime` konvertiert |
| `lagerraeume` | Lagerraumzuordnung und Teil des Pivot-Schlüssels |
| `messgroesse` | Messart, die zur Spaltenbildung verwendet wird |
| `mittelwert` | Ursprünglicher Messwert; wird numerisch interpretiert |

Das Skript prüft, ob alle vier Pflichtspalten vorhanden sind. Fehlt eine, wird ein `ValueError` ausgelöst.

## 3. Bereinigung und Transformation – Schritt für Schritt

### 3.1 Messwerte reparieren

Die Funktion `repariere_wert()` entfernt äußere Leerzeichen und versucht, den Wert in `float` umzuwandeln. Zusätzlich erkennt sie Texte im Muster `Zahl.Monatskürzel`, zum Beispiel `1.Jan`, und verwendet `monate_map`, um deutsche Monatskürzel auf Monatsnummern abzubilden.

Beispiel gemäß Code: `1.Jan` wird zu `1.01`. Nicht konvertierbare Werte werden zu `NaN`.

Anschließend wird aus `mittelwert` die Hilfsspalte `wert_bereinigt` erzeugt.

**Fachlicher Prüfpunkt:** Die Interpretation von `1.Jan` als Dezimalwert `1.01` ist nicht automatisch fachlich korrekt. Diese Sonderregel muss anhand der Originaldaten bestätigt werden.

### 3.2 Zeitstempel bereinigen

`zeitpunkt` wird mit dem Format `%d.%m.%Y %H:%M` in `datetime` konvertiert. Mit `errors="coerce"` werden ungültige Einträge zu `NaT`. Danach entfernt `dropna()` Zeilen ohne gültigen Zeitstempel oder ohne `lagerraeume`.

### 3.3 Long-Format in Wide-Format umwandeln

`pivot_table()` gruppiert nach `zeitpunkt` und `lagerraeume`. Die Werte aus `messgroesse` werden zu eigenen Spalten. Bei mehreren Messungen derselben Kombination wird der Mittelwert (`aggfunc="mean"`) verwendet.

| Wert in `messgroesse` | Ausgabespalte |
|---|---|
| `Temperatur` | `temperatur_c` |
| `Luftfeuchte` | `luftfeuchte_prozent` |

Fehlt eine der beiden Messarten vollständig, wird die zugehörige Spalte mit `NaN` ergänzt.

### 3.4 Vollständiges Stundenraster erzeugen

Zwischen dem frühesten und spätesten gültigen Zeitstempel wird mit `pd.date_range(..., freq="h")` eine Stundenfolge erstellt. Diese wird mit allen vorkommenden Lageräumen kombiniert (`MultiIndex.from_product`). Ein Left Join ergänzt anschließend die vorhandenen Messwerte.

Dadurch existiert für jede Stunde und jeden Lagerraum eine Zeile. Nicht vorhandene Messungen bleiben `NaN`; es werden keine Messwerte erfunden.

### 3.5 Status und Zeit-Schlüssel ergänzen

| Spalte | Status | Umsetzung |
|---|---|---|
| `sensor_status` | Neu erstellt | `Ausfall`, wenn Temperatur **oder** Luftfeuchte `NaN` ist; sonst `OK` |
| `Datum_Key` | Neu erstellt | Datumsteil von `zeitpunkt` über `.dt.date` |
| `Stunde_Key` | Neu erstellt | Stunde des Tages über `.dt.hour` |

## 4. Spalten-Lifecycle

| Spalte | Änderung |
|---|---|
| `zeitpunkt` | Eingabe; zu `datetime` konvertiert; bleibt im Ergebnis erhalten |
| `lagerraeume` | Eingabe; Zeilen mit fehlendem Wert werden entfernt; bleibt erhalten |
| `messgroesse` | Eingabe zur Pivot-Spaltenbildung; nicht als eigene Spalte im Endergebnis |
| `mittelwert` | Eingabewert; wird zur Hilfsspalte `wert_bereinigt` konvertiert; nicht als eigene Spalte im Endergebnis |
| `wert_bereinigt` | Intermediäre Hilfsspalte vor Pivot; nicht im finalen `df_clean` |
| `Temperatur` | Pivot-Wert; umbenannt zu `temperatur_c` |
| `Luftfeuchte` | Pivot-Wert; umbenannt zu `luftfeuchte_prozent` |
| `temperatur_c` | Neu durch Pivot; fehlende Messungen bleiben `NaN` |
| `luftfeuchte_prozent` | Neu durch Pivot; fehlende Messungen bleiben `NaN` |
| `sensor_status` | Neu erstellt |
| `Datum_Key` | Neu erstellt |
| `Stunde_Key` | Neu erstellt |

**Erwartete Endstruktur laut Code:** `zeitpunkt`, `lagerraeume`, `temperatur_c`, `luftfeuchte_prozent`, `sensor_status`, `Datum_Key`, `Stunde_Key`.

## 5. Ausgabe und Google Drive

Die Datei wird lokal als `Bereinigte_Daten_Final.csv` mit UTF-8-BOM gespeichert. `sep` und `decimal` werden beim Export nicht angegeben; Pandas verwendet daher standardmäßig Komma als Spaltentrenner und Punkt als Dezimaltrennzeichen.

Im Zielordner wird nach gleichnamigen Dateien gesucht:
- Existiert mindestens eine Datei, wird die erste aktualisiert.
- Weitere gleichnamige Dateien werden gelöscht.
- Existiert keine Datei, wird eine neue angelegt.
- Bei Upload-Fehlern bleibt die lokale Datei laut Code erhalten.

## 6. Bibliotheken

`pandas`, `numpy`, `re`, `os`, `sys`, Google Drive API Client, Google OAuth.

## 7. Datenqualitäts- und Sicherheitsprüfpunkte

- `Ausfall` bedeutet im Skript, dass mindestens einer der beiden Messwerte fehlt; es ist kein unabhängiger Nachweis eines Hardwaredefekts.
- `date_range(freq="h")` beginnt exakt beim frühesten Zeitstempel. Wenn dieser nicht auf einer vollen Stunde liegt, liegt auch das Raster entsprechend versetzt.
- `sorted()` setzt vergleichbare Lagerraumwerte voraus.
- `dropna()` entfernt echte Nullwerte, aber keine leeren Zeichenfolgen.
- Die Sonderbehandlung `1.Jan` → `1.01` muss fachlich bestätigt werden.
- Im bereitgestellten Quelltext stehen Platzhalter wie `YOUR_ID_HERE`; außerdem sind einzelne API-/OAuth-Ausdrücke als Platzhalter bzw. nicht ausführbare Stellen vorhanden. Vor dem produktiven Lauf müssen diese korrigiert werden.
- OAuth-Dateien und Tokens dürfen nicht in ein öffentliches GitHub-Repository gelangen.
