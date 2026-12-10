# Lagerklimamonitoring – End-to-End BI-Lösung (Python ETL & Power BI)

## Datenfluss & ETL-Pipeline (Lagerverwaltung)

Die Datenverarbeitung erfolgt mehrstufig von den unbereinigten Sensor-Rohdaten bis zum fertigen Power BI Management-Dashboard:

1. **Datenquelle & Rohdaten (`input unbereinigt/`):**
   - Getrennte Rohdateien für Temperatur- und Luftfeuchtigkeitsmessungen der vier Lagerräume sowie externe Wetterdaten und Stammdaten.
2. **Automatisierte Bereinigung & Modellierung (`01_datenbereinigung_starschema.py`):**
   - Konsolidierung der Temperatur- und Luftfeuchtigkeitsmessungen in einer zentralen Faktentabelle (`Fact_messwerte_final`).
   - Standardisierung aller Datums- und Zeitstempel auf ISO-Format (`YYYY-MM-DD` / `YYYY-MM-DD HH:MM:SS`) sowie Generierung der Fremdschlüssel (`datum_key`, `stunde_key`, `lagerraum_key`).
   - Vereinheitlichung der Dezimaltrennzeichen auf Punkt-Notation und gezielter Erhalt von `null`-Werten bei dokumentierten Sensorausfällen (`sensor_status = "Ausfall"`).
   - Export der 7 bereinigten CSV-Tabellen nach `output_bereinigt/`.
3. **Power Query Import & Typisierung (Power BI):**
   - Import der 7 CSV-Dateien mit expliziter Gebietsschema-Anpassung (*Englisch (USA)*) für Dezimalzahlen (`temperatur_c`, `luftfeuchte_prozent`, `aussentemperatur`, `luftdruck`).
   - Validierung aller Spaltentypen (100 % gültige Datensätze, 0 % Importfehler).
4. **Datenmodellierung (`02_Lagerverwaltung_StarSchema.pbix`):**
   - Aufbau eines Star-Schemas mit `Fact_messwerte_final` im Zentrum und 1:n-Beziehungen zu `dim_lagerraum`, `dim_datum`, `dim_zeit` und `dim_wetter_final`.
   - Integration von `dim_produktgruppe` und `dim_ampelstatus` als unverbundene Parametertabellen (Disconnected Tables) für dynamische Schwellenwert- und Ampel-Berechnungen per DAX.
5. **DAX-Kennzahlen & Logik (`_Measures`):**
   - Entwicklung dynamischer Soll- und Toleranz-Measures (`SELECTEDVALUE`) sowie einer automatischen Ampel-Bewertung (`Gruen`, `Gelb`, `Rot`) inklusive HEX-Farbsteuerung (`LOOKUPVALUE`).
   - Implementierung einer bidirektionalen Wetter-Korrelation (`Ø Außentemperatur (°C)`) mittels `CROSSFILTER` über `zeitpunkt`.
6. **Management-Dashboard (`03_Lagerverwaltung_Dashboard_Final.pbix`):**
   - **Seite 1 – Dispositions-Übersicht:** KPI-Karten mit dynamischer Ampel-Farbsteuerung, Lagerraum-Vergleichstabelle und Klimavergleich (`Ø Temperatur` vs. `Ø Luftfeuchte`).
   - **Seite 2 – Zeitverlauf & Trends:** Kontinuierliche Temperatur- und Luftfeuchteverläufe je Lagerraum sowie monatliche Sensorausfälle (gestapeltes Balkendiagramm).
   - **Seite 3 – Ursachen- & Risikoanalyse:** Korrelation zwischen Innen- und Außentemperatur sowie Musteranalyse der 194 Sensorausfälle nach Schicht und Wochentag.

---

## Zentrale Erkenntnisse & Handlungsempfehlungen
* **Klimaeinfluss:** Die Innentemperatur folgt den Außentemperaturen saisonal (Anstieg im Hochsommer auf Ø 24,2–24,6 °C bei Spitzen bis knapp 30 °C). Sensible Warengruppen (*Lebensmittel trocken*) sollten im Sommer bevorzugt in den kühleren Lagerräumen 2–4 eingelagert werden.
* **Ursache der 194 Sensorausfälle:** Die gleichmäßige Verteilung über alle Schichten (*Früh*: 66, *Nacht*: 64, *Spät*: 64) schließt Bedienfehler aus. Die ausgeprägte Konzentration an Wochenenden (*Samstag*: 100, *Freitag*: 48, *Sonntag*: 40, *Mittwoch*: 6) über alle vier Räume gleichzeitig weist auf zentrale IT-/Netzwerk-Wartungen hin.