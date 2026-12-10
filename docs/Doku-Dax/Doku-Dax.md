# DAX Measures – Smarte Lagerraum-Überwachung & Klima-Disposition

## Projektbeschreibung
Diese Dokumentation beschreibt die in Power BI erstellten DAX-Measures für die Klimaüberwachung und die Analyse des Energieverbrauchs und der Energiekosten in Lagerräumen.

Die Measures sind in zwei fachliche Gruppen gegliedert:
- **Klima- und physikalische Kennzahlen:** Temperatur, relative und absolute Feuchte, Taupunkt, Kondensationsrisiko und Lüftungsempfehlungen.
- **Energie-KPIs:** Verbrauch, Kosten, Kostenverteilung, zeitliche Vergleiche und Kennzahlen je Lagerraum.

## Verwendung
1. Die Tabellen- und Spaltennamen im DAX-Code müssen exakt mit dem Datenmodell übereinstimmen.
2. Die Measures werden in Power BI über **Modellierung → Neues Measure** angelegt.
3. Die Ergebnisse reagieren auf den Filterkontext, zum Beispiel Lagerraum, Datum oder Stunde.
4. Prozent-Measures sollten im Modell als **Prozent** formatiert werden; Kosten-Measures als **Euro** und Verbrauchswerte als **kWh**.

## Datenmodell und Voraussetzungen
- `Fact_messwerte_bereinigt` enthält die bereinigten Sensorwerte, unter anderem `temperatur_c` und `luftfeuchte_prozent`.
- `dim_wetter` enthält Wetterwerte wie `aussentemperatur` und `aussenfeuchte`.
- `Fact_Energie` enthält `kosten_euro`, `verbrauch_kwh`, `lagerraeume` und `stunde_key`.
- `dim_lagerraum`, `dim_datum` und `dim_zeit` liefern Dimensionen für Filter und Gruppierungen.
- Für Zeitintelligenzfunktionen wie `DATEADD` und `TOTALYTD` sollte `dim_datum` eine vollständige, eindeutige Datumstabelle sein und in Power BI als Datumstabelle markiert werden.
- Die Beziehungen und Schlüssel zwischen den Fakt- und Dimensionstabellen müssen fachlich korrekt eingerichtet sein.

## 1. Klima- und physikalische Measures (12)
## Klima- und physikalische Measures

### 1. `Absolute_Feuchte_Aussen`

**Zweck:** Berechnet die absolute Außenluftfeuchte in g/m³ aus Außentemperatur und relativer Außenluftfeuchte. Der Wert hilft zu beurteilen, ob Lüften tatsächlich Feuchtigkeit aus dem Lagerraum abführen kann.

**DAX:**

```DAX
Absolute_Feuchte_Aussen =
VAR T = [Temp_Aussen]
VAR RH = AVERAGE('dim_wetter'[aussenfeuchte])
RETURN
    IF(
        ISBLANK(T) || ISBLANK(RH),
        BLANK(),
        216.7 * (RH / 100) * 6.112
            * EXP((17.62 * T) / (243.12 + T))
            / (273.15 + T)
    )
```

### 2. `Absolute_Feuchte_Innen`

**Zweck:** Berechnet die absolute Feuchte der Innenluft anhand der gemessenen Temperatur und relativen Luftfeuchte. Sie ist die Vergleichsgröße zur Außenluftfeuchte.

**DAX:**

```DAX
Absolute_Feuchte_Innen =
VAR T = [Temp_Innen]
VAR RH = AVERAGE('Fact_messwerte_bereinigt'[luftfeuchte_prozent])
RETURN
    IF(
        ISBLANK(T) || ISBLANK(RH),
        BLANK(),
        216.7 * (RH / 100) * 6.112
            * EXP((17.62 * T) / (243.12 + T))
            / (273.15 + T)
    )
```

### 3. `Fenster_Status`

**Zweck:** Leitet aus Feuchte- und Temperaturdifferenz eine vereinfachte Fensterempfehlung ab. Das Measure dient als verständlicher Statusindikator im Dashboard.

**DAX:**

