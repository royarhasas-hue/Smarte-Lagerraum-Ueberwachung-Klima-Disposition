# Python-ETL-Dokumentation: `Dim_Ampelstatus_berinigt.py`

**Dimension:** `dim_ampelstatus`  
**Ausgabedatei:** `dim_ampelstatus.csv`  
**Zweck:** Bereinigung der Ampelstatus-Dimension für Power BI.

## 1. Ablauf

Das Skript authentifiziert sich bei Google Drive, exportiert eine Google-Sheets-Datei als CSV, lädt sie mit Pandas, standardisiert die Spaltennamen, konvertiert Schlüssel- und Sortierspalten und lädt die bereinigte CSV in den konfigurierten `output`-Ordner.

## 2. Spaltenänderungen

### 2.1 Spaltennamen

Auf alle Spalten wird `str.strip().str.lower()` angewendet:
- führende und nachgestellte Leerzeichen werden entfernt;
- alle Buchstaben werden kleingeschrieben.

### 2.2 Ganzzahlspalten

| Spalte nach Normalisierung | Transformation |
|---|---|
| `ampel_key` | `pd.to_numeric(errors="coerce")`, fehlende/ungültige Werte → `0`, anschließend `int` |
| `sortierung` | gleiche Verarbeitung |

### 2.3 Textspalten

| Spalte | Transformation |
|---|---|
| `ampel_status` | zu String konvertiert; Text `"nan"` wird zu `""` |
| `farbe_hex` | gleiche Verarbeitung |
| `bedeutung` | gleiche Verarbeitung |

Die drei Textspalten werden nur verarbeitet, wenn sie in der Tabelle vorhanden sind. Andere Spalten bleiben nach der Spaltennamen-Normalisierung unverändert.

## 3. Ausgabe

Die CSV wird als `temp_ampel.csv` lokal gespeichert, mit `index=False`, UTF-8-BOM und `sep=";"`. Anschließend wird sie als `dim_ampelstatus.csv` in den Zielordner hochgeladen. Die temporäre Datei wird nach erfolgreichem Upload gelöscht, sofern das Löschen gelingt.

## 4. Technische Hinweise und offene Punkte

- Das Skript erstellt bei jedem Lauf eine neue Datei; eine Suche oder Löschung alter gleichnamiger Dateien ist in diesem Skript nicht implementiert.
- `fillna(0)` setzt ungültige oder fehlende Schlüssel-/Sortierwerte auf null. Prüfen, ob `0` als gültiger Ersatzwert fachlich erlaubt ist.
- `astype(str)` kann fehlende Werte zunächst in `"nan"` verwandeln; dieser konkrete Text wird danach durch `""` ersetzt.
- Die Spalten `ampel_key`, `sortierung`, `ampel_status`, `farbe_hex` und `bedeutung` werden direkt angesprochen bzw. erwartet. Fehlen die beiden numerischen Spalten, schlägt die Verarbeitung fehl.
- Im bereitgestellten Quelltext sind Datei-/Ordner-IDs Platzhalter. Der Ausdruck `Credentials.YOUR_ID_HERE(...)` ist kein regulärer Credentials-Ladevorgang und muss vor Ausführung ersetzt werden.
- `tkinter` öffnet einen Dateiauswahldialog für `credentials.json`; das Skript benötigt daher eine grafische Desktop-Umgebung.
- OAuth-Zugangsdaten niemals in GitHub veröffentlichen.
