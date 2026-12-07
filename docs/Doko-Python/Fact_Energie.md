# Dokumentation – `Fact_Energie.csv`

## 1. Zweck des Skripts

Das Skript erzeugt aus einer bereits bereinigten Quelldatei eine Faktentabelle mit simuliertem Energieverbrauch und simulierten Energiekosten.

Ablauf:
1. Google-Drive-Anmeldung.
2. Quelldatei anhand ihrer Drive-ID herunterladen und als CSV einlesen.
3. Benötigte Spalten prüfen und Temperaturwerte numerisch konvertieren.
4. Verbrauch je Datenzeile anhand der Temperatur simulieren.
5. Kosten anhand eines festgelegten Strompreises berechnen.
6. `fact_energie` mit einem künstlichen Schlüssel erstellen.
7. CSV lokal speichern und in den Drive-Ordner `output` hochladen.

**Fachlicher Hinweis:** Das Skript berechnet keinen real gemessenen Stromverbrauch. Verbrauch und Kosten sind Simulationen auf Basis einer vereinfachten Temperaturregel.

## 2. Bibliotheken

| Bibliothek | Aufgabe |
|---|---|
| `pandas` (`pd`) | CSV einlesen, Daten umformen und Faktentabelle erstellen |
| `numpy` (`np`) | Importiert, im aktuellen Skript aber nicht verwendet |
| `os` | Pfade/Dateien prüfen und temporäre Datei löschen |
| `io` | `BytesIO` als Speicherpuffer für den Download |
| `tkinter` | Dateiauswahl für `credentials.json` |
| `Credentials` | Gespeicherte Google-Zugangsdaten laden |
| `InstalledAppFlow` | OAuth-Anmeldung durchführen |
| `build` | Google-Drive-Service erstellen |
| `MediaIoBaseDownload` | Quelldatei in den Speicher herunterladen |
| `MediaFileUpload` | Ergebnisdatei zu Drive hochladen |

## 3. Konfiguration

- `SCOPES`: Google-Drive-Berechtigung `https://www.googleapis.com/auth/drive`.
- `FILE_ID_CLEAN_DATA`: ID der bereinigten Quelldatei. Der Platzhalter `DEINE_VOLLSTÄNDIGE_ID_HIER_EINFÜGEN` muss vor dem Start durch die echte Datei-ID ersetzt werden.
- `FOLDER_ID_OUTPUT`: ID des Drive-Zielordners `output`.
- `FILE_NAME`: Name der hochzuladenden Datei, `Fact_Energie.csv`.
- `TEMP_FILE`: lokaler temporärer Dateiname, `temp_energie.csv`.

Die Datei-ID ist nicht der Dateiname, sondern die eindeutige ID des Drive-Objekts.

## 4. Anmeldung: `get_drive_service()`

Die Funktion öffnet einen Dateiauswahldialog für `credentials.json`. Wird keine Datei ausgewählt, gibt sie `None` zurück. Andernfalls sucht sie im gleichen Verzeichnis nach `token.json` und lädt daraus vorhandene Zugangsdaten.

Sind keine gültigen Zugangsdaten vorhanden, startet `InstalledAppFlow` den OAuth-Prozess über den Browser. Die neuen Zugangsdaten werden in `token.json` gespeichert. Anschließend erzeugt `build('drive', 'v3', credentials=creds)` das Drive-Service-Objekt.

**Warum?** Damit das Skript die Quelldatei lesen und die fertige CSV in Google Drive schreiben darf.

## 5. Quelldaten herunterladen und einlesen

```python
request = service.files().export_media(
    fileId=FILE_ID_CLEAN_DATA, mimeType='text/csv'
)
```

Die Quelldatei wird anhand ihrer ID als CSV exportiert. `io.BytesIO()` stellt einen Puffer im Arbeitsspeicher bereit. `MediaIoBaseDownload` lädt die Daten blockweise; die `while`-Schleife läuft bis zum Ende. `fh.seek(0)` setzt den Lesepunkt auf den Anfang.

```python
df = pd.read_csv(fh, encoding='utf-8-sig', sep=None, engine='python')
```

- `utf-8-sig`: liest UTF-8 und eine mögliche BOM-Markierung.
- `sep=None`: Pandas erkennt das Trennzeichen automatisch.
- `engine='python'`: ermöglicht diese automatische Trennzeichenerkennung.
- `df`: DataFrame mit den eingelesenen Daten.
- `len(df)`: gibt die Anzahl der geladenen Zeilen aus.

## 6. Prüfung der Spalten

```python
if 'temperatur_c' not in df.columns or 'lagerraeume' not in df.columns:
    raise ValueError(...)
```

Das Skript verlangt `temperatur_c` und `lagerraeume`. Fehlt mindestens eine Spalte, wird ein Fehler mit den tatsächlich vorhandenen Spaltennamen ausgelöst.

`temperatur_c` wird für die Verbrauchssimulation benötigt. `lagerraeume` wird später in die Faktentabelle übernommen. Zusätzlich wird `zeitpunkt` später benötigt, aber nicht an dieser Stelle geprüft. Fehlt `zeitpunkt`, tritt der Fehler erst beim Erstellen der Faktentabelle auf.

## 7. Temperaturwerte bereinigen und konvertieren

```python
df['temperatur_c'] = df['temperatur_c'].astype(str).str.replace(',', '.', regex=False)
df['temperatur_c'] = pd.to_numeric(df['temperatur_c'], errors='coerce')
```

1. `astype(str)` wandelt die Werte in Text um.
2. `str.replace(',', '.', regex=False)` ersetzt das Dezimalkomma durch einen Punkt, z. B. `18,5` → `18.5`.
3. `pd.to_numeric(..., errors='coerce')` wandelt gültige Werte in Zahlen um. Nicht interpretierbare Werte werden zu `NaN`.

**Warum?** Die folgenden Vergleiche (`> 20`, `< 10`) und Rechenoperationen benötigen numerische Werte. `errors='coerce'` verhindert, dass ungültige Textwerte die Konvertierung abbrechen.

## 8. Simulation des Energieverbrauchs und der Kosten

### 8.1 Strompreis

```python
STROMPREIS_PRO_KWH = 0.30
```

Der fest im Code eingetragene Simulationspreis beträgt **0,30 Euro pro kWh**. Er wird nicht live von einem Energieanbieter abgerufen.

### 8.2 Funktion `berechne_verbrauch(temp)`

```python
def berechne_verbrauch(temp):
    if pd.isna(temp):
        return 0.0
    if temp > 20:
        return 1.0 + (temp - 20) * 0.5
    elif temp < 10:
        return 1.0 + (10 - temp) * 0.6
    else:
        return 0.5
```

Die Funktion behandelt vier Fälle:

| Bedingung | Formel / Rückgabewert | Bedeutung |
|---|---|---|
| Temperatur fehlt (`NaN`) | `0.0` | Kein Verbrauch wird angesetzt |
| `temp > 20` | `1.0 + (temp - 20) * 0.5` | Verbrauch steigt oberhalb 20 °C |
| `temp < 10` | `1.0 + (10 - temp) * 0.6` | Verbrauch steigt unterhalb 10 °C |
| 10 °C bis einschließlich 20 °C | `0.5` | Konstanter Basiswert |

Beispiele:

| Temperatur | Rechenweg | `verbrauch_kwh` |
|---:|---|---:|
| fehlend | `NaN` | `0.0` |
| 8 °C | `1.0 + (10 - 8) * 0.6` | `2.2` |
| 10 °C | Basisbereich | `0.5` |
| 15 °C | Basisbereich | `0.5` |
| 20 °C | Basisbereich | `0.5` |
| 22 °C | `1.0 + (22 - 20) * 0.5` | `2.0` |
| 24 °C | `1.0 + (24 - 20) * 0.5` | `3.0` |

Die Werte `1.0`, `0.5`, `0.5` und `0.6` sind festgelegte Simulationsparameter. Sie stammen nicht aus einer Messung oder einem trainierten Modell.

### 8.3 Spalte `verbrauch_kwh`