```DAX
Fenster_Status =
VAR Delta_Feuchte = [Feuchte_Delta]
VAR Delta_Temp = [Temp_Delta]
RETURN
    IF(
        Delta_Feuchte > 0 && Delta_Temp > 0,
        "Fenster schließen (Gefahr von Schimmel)",
        IF(
            Delta_Feuchte < 0 && Delta_Temp > 0,
            "Fenster öffnen (Abkühlen & Trocknen)",
            "Fenster können geschlossen bleiben"
        )
    )
```

### 4. `Feuchte_Delta`

**Zweck:** Zeigt die Differenz zwischen absoluter Innen- und Außenluftfeuchte. Ein positiver Wert bedeutet, dass die Innenluft mehr Wasserdampf enthält als die Außenluft.

**DAX:**

```DAX
Feuchte_Delta =
    [Absolute_Feuchte_Innen] - [Absolute_Feuchte_Aussen]
```

### 5. `Klima_Status`

**Zweck:** Ordnet Temperatur und relative Luftfeuchte in drei definierte Bereiche ein: optimal, beobachten und Optimierung nötig. Die Grenzwerte sind Projektregeln und keine universellen Normwerte.

**DAX:**

```DAX
Klima_Status =
VAR T = [Temp_Innen]
VAR RH = AVERAGE('Fact_messwerte_bereinigt'[luftfeuchte_prozent])
RETURN
    IF(
        T > 26 || T < 15 || RH > 65 || RH < 20,
        "🔴 Optimierung nötig (Rot)",
        IF(
            T > 24 || T < 17 || RH > 55 || RH < 25,
            "🟡 Beobachten (Gelb)",
            "🟢 Optimal (Grün)"
        )
    )
```

### 6. `Lueftungs_Empfehlung`

**Zweck:** Vergleicht Innen- und Außenbedingungen und gibt eine regelbasierte Empfehlung für Free Cooling, Heizkosteneinsparung oder das Schließen der Fenster. Die Empfehlung ist eine Entscheidungshilfe und ersetzt keine automatische Gebäudesteuerung.

**DAX:**

```DAX
Lueftungs_Empfehlung =
VAR T_In = [Temp_Innen]
VAR T_Out = [Temp_Aussen]
VAR F_In = [Absolute_Feuchte_Innen]
VAR F_Out = [Absolute_Feuchte_Aussen]
RETURN
    IF(
        ISBLANK(T_Out) || ISBLANK(T_In),
        "Keine Daten",
        IF(
            T_In > 22 && T_Out < T_In - 2 && F_Out < F_In,
            "🟢 FREE COOLING: Fenster auf, Kühlung aus!",
            IF(
                T_In < 17 && T_Out > T_In + 2 && F_Out < F_In,
                "🟢 HEIZEN SPAREN: Fenster auf, Heizung aus!",
                IF(
                    F_Out > F_In && T_In < 20,
                    "🔴 GEFAHR: Fenster zu! (Außenluft zu feucht)",
                    IF(
                        T_In > 25 && T_Out > 25,
                        "🔵 KÜHLUNG AN: Fenster zu! (Außen zu warm)",
                        "⚪ Alles im grünen Bereich"
                    )
                )
            )
        )
    )
```

### 7. `Risiko_Kondensation`

**Zweck:** Bewertet den Abstand zwischen Innenraumtemperatur und Innenraumtaupunkt. Ein kleiner Abstand weist auf ein erhöhtes Kondensationsrisiko an kalten Oberflächen hin.

**DAX:**

```DAX
Risiko_Kondensation =
VAR Delta = [Temp_Innen] - [Taupunkt_Innen]
RETURN
    IF(
        Delta < 2,
        "🚨 Kritisch (Gefahr)",
        IF(Delta < 4, "⚠️ Warnung", "🟩 Sicher")
    )
```

### 8. `Taupunkt_Aussen`

**Zweck:** Berechnet die Außentaupunkttemperatur aus Außentemperatur und relativer Außenluftfeuchte. Der Taupunkt beschreibt die Temperatur, bei der Luft bei gleichbleibendem Druck gesättigt wäre.

**DAX:**

```DAX
Taupunkt_Aussen =
VAR T = [Temp_Aussen]
VAR RH = AVERAGE('dim_wetter'[aussenfeuchte])
VAR a = 17.27
VAR b = 237.7
VAR alpha = ((a * T) / (b + T)) + LN(RH / 100)
RETURN
    IF(
        ISBLANK(T) || ISBLANK(RH) || RH <= 0,
        BLANK(),
        (b * alpha) / (a - alpha)
    )
```

