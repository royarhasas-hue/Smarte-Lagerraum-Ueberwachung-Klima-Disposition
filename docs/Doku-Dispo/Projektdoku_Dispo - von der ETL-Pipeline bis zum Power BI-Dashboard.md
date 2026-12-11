# Projektdokumentation: Lagerklimamonitoring – Von der ETL-Pipeline bis zum Power BI Dashboard

## Phase 1: Automatisierte Datenbereinigung & Transformation (Python ETL)

* **Konsolidierung der Faktentabellen (Single Fact Table):** In den Rohdaten lagen die Sensormesswerte ursprünglich in getrennten Einzeldateien vor. Im Rahmen der ETL-Pipeline (`01_datenbereinigung_fuer_dispo.py`) (hier unter src/Python-Dispo/01_datenbereinigung_fuer_dispo.py zu finden) wurden Temperatur- und Luftfeuchtigkeitsmessungen über die gemeinsamen Schlüssel (`zeitpunkt` und `lagerraum_key`) zu einer einzigen zentralen Faktentabelle (`Fact_messwerte_final`) zusammengeführt.
  * *Vorteil:* Vermeidung redundanter Filterpfade und komplexer Tabellen-Joins im Bericht. Alle Kennzahlen (DAX-Measures) greifen eindeutig auf eine gemeinsame Datenbasis zu, was ein sauberes, performantes Star-Schema sicherstellt.
* **Skript-Ausführung (`01_datenbereinigung_fuer_dispo.py`):**
  * Einlesen der unbereinigten Rohdaten aus dem Eingangsverzeichnis und Überführung in ein standardisiertes Star-Schema-Zielformat (1 Faktentabelle + 6 Dimensionstabellen).
  * Vereinheitlichung der Datums- und Zeitformate auf ISO-Standard (`YYYY-MM-DD` bzw. `YYYY-MM-DD HH:MM:SS`) sowie Erzeugung der Fremdschlüssel (`datum_key`, `stunde_key`, `lagerraum_key`).
  * Standardisierung der Dezimaltrennzeichen (Umwandlung von Komma auf Punkt in den CSV-Quelldateien) für eine fehlerfreie Weiterverarbeitung.
  * Erhalt von `null`-Werten bei dokumentierten Sensorausfällen (`sensor_status = "Ausfall"`), um Verfälschungen bei späteren Durchschnitts- und Aggregationsberechnungen zu verhindern.
* **Ergebnis-Archivierung:** Export aller 7 bereinigten CSV-Tabellen (`Fact_messwerte_final`, `dim_datum`, `dim_zeit`, `dim_lagerraum`, `dim_produktgruppe`, `dim_wetter_final`, `dim_ampelstatus`) in das Verzeichnis `output_bereinigt`.

## Phase 2: Datenimport & Gebietsschema-Validierung in Power Query (Power BI)

* **Import der 7 bereinigten Tabellen:** Laden aller CSV-Dateien aus `output_bereinigt` in den Power Query-Editor.
* **Behebung des Gebietsschema-Konflikts bei Dezimalzahlen:**
  * Da Power BI standardmäßig mit deutschem Gebietsschema arbeitet, wurden englische Dezimalpunkte (z. B. `21.77` oder `0.9`) beim automatischen Typisieren zunächst als Ganzzahlen (`2177` bzw. `9`) fehlinterpretiert.
  * *Korrektur in `Fact_messwerte_final`:* Automatischen Schritt *Geänderter Typ* entfernt und die Spalten `temperatur_c` sowie `luftfeuchte_prozent` über *Typ ändern → Mit Gebietsschema... → Dezimalzahl / Englisch (USA)* korrigiert.
  * *Korrektur in `dim_wetter_final`:* Gleiche Gebietsschema-Anpassung (*Dezimalzahl / Englisch (USA)*) auf die Spalten `aussentemperatur` und `luftdruck` angewendet.
* **Lückenlose Einzelprüfung aller 7 Tabellen im Power Query-Editor (100 % gültige Werte, 0 % Fehler):**
  * `Fact_messwerte_final`: `zeitpunkt` (Datum/Uhrzeit), `datum_key` (Datum), `stunde_key` & `lagerraum_key` (Ganze Zahl), `lagerraeume` & `sensor_status` (Text), `temperatur_c` & `luftfeuchte_prozent` (Dezimalzahl; 194 erwartete `null`-Werte bei Sensorausfällen).
  * `dim_ampelstatus`: `ampel_key` & `sortierung` (Ganze Zahl), `ampel_status`, `farbe_hex` & `bedeutung` (Text) – alle 4 Status-Einträge eindeutig.
  * `dim_datum`: `datum_key` (Datum – 252 eindeutige Tage), `jahr`, `monat_nr`, `tag`, `kalenderwoche`, `wochentag_nr` (Ganze Zahl), `monat_name`, `wochentag_name`, `jahreszeit` (Text), `ist_wochenende` (Wahrheitswert/Text).
  * `dim_lagerraum`: `lagerraum_key` (Ganze Zahl – 4 eindeutige Lagerräume), `lagerraum_name`, `sensor_id_temperatur`, `sensor_id_luftfeuchte` (Text).
  * `dim_produktgruppe`: `produktgruppe_key` (Ganze Zahl – 6 eindeutige Gruppen), `produktgruppe_name` (Text), Schwellenwerte `temp_min_c`, `temp_max_c`, `feuchte_min_pct`, `feuchte_max_pct`, `toleranz_temp_c`, `toleranz_feuchte_pct` (Ganze Zahl).
  * `dim_wetter_final`: `zeitpunkt` (Datum/Uhrzeit), `datum_key` (Datum), `stunde_key` & `aussenfeuchte` (Ganze Zahl), `aussentemperatur` & `luftdruck` (Dezimalzahl).
  * `dim_zeit`: `stunde_key` & `schicht_nr` (Ganze Zahl – 24 eindeutige Stunden), `uhrzeit` (Uhrzeit), `schicht` (Text).

## Phase 3: Zwischenstand-Sicherung & Vorbereitung des Star-Schemas

* **Versionierung & Archivierung (Single Point of Truth):**
  * Übernahme der geprüften Abfragen in das Power-BI-Datenmodell (*Schließen & übernehmen*).
  * Speicherung des eingefrorenen Ausgangszustands vor der Modellierung als `01_Lagerverwaltung_Bereinigt_Vor_StarSchema.pbix` (lokal und als Cloud-Backup auf Google Drive).
  * Zusätzliche Ablage aller 7 Einzel-Tabellen als Google Sheets im Drive-Ordner `01_Cleane Tabellen vor Starschema` für die Projektdokumentation.
  * Anlegen der Arbeitsdatei `02_Lagerverwaltung_StarSchema.pbix` für den Aufbau des Datenmodells.
* **Bereinigung der automatischen Beziehungen in der Modellansicht:**
  * Prüfung der von Power BI automatisch erkannten Beziehungen (`dim_lagerraum[lagerraum_key]` → `Fact_messwerte_final[lagerraum_key]` und `dim_zeit[stunde_key]` → `Fact_messwerte_final[stunde_key]` jeweils als `1:*`).
  * Manuelle Löschung der unerwünschten Dimension-zu-Dimension-Querverbindung zwischen `dim_zeit` und `dim_wetter_final`, um mehrdeutige Filterpfade im Star-Schema zu vermeiden.

## Phase 4: Aufbau des Star-Schemas (Datenmodellierung)

* **Verknüpfung der Faktentabelle mit den Dimensionen (1:n-Beziehungen):**
  * Herstellung eindeutiger `1:*`-Beziehungen (Einzelfilterrichtung von Dimension zu Faktentabelle) über die definierten Primär- und Fremdschlüssel:
    * `dim_datum[datum_key]` → `Fact_messwerte_final[datum_key]`
    * `dim_zeit[stunde_key]` → `Fact_messwerte_final[stunde_key]`
    * `dim_lagerraum[lagerraum_key]` → `Fact_messwerte_final[lagerraum_key]`
    * `dim_wetter_final[zeitpunkt]` → `Fact_messwerte_final[zeitpunkt]`
* **Entkoppelte Parameter- & Status-Dimensionen (Disconnected Tables):**
  * `dim_produktgruppe` und `dim_ampelstatus` bleiben bewusst ohne direkte physische Beziehung zur Faktentabelle im Modell.
  * *Vorteil:* Eine Produktauswahl im Slicer filtert keine historischen Messwerte heraus, sondern steuert dynamisch die produktgruppenspezifischen Schwellenwerte (`temp_min_c`, `temp_max_c`, `feuchte_min_pct`, `feuchte_max_pct`, Toleranzen) über DAX-Measures.

## Phase 5: Entwicklung der DAX-Measures (`_Measures`)

* **Dedizierte Measure-Tabelle:** Anlage einer leeren Berechnungstabelle `_Measures` zur übersichtlichen Strukturierung aller Kennzahlen.
* **Basis-Kennzahlen & Sensorausfälle:**
  * `Ø Temperatur (°C) = AVERAGE(Fact_messwerte_final[temperatur_c])`
  * `Ø Luftfeuchte (%) = AVERAGE(Fact_messwerte_final[luftfeuchte_prozent])`
  * `Anzahl Ausfälle = CALCULATE(COUNTROWS(Fact_messwerte_final), Fact_messwerte_final[sensor_status] = "Ausfall")`
* **Dynamische Soll- & Toleranz-Measures (gesteuert durch `dim_produktgruppe`):**
  * `Soll Temp Min (°C)`, `Soll Temp Max (°C)`, `Toleranz Temp (°C)` über `SELECTEDVALUE(...)`
  * `Soll Feuchte Min (%)`, `Soll Feuchte Max (%)`, `Toleranz Feuchte (%)` über `SELECTEDVALUE(...)`
* **Dynamische Ampel-Logik & HEX-Farbsteuerung:**
  * `Ampel Status`: Vergleicht aktuelle Durchschnittswerte von Temperatur und Luftfeuchte gegen Soll- und Toleranzgrenzen der gewählten Produktgruppe und gibt `Gruen`, `Gelb` oder `Rot` zurück.
  * `Ampel Farbe HEX`: Verknüpft den berechneten `Ampel Status` über `LOOKUPVALUE(dim_ampelstatus[farbe_hex], dim_ampelstatus[ampel_status], [Ampel Status])` für die bedingte Formatierung in Tabellen und KPI-Karten.

## Phase 6: Visualisierung & UX-Design – Seite 1 (Dispositions-Übersicht)

* **Visuelles Design-System & Layout-Struktur:**
  * Dunkler Header-Balken (*Dispositions-Übersicht – Lagerraum-Eignung & Klimastatus*) mit weißer Typografie für maximale Kontraststärke.
  * Interaktive Filterleiste links oben für *Produktgruppe* (Einzelauswahl-Slicer) und *Zeitraum* (Datumsslicer *Zwischen*).
* **KPI-Karten (*Card (neu)*):**
  * Vier einheitlich gestaltete KPI-Karten (`Ø Temperatur (°C)`, `Ø Luftfeuchte (%)`, `Anzahl Ausfälle`, `Ampel Status`) mit abgerundeten Ecken, dezentem Schatten und farbcodierten Akzentleisten.
  * Dynamische Hintergrundfärbung der Karte `Ampel Status` mittels `fx`-Feldwert (`_Measures[Ampel Farbe HEX]`) und weißer Schrift.
* **Detailtabelle & Vergleichsdiagramm:**
  * *Lagerraum-Vergleichstabelle:* Zeigt pro Lagerraum (Lagerraum 1 bis Lagerraum 4) Ist-Werte, produktbezogene Soll-Grenzen, Sensorausfälle sowie den bedingt formatierten `Ampel Status`.
  * *Gruppiertes Säulendiagramm (Klimavergleich je Lagerraum):* Gegenüberstellung von `Ø Temperatur (°C)` (Korallenrot) und `Ø Luftfeuchte (%)` (Blau-Türkis) inklusive Datenbeschriftungen.
* **Qualitätssicherung & Finalisierung Seite 1:**
  * Validierung der dynamischen Feldwert-Bindung (`_Measures[Ampel Farbe HEX]`), sodass die Karte beim Wechsel der Produktgruppe (z. B. von *Elektronik und Bauteile* auf *Lebensmittel trocken*) synchron von Grün auf Gelb umschaltet.
  * Harmonische Flächenaufteilung über die gesamte Berichtsfläche sowie Etablierung des durchgängigen Farb- und Layout-Systems (Korallenrot für Temperatur, Blau-Türkis für Luftfeuchte, Warn-Orange für Ausfälle) als Vorlage für die folgenden Berichtsseiten.