```python
df['verbrauch_kwh'] = df['temperatur_c'].apply(berechne_verbrauch)
```

`apply()` wendet `berechne_verbrauch()` auf jeden Temperaturwert an. Das Ergebnis wird als neue Spalte `verbrauch_kwh` gespeichert. Jeder Quelldatensatz erhält damit einen simulierten Verbrauchswert.

### 8.4 Spalte `kosten_euro`

```python
df['kosten_euro'] = df['verbrauch_kwh'] * STROMPREIS_PRO_KWH
```

Formel:

\[
\text{kosten\_euro} = \text{verbrauch\_kwh} \times 0{,}30
\]

Beispiele:

| Verbrauch | Rechnung | Kosten |
|---:|---|---:|
| 0.5 kWh | `0.5 × 0.30` | 0.15 € |
| 2.0 kWh | `2.0 × 0.30` | 0.60 € |
| 2.2 kWh | `2.2 × 0.30` | 0.66 € |
| 3.0 kWh | `3.0 × 0.30` | 0.90 € |

Die Kosten werden für jede Zeile einzeln berechnet. Später addiert `.sum()` alle Zeilenwerte zur simulierten Gesamtsumme.

## 9. Faktentabelle erstellen

```python
fact_energie = df[['zeitpunkt', 'lagerraeume', 'verbrauch_kwh', 'kosten_euro']].copy()
```

Es werden genau vier Spalten ausgewählt:
- `zeitpunkt`: Zeitpunkt des Datensatzes.
- `lagerraeume`: zugehöriger Lagerraum.
- `verbrauch_kwh`: simulierter Verbrauch.
- `kosten_euro`: simulierte Kosten.

`.copy()` erstellt eine eigenständige Kopie der ausgewählten Daten.

### 9.1 Schlüssel `energie_key`

```python
fact_energie.insert(0, 'energie_key', range(1, 1 + len(fact_energie)))
```

`insert(0, ...)` fügt die Spalte an erster Stelle ein. `len(fact_energie)` liefert die Zeilenanzahl. `range(1, 1 + ...)` erzeugt fortlaufende Nummern ab 1.

Beispiel mit vier Zeilen:

| energie_key | zeitpunkt | lagerraeume | verbrauch_kwh | kosten_euro |
|---:|---|---|---:|---:|
| 1 | Zeitpunkt 1 | Raum A | 0.5 | 0.15 |
| 2 | Zeitpunkt 2 | Raum A | 2.0 | 0.60 |
| 3 | Zeitpunkt 3 | Raum B | 2.2 | 0.66 |
| 4 | Zeitpunkt 4 | Raum B | 3.0 | 0.90 |

Die Zeitpunkte und Räume sind nur Beispielwerte.

`energie_key` ist ein künstlicher, fortlaufender Zeilenschlüssel. Bei jedem Skriptlauf beginnt er wieder bei 1. Er ist deshalb nicht automatisch ein dauerhaft stabiler Schlüssel für denselben fachlichen Datensatz über mehrere Aktualisierungen hinweg.

**Wichtig:** Das Skript erzeugt keine Spalten `Datum_Key`, `Stunde_Key` oder `Lagerraum_Key`.

## 10. Lokale CSV-Datei und Summenausgabe

```python
fact_energie.to_csv(TEMP_FILE, index=False, encoding='utf-8-sig', sep=';')
```

Die Faktentabelle wird als `temp_energie.csv` gespeichert.

| Parameter | Bedeutung |
|---|---|
| `index=False` | Pandas-Zeilenindex nicht als zusätzliche Spalte speichern |
| `encoding='utf-8-sig'` | UTF-8 mit BOM; unterstützt die korrekte Darstellung von Umlauten, z. B. in Excel |
| `sep=';'` | Semikolon als Spaltentrennzeichen |

```python
fact_energie['kosten_euro'].sum()
```

`sum()` addiert alle Werte der Spalte `kosten_euro`. Ausgegeben wird die simulierte Gesamtsumme über alle Datensätze.

## 11. Upload nach Google Drive

### 11.1 Gleichnamige Dateien suchen