### 9. `Taupunkt_Innen`

**Zweck:** Berechnet den Taupunkt der Innenluft. Er wird unter anderem für die Einschätzung des Kondensationsrisikos verwendet.

**DAX:**

```DAX
Taupunkt_Innen =
VAR T = [Temp_Innen]
VAR RH = AVERAGE('Fact_messwerte_bereinigt'[luftfeuchte_prozent])
VAR a = 17.27
VAR b = 237.7
VAR alpha = ((a * T) / (b + T)) + LN(RH / 100)
RETURN
    IF(
        ISBLANK(T) || ISBLANK(RH) || RH <= 0,
        BLANK(),
        (b * alpha) / (a - alpha)
    )
```

### 10. `Temp_Aussen`

**Zweck:** Liefert die durchschnittliche Außentemperatur im aktuellen Filterkontext aus der Wetterdimension.

**DAX:**

```DAX
Temp_Aussen =
    AVERAGE('dim_wetter'[aussentemperatur])
```

### 11. `Temp_Delta`

**Zweck:** Berechnet die Differenz zwischen Innen- und Außentemperatur. Ein positiver Wert bedeutet, dass es innen wärmer ist als außen.

**DAX:**

```DAX
Temp_Delta =
    [Temp_Innen] - [Temp_Aussen]
```

### 12. `Temp_Innen`

**Zweck:** Liefert die durchschnittliche gemessene Innentemperatur im aktuellen Filterkontext.

**DAX:**

```DAX
Temp_Innen =
    AVERAGE('Fact_messwerte_bereinigt'[temperatur_c])
```

## 2. Energie- und Kosten-KPIs (14)
## Energie- und Kosten-KPIs

### 13. `% Anteil an Gesamtkosten`

**Zweck:** Zeigt, welchen prozentualen Anteil die Kosten des ausgewählten Lagerraums an den Kosten aller Lagerräume haben. ALL entfernt dabei den Filter auf den Lagernamen.

**DAX:**

```DAX
% Anteil an Gesamtkosten =
DIVIDE(
    [Gesamtkosten(€)],
    CALCULATE(
        [Gesamtkosten(€)],
        ALL('dim_lagerraum'[lagerraeume])
    ),
    0
)
```

### 14. `Gesamtkosten(€)`

**Zweck:** Addiert alle Energiekosten aus der Energiefaktentabelle. Dies ist die zentrale finanzielle Kennzahl für Kostenvergleiche.

**DAX:**

```DAX
Gesamtkosten(€) =
    SUM('Fact_Energie'[kosten_euro])
```

### 15. `Gesamtverbraucht(kwh)`

**Zweck:** Summiert den Energieverbrauch im aktuellen Filterkontext, zum Beispiel für einen Lagerraum oder einen Zeitraum.

**DAX:**

```DAX
Gesamtverbraucht(kwh) =
    SUM('Fact_Energie'[verbrauch_kwh])
```

### 16. `Kosten Abweichung zum Ø`

**Zweck:** Vergleicht die Kosten des aktuell ausgewählten Lagerraums mit dem durchschnittlichen Kostenwert aller Lagerräume. Positive Werte liegen über, negative Werte unter dem Durchschnitt.

**DAX:**

```DAX
Kosten Abweichung zum Ø =
VAR AktuellerRaum = [Gesamtkosten(€)]
VAR Durchschnitt =
    AVERAGEX(
        ALL('dim_lagerraum'[lagerraeume]),
        [Gesamtkosten(€)]
    )
RETURN
    AktuellerRaum - Durchschnitt
```

### 17. `Kosten für Heizung (€)`

**Zweck:** Summiert Energiekosten für Stunden, in denen die gemessene Lagertemperatur unter 15 °C lag. TREATAS überträgt die Kombination aus Lagerraum und Stunden-Schlüssel auf Fact_Energie.

**DAX:**

```DAX
Kosten für Heizung (€) =
CALCULATE(
    SUM('Fact_Energie'[kosten_euro]),
    FILTER(
        'Fact_messwerte_bereinigt',
        'Fact_messwerte_bereinigt'[temperatur_c] < 15
    ),
    TREATAS(
        SUMMARIZE(
            'Fact_messwerte_bereinigt',
            'Fact_messwerte_bereinigt'[lagerraeume],
            'Fact_messwerte_bereinigt'[Stunde_Key]
        ),
        'Fact_Energie'[lagerraeume],
        'Fact_Energie'[stunde_key]
    )
)
```