## Phase 7: Visualisierung & Zeitreihenanalyse – Seite 2 (Zeitverlauf & Trends)

* **Konsistentes Design-System & Synchronisierte Filterleiste:**
  * Übernahme des dunklen Header-Balkens (Form/Rechteck, bearbeitet über *Form formatieren → Form → Formenart → Text*) mit dem Seitentitel *Zeitverlauf & Trends – Klimaverlauf & Sensorausfälle*.
  * Synchronisation der bestehenden Filter (*Produktgruppe*, *Zeitraum*) über alle Berichtsseiten hinweg sowie Ergänzung eines dritten Slicers für *Lagerraum* (`dim_lagerraum[lagerraum_name]`), um gezielt einzelne Räume oder den Gesamtbestand analysieren zu können.
* **Kontinuierliche Klimaverläufe je Lagerraum (Liniendiagramme):**
  * *Temperaturverlauf je Lagerraum:* Liniendiagramm über `dim_datum[datum_key]` (kontinuierliche Zeitachse von März bis November 2026) mit `_Measures[Ø Temperatur (°C)]` auf der Y-Achse und `dim_lagerraum[lagerraum_name]` als Legende. Zeigt den deutlichen saisonalen Temperaturanstieg im Hochsommer (Spitzenwerte Ende Juni/Juli/August bis knapp 30 °C) sowie das leicht erhöhte Temperaturniveau von Lagerraum 1 gegenüber den übrigen Räumen.
  * *Luftfeuchteverlauf je Lagerraum:* Direkt daneben platziertes Liniendiagramm mit identischer Zeitachse (`dim_datum[datum_key]`) und Raum-Farbcodierung für `_Measures[Ø Luftfeuchte (%)]` (Wertebereich ca. 30 % bis 60 %), wodurch Feuchtespitzen und Schwankungen im Jahresverlauf unmittelbar mit dem Temperaturverlauf korreliert werden können.
* **Monatliche Sensorausfälle je Lagerraum (Gestapeltes Balkendiagramm):**
  * Chronologische Sortierung der Monatsnamen (`dim_datum[monat_name]`) über die numerische Hilfsspalte `dim_datum[monat_nr]` (*Spaltentools → Nach Spalte sortieren*), sodass die zeitliche Abfolge (`Maerz`, `Mai`, `August`) korrekt dargestellt wird.
  * *Visual-Typ-Optimierung:* Bewusster Wechsel vom gestapelten Säulendiagramm zum gestapelten Balkendiagramm mit aktivierten Daten- und Gesamtbeschriftungen (*Bezeichnungen gesamt*). Dadurch bleiben selbst die geringen März-Werte (insgesamt 6 Ausfälle: je 2 in Lagerraum 2, 3 und 4; 0 Ausfälle in Lagerraum 1) sowie die Schwerpunkte im Mai (96 Ausfälle, je 24 pro Raum) und August (92 Ausfälle, je 23 pro Raum) glasklar ablesbar.

## Phase 8: Ursachen- & Risikoanalyse – Seite 3 (Ursachen- & Risikoanalyse)

* **Layout & Filter-Integration:** Übernahme des synchronisierten Kopfbereichs (*Produktgruppe*, *Zeitraum*, *Lagerraum*) mit dem Seitentitel *Ursachen- & Risikoanalyse – Wettereinfluss & Schichtmuster*.
* **DAX-Erweiterung für bidirektionale Wetter-Korrelation:**
  * Da `dim_wetter_final` im Star-Schema über `zeitpunkt` an `Fact_messwerte_final` angebunden ist und `dim_datum` nur direkt auf die Faktentabelle filtert, wurde das dedizierte Measure `Ø Außentemperatur (°C)` entwickelt:

```dax
Ø Außentemperatur (°C) = 
CALCULATE(
    AVERAGE(dim_wetter_final[aussentemperatur]),
    CROSSFILTER(Fact_messwerte_final[zeitpunkt], dim_wetter_final[zeitpunkt], BOTH)
)