`files().list(...)` sucht im Ordner `output` nach nicht im Papierkorb liegenden Dateien mit dem Namen `Fact_Energie.csv`. Die Abfrage liefert deren IDs.

### 11.2 Vorhandene Dateien löschen

Die `for`-Schleife durchläuft alle Treffer und löscht sie anhand ihrer Datei-ID. So sollen mehrere gleichnamige Dateien im Zielordner vermieden werden.

### 11.3 Neue Datei hochladen

- `file_metadata` legt Dateiname und Zielordner fest.
- `MediaFileUpload` liest die lokale CSV für den Upload ein.
- `mimetype='text/csv'` kennzeichnet das Dateiformat.
- `resumable=True` aktiviert einen fortsetzbaren Upload.
- `files().create(...)` erstellt die neue Datei im Ordner `output`.

### 11.4 Temporäre Datei entfernen

Nach erfolgreichem Upload prüft `os.path.exists(TEMP_FILE)`, ob die lokale Datei existiert. Falls ja, löscht `os.remove(TEMP_FILE)` sie. Bei einem Upload-Fehler wird dieser Löschschritt nicht erreicht; die lokale Datei bleibt normalerweise zur Kontrolle erhalten.

## 12. Fehler und Voraussetzungen

- `credentials.json` muss im Dateiauswahldialog ausgewählt werden.
- Der Platzhalter für `FILE_ID_CLEAN_DATA` muss ersetzt werden.
- `temperatur_c` und `lagerraeume` müssen vorhanden sein.
- `zeitpunkt` wird ebenfalls benötigt, wird aber nicht vorab geprüft.
- Nicht numerische Temperaturwerte werden zu `NaN`; die Funktion setzt deren Verbrauch auf `0.0`.
- Bei einem Fehler im Download-/Berechnungsblock wird die Meldung ausgegeben und `exit()` aufgerufen.
- Bei einem Upload-Fehler wird eine separate Fehlermeldung ausgegeben.
- `export_media(..., mimeType='text/csv')` ist für Google Workspace-Dateien wie Google Sheets geeignet. Ist die Quelle eine gewöhnliche CSV-Datei in Drive, muss sie normalerweise mit einem Download-Aufruf statt `export_media` heruntergeladen werden.
- Wird keine `credentials.json` ausgewählt, gibt die Funktion `None` zurück und der Block `if service:` wird übersprungen.

## 13. Übersicht der endgültigen Spalten

| Spalte | Herkunft / Berechnung | Bedeutung |
|---|---|---|
| `energie_key` | Neu erzeugt, 1 bis Zeilenanzahl | Künstlicher fortlaufender Schlüssel |
| `zeitpunkt` | Aus Quelldatei übernommen | Zeitpunkt des Datensatzes |
| `lagerraeume` | Aus Quelldatei übernommen | Lagerraum |
| `verbrauch_kwh` | `berechne_verbrauch(temperatur_c)` | Temperaturbasierter simulierter Verbrauch |
| `kosten_euro` | `verbrauch_kwh × 0.30` | Simulierte Kosten bei 0,30 €/kWh |

`temperatur_c` wird zur Berechnung verwendet, aber nicht in die endgültige Faktentabelle übernommen.

## 14. Verwendung in Power BI

`Fact_Energie.csv` ist als Faktentabelle vorgesehen. Sie enthält Zeitpunkt und Lagerraum sowie die Kennzahlen `verbrauch_kwh` und `kosten_euro`.

Für ein Star Schema kann sie mit passenden Dimensionstabellen verbunden werden. Dieses Skript erzeugt jedoch keine Fremdschlüssel wie `Datum_Key`, `Stunde_Key` oder `Lagerraum_Key`. Falls diese Beziehungen benötigt werden, müssen die Schlüssel anhand der tatsächlichen Quelldaten ergänzt werden, z. B. in Python oder Power Query.

Da Verbrauch und Kosten simuliert sind, sollten sie in Power BI ausdrücklich als **simulierte/geschätzte Werte** und nicht als tatsächliche Strommessungen oder echte Rechnungsbeträge bezeichnet werden.