### 18. `Kosten für Kühlung (€)`

**Zweck:** Summiert Energiekosten für Stunden, in denen die gemessene Temperatur über 24 °C lag. Die Zuordnung erfolgt wie beim Heizkosten-Measure über Lagerraum und Stunde.

**DAX:**

```DAX
Kosten für Kühlung (€) =
CALCULATE(
    SUM('Fact_Energie'[kosten_euro]),
    FILTER(
        'Fact_messwerte_bereinigt',
        'Fact_messwerte_bereinigt'[temperatur_c] > 24
    ),
    TREATAS(
        SUMMARIZE(
            'Fact_messwerte_bereinigt',
            'Fact_messwerte_bereinigt'[lagerraeume],
            'Fact_messwerte_bereinigt'[Stunde_Key]
        ),
        'Fact_Energie'[lagerraeume],
        'Fact_Energie'[stunde_key]
    )
)
```

### 19. `Kosten pro Stunde`

**Zweck:** Teilt die Gesamtkosten durch die Anzahl unterschiedlicher Stunden-Schlüssel in Fact_Energie. Das Ergebnis ist ein Durchschnitt pro unterschiedlichem Schlüssel im aktuellen Filterkontext.

**DAX:**

```DAX
Kosten pro Stunde =
DIVIDE(
    [Gesamtkosten(€)],
    DISTINCTCOUNT('Fact_Energie'[stunde_key])
)
```

### 20. `Kosten Vormonat(€)`

**Zweck:** Ermittelt die Kosten für den vorherigen Monat anhand der Datumstabelle. Für korrekte Zeitintelligenz sollte dim_datum eine lückenlose Datumstabelle sein und als Datumstabelle markiert werden.

**DAX:**

```DAX
Kosten Vormonat(€) =
CALCULATE(
    [Gesamtkosten(€)],
    DATEADD('dim_datum'[datum_key], -1, MONTH)
)
```

### 21. `Kosten YTD (€)`

**Zweck:** Addiert die Kosten vom Jahresanfang bis zum aktuell ausgewählten Datum. Benötigt eine korrekt konfigurierte Datumstabelle.

**DAX:**

```DAX
Kosten YTD (€) =
TOTALYTD(
    [Gesamtkosten(€)],
    'dim_datum'[datum_key]
)
```

### 22. `Kostenänderung (%)`

**Zweck:** Berechnet die prozentuale Veränderung gegenüber dem Vormonat. Positive Werte bedeuten höhere, negative Werte niedrigere Kosten als im Vormonat.

**DAX:**

```DAX
Kostenänderung (%) =
VAR Aktuell = [Gesamtkosten(€)]
VAR Vorher = [Kosten Vormonat(€)]
RETURN
    DIVIDE(Aktuell - Vorher, Vorher, 0)
```

### 23. `Max Kosten pro Raum (€)`

**Zweck:** Ermittelt den höchsten Kostenwert unter den im aktuellen Kontext sichtbaren Lagerräumen.

**DAX:**

```DAX
Max Kosten pro Raum (€) =
MAXX(
    VALUES('dim_lagerraum'[lagerraeume]),
    [Gesamtkosten(€)]
)
```

### 24. `Max Stündlicher Verbrauch`

**Zweck:** Ermittelt den höchsten Verbrauchswert über alle unterschiedlichen Stunden-Schlüssel im aktuellen Kontext. Der Stunden-Schlüssel sollte eindeutig genug sein, um die gewünschte Stunde abzubilden.

**DAX:**

```DAX
Max Stündlicher Verbrauch =
MAXX(
    VALUES('dim_zeit'[stunde_key]),
    [Gesamtverbraucht(kwh)]
)
```

### 25. `Max Tageskosten (€)`

**Zweck:** Ermittelt den höchsten Tageskostenwert innerhalb des aktuellen Filterkontexts.

**DAX:**

```DAX
Max Tageskosten (€) =
MAXX(
    VALUES('dim_datum'[datum_key]),
    [Gesamtkosten(€)]
)
```

### 26. `Tageskosten(€)`

**Zweck:** Berechnet den Durchschnitt der Tageskosten über die im aktuellen Kontext enthaltenen Datumsschlüssel. Trotz des Namens ist dies ein Durchschnitt und nicht die Summe der Tageskosten.

**DAX:**

```DAX
Tageskosten(€) =
AVERAGEX(
    VALUES('dim_datum'[datum_key]),
    [Gesamtkosten(€)]
)
```

## Fachliche Hinweise und Grenzen

### Absolute Feuchte
Die Berechnung verwendet eine Magnus-Näherung für den Sättigungsdampfdruck. Die resultierende absolute Feuchte wird üblicherweise in g/m³ interpretiert. Temperatur in °C und relative Feuchte in Prozent müssen korrekt vorliegen.

### Taupunkt
Die Taupunktformel setzt eine relative Feuchte größer als 0 % voraus. Werte außerhalb des physikalisch sinnvollen Bereichs von 0 bis 100 % sollten bereits bei der Datenbereinigung geprüft werden.

### Lüftungs- und Fensterempfehlungen
`Fenster_Status` und `Lueftungs_Empfehlung` bilden projektdefinierte Regeln ab. Sie berücksichtigen nicht alle realen Einflussgrößen wie Oberflächentemperatur, Außenluftqualität, Regen, Wind, Belegung oder konkrete Gebäudetechnik. Sie sind deshalb als Dashboard-Hinweise und nicht als automatische Steuerung zu verstehen.

### Kondensationsrisiko
`Risiko_Kondensation` verwendet die Differenz zwischen Innenlufttemperatur und Innenraumtaupunkt. Für eine belastbare Bewertung an Wänden oder Produkten wäre zusätzlich die tatsächliche Oberflächentemperatur erforderlich.

### Heiz- und Kühlkosten
Die Measures `Kosten für Heizung (€)` und `Kosten für Kühlung (€)` ordnen Energiekosten anhand von Temperaturbedingungen zu. Sie beweisen nicht, dass die jeweilige Energie ausschließlich durch Heizen oder Kühlen verursacht wurde. Die Zuordnung hängt außerdem davon ab, dass Lagerraum- und Stunden-Schlüssel zwischen den Faktentabellen übereinstimmen.

### Stunden- und Tageskennzahlen
`Kosten pro Stunde` und `Max Stündlicher Verbrauch` verwenden unterschiedliche Stunden-Schlüssel. Wenn `stunde_key` nur die Uhrzeit (0–23) und nicht Datum plus Stunde enthält, werden gleiche Uhrzeiten verschiedener Tage zusammengefasst. Für eindeutige Zeitpunkte empfiehlt sich ein zusammengesetzter Schlüssel aus Datum und Stunde oder ein eindeutiger Zeitstempel.

### Bezeichnung Tageskosten
`Tageskosten(€)` berechnet mit `AVERAGEX` den durchschnittlichen Tageswert im aktuellen Kontext. Der Name ist daher als durchschnittliche Tageskosten zu verstehen.

## Qualitätsprüfung vor Veröffentlichung
- Prüfen, ob alle Tabellen- und Spaltennamen im Datenmodell exakt übereinstimmen.
- Beziehungen zwischen `Fact_Energie`, `Fact_messwerte_bereinigt` und den Dimensionstabellen testen.
- Prüfen, ob die Datumstabelle lückenlos ist und als Datumstabelle markiert wurde.
- Measures mit einzelnen Lagerräumen, mehreren Monaten und unterschiedlichen Zeitfiltern testen.
- Bei fehlenden oder ungültigen Sensorwerten kontrollieren, ob `BLANK()` statt irreführender Werte angezeigt wird.
- Schwellenwerte (15 °C, 17 °C, 20 °C, 22 °C, 24 °C, 25 °C, 26 °C sowie die Feuchtegrenzen) fachlich an die gelagerten Produkte und betrieblichen Anforderungen anpassen.

## Hinweis zur Version
Diese Dokumentation beschreibt die bereitgestellte Fassung der DAX-Measures. Vor der produktiven Nutzung sollten Formeln mit den tatsächlichen Beziehungen, Datentypen und Schlüsseldefinitionen des Power-BI-Modells validiert werden.
