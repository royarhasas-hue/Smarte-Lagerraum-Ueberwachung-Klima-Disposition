# Smarte Lagerraum-Überwachung & Klima-Disposition

**IoT-basiertes Projekt zur Überwachung des Lagerraumklimas mit Power BI und explorativer Datenanalyse (EDA) sowie datenbasierten Empfehlungen zur Unterstützung von Lüftungs- und Heizungsentscheidungen.**

**Projektstatus:** In Entwicklung

---

## 1. Projektübersicht

Das Projekt **Smarte Lagerraum-Überwachung & Klima-Disposition** entwickelt eine analytische Lösung zur Überwachung der klimatischen Bedingungen in vier Lagerräumen (R01–R04).

Dazu werden Temperatur- und Luftfeuchtigkeitsdaten von IoT-Sensoren mit externen Wetterdaten und den produktspezifischen Lageranforderungen kombiniert.

Die Daten werden mit **Python** aufbereitet und analysiert, anschließend in **Power BI** in einem Datenmodell organisiert und über interaktive Dashboards dargestellt. Die Ergebnisse helfen dabei, geeignete Lagerräume für Produkte zu identifizieren, klimatische Veränderungen zu beobachten und datenbasierte Hinweise für Lüftungs- und Heizungsentscheidungen bereitzustellen.

Das Projekt verbindet **Data Engineering**, **Data Analytics**, **Data Modeling** und **Business Intelligence** in einer praktischen Anwendung.

## 2. Projektziele

- Temperatur und relative Luftfeuchtigkeit in vier Lagerräumen analysieren.
- Gemessene Werte mit den vorgegebenen Grenzwerten der einzelnen Produkte vergleichen.
- Die Eignung jedes Lagerraums für unterschiedliche Produkte bewerten.
- Den Innen- und Außentaupunkt mithilfe der Magnus-Formel berechnen.
- Wetterdaten und klimatische Bedingungen analysieren, um Lüftungs- und Heizungsentscheidungen zu unterstützen.
- Kennzahlen, Entwicklungen und Hinweise in interaktiven Power-BI-Dashboards darstellen.
- Einen transparenten Überblick über die Datenbasis und den abgedeckten Zeitraum schaffen.

## 3. Verwendete Daten

Das Projekt basiert auf stündlichen Messwerten der **Home-Assistant**-Sensoren aus vier Lagerräumen sowie ergänzenden externen Wetterdaten und Produktinformationen.

| Merkmal | Datenumfang |
|:---|:---|
| Lagerräume | 4 (R01–R04) |
| Stündliche Home-Assistant-Messwerte | 47.796 |
| Analysezeitraum | 18.03.2026–24.11.2026 |
| Mit Python korrigierte Datumswerte | 4.969 |
| Erkannte Stunden mit Sensorausfällen | 194 |
| Bereinigte Faktentabelle gemäß Projektstand | 24.092 Zeilen × 7 Spalten |

Die Datenaufbereitung umfasst die Vereinheitlichung der Datums- und Zeitformate, die Strukturierung der Messwerte und die Kennzeichnung der Sensorverfügbarkeit. Dadurch entsteht eine einheitliche Grundlage für Zeitreihenanalysen und Dashboards.

## 4. Verwendete Technologien

| Technologie | Einsatzbereich |
|:---|:---|
| Home Assistant | Erfassung der IoT-Sensordaten |
| Python, pandas, NumPy und re | Datenbereinigung, Transformation und Berechnungen |
| DBeaver | Verbindung zur Datenbank und Datenprüfung |
| n8n | Datenintegration und Workflow-Organisation |
| Excel und Power Query | Datenaufbereitung und Validierung |
| Power BI und DAX | Datenmodell, Kennzahlen und Dashboards |
| Git und GitHub | Versionsverwaltung und Projektdokumentation |
| Jira | Aufgaben- und Sprintplanung |
| PowerPoint | Präsentation des Projekts und seiner Ergebnisse |

## 5. Datenmodell in Power BI

Das Power-BI-Datenmodell verbindet Produktinformationen, Lagerraumdaten, interne Messwerte, aggregierte Raumwerte und externe Wetterdaten. Die Tabellen wurden entsprechend ihrer analytischen Funktion strukturiert.

### Dimensionstabellen (Dimension Tables)

| Tabellenname | Beschreibung |
|:---|:---|
| `Dim_Lagerraum` | Stammdaten der vier Lagerräume, einschließlich `Raum_ID` und `lagername`. |
| `Dim_Produkte` | Produktinformationen, Kategorie, Messgröße, Einheit und produktspezifische Merkmale. |
| `Dim_Datum` | Kalenderinformationen für zeitbezogene Analysen. |
| `Dim_Zeitpunkt (2)` | Zuordnung der Messungen zu den jeweiligen Zeitpunkten. |

### Fakten- und Datentabellen (Fact & Data Tables)

| Tabellenname | Beschreibung |
|:---|:---|
| `messwerte_bereinigt` | Bereinigte Sensormesswerte, z. B. Datum, Lagerraum, Temperatur, Luftfeuchtigkeit, Stunde und Sensorstatus. |
| `Fact_Raum_Mittelwerte` | Durchschnittswerte der Messungen nach Lagerraum und Messgröße. |
| `Fact_Produkt_Raum` | Verknüpfung von Produkten und Lagerräumen einschließlich Eignung sowie minimaler und maximaler Grenzwerte. |
| `dim_wetter` | Externe Wetterdaten, darunter Temperatur, Luftfeuchtigkeit und Luftdruck. |

Dieses Modell ermöglicht Analysen nach Produkt, Lagerraum und Zeit. Dadurch lassen sich die Lageranforderungen der Produkte mit den gemessenen Bedingungen in den Lagerräumen vergleichen sowie tägliche, monatliche und schichtbezogene Entwicklungen untersuchen.

## 6. Analytischer Workflow

### Schritt 1: IoT-Datenerfassung und Aufbereitung

Die stündlichen Messwerte werden über Home Assistant für die vier Lagerräume erfasst. Anschließend werden Datums- und Zeitformate mit Python vereinheitlicht, Messwerte strukturiert und die Sensorverfügbarkeit nachvollziehbar gekennzeichnet.

### Schritt 2: Produktanforderungen festlegen

Für jedes Produkt werden die Messgröße, die Einheit und die zulässigen Grenzwerte festgelegt. Die Felder `soll_min` und `soll_max` beschreiben den erforderlichen Wertebereich für die jeweilige Messgröße.

### Schritt 3: Eignung der Lagerräume bewerten

Die tatsächlichen Messwerte werden für jedes Produkt, jeden Lagerraum und jede Messgröße mit den jeweiligen Grenzwerten verglichen:

- **Ja:** Der Messwert liegt innerhalb des geforderten Bereichs.
- **Nein:** Der Messwert liegt außerhalb des geforderten Bereichs.
- **Unbekannt:** Ein Messwert oder ein gültiger Grenzwert für die Bewertung fehlt.

Das Gesamtergebnis berücksichtigt alle für das Produkt erforderlichen Messgrößen. So lässt sich feststellen, welche Lagerräume die Lagerbedingungen erfüllen.

### Schritt 4: Innen- und Außentaupunkt berechnen

Der Taupunkt wird für jeden Lagerraum anhand der Temperatur und der relativen Luftfeuchtigkeit berechnet. Dieselbe Formel wird auf die Außenwerte aus den Wetterdaten angewendet.

### Schritt 5: Hinweise für Lüftung und Heizung ableiten

Die Innen- und Außenbedingungen werden gemeinsam betrachtet, um Lüftungs- und Heizungsentscheidungen zu unterstützen. In den Vergleich fließen Temperatur, relative und absolute Luftfeuchtigkeit, Taupunkt und Produktanforderungen ein.

### Schritt 6: Ergebnisse visualisieren

Kennzahlen, zeitliche Entwicklungen, Vergleiche zwischen den Lagerräumen und Produktbewertungen werden in interaktiven Power-BI-Berichten dargestellt.

## 7. Taupunktberechnung – Magnus-Formel

Im Projekt wird die gebräuchliche Magnus-Näherungsformel über Wasser mit den folgenden Konstanten verwendet:

- `a = 17.62`
- `b = 243.12`

**Hinweis zur Herkunft der Konstanten:** Es handelt sich um empirische Konstanten der verwendeten Magnus-Näherung. Sie wurden nicht aus den Sensormesswerten des Projekts berechnet. Die konkrete Literaturquelle der verwendeten Formel sollte in der finalen Projektdokumentation ergänzt werden.

Zunächst wird die Hilfsgröße berechnet:

```text
γ(T, RH) = ln(RH / 100) + (a × T) / (b + T)
```

Anschließend wird der Taupunkt berechnet:

```text
Td = (b × γ) / (a − γ)
```

**Bedeutung der Variablen:**

- `T`: Temperatur in Grad Celsius.
- `RH`: Relative Luftfeuchtigkeit in Prozent.
- `Td`: Taupunkttemperatur.

### Python-Beispiel

```python
import math

def taupunkt(temp_c: float, relative_feuchte: float) -> float:
    if not 0 < relative_feuchte <= 100:
        raise ValueError("Die relative Luftfeuchtigkeit muss zwischen 0 und 100 Prozent liegen.")

    a = 17.62
    b = 243.12
    gamma = math.log(relative_feuchte / 100) + (a * temp_c) / (b + temp_c)
    return (b * gamma) / (a - gamma)

taupunkt_innen = taupunkt(18.0, 65.0)
taupunkt_aussen = taupunkt(12.0, 80.0)

print(f"Taupunkt der Innenluft: {taupunkt_innen:.2f} °C")
print(f"Außen-Taupunkt: {taupunkt_aussen:.2f} °C")
```

### Excel-Beispiel

Wenn Zelle `A2` die Temperatur und Zelle `B2` die relative Luftfeuchtigkeit in Prozent enthält, kann in einer deutschen Excel-Umgebung folgende Formel verwendet werden:

```excel
=243,12*(LN(B2/100)+(17,62*A2)/(243,12+A2))/(17,62-(LN(B2/100)+(17,62*A2)/(243,12+A2)))
```

### DAX-Beispiel in Power BI

Das folgende Beispiel dient zur Veranschaulichung. Die Namen der Measures müssen an die tatsächlichen Namen im Power-BI-Datenmodell angepasst werden:

```dax
Taupunkt Innen (°C) =
VAR T = [Raumtemperatur]
VAR RH = [Raumfeuchte]
VAR A = 17.62
VAR B = 243.12
VAR Gamma = LN(RH / 100) + DIVIDE(A * T, B + T)
RETURN
    IF(
        RH > 0 && RH <= 100,
        DIVIDE(B * Gamma, A - Gamma),
        BLANK()
    )
```

Für den Außentaupunkt wird dieselbe Formel mit der Außentemperatur und der relative Außenluftfeuchtigkeit verwendet.

## 8. Bewertung der Produkteignung für einen Lagerraum

Die grundlegende Bewertung basiert auf den minimalen und maximalen Grenzwerten:

```text
Wenn soll_min ≤ Messwert ≤ soll_max  →  Ja
Wenn die Bedingung nicht erfüllt ist →  Nein
Wenn Messwert oder Grenzwerte fehlen →  Unbekannt
```

### Python-Beispiel

```python
def pruefe_eignung(wert, soll_min, soll_max):
    if wert is None or soll_min is None or soll_max is None:
        return "Unbekannt"

    return "Ja" if soll_min <= wert <= soll_max else "Nein"
```

### DAX-Beispiel

Das folgende Beispiel dient zur Veranschaulichung. Die Namen der Measures und Spalten müssen mit dem tatsächlichen Datenmodell übereinstimmen:

```dax
Eignung Messwert =
VAR Wert = [Aktueller Messwert]
VAR MinWert = SELECTEDVALUE(Fact_Produkt_Raum[soll_min])
VAR MaxWert = SELECTEDVALUE(Fact_Produkt_Raum[soll_max])
RETURN
    SWITCH(
        TRUE(),
        ISBLANK(Wert) || ISBLANK(MinWert) || ISBLANK(MaxWert), "Unbekannt",
        Wert >= MinWert && Wert <= MaxWert, "Ja",
        "Nein"
    )
```

Die Bewertung erfolgt im jeweiligen Filterkontext von Produkt, Lagerraum und Messgröße.

## 9. Lüftung, Heizung und Schutz vor Kondensation

Der Vergleich der Taupunkte liefert zusätzliche Informationen zur Bewertung des Raumklimas.

```text
ΔTd = Td,innen − Td,außen
```

- Ein niedrigerer Außen- als Innentaupunkt kann darauf hindeuten, dass Außenluft zur Abfuhr von Feuchtigkeit genutzt werden kann.
- Ein höherer Außentaupunkt kann darauf hindeuten, dass beim Lüften zusätzliche Feuchtigkeit eingebracht wird.
- Für eine genauere Lüftungsentscheidung wird zusätzlich die **absolute Luftfeuchtigkeit** oder das Feuchteverhältnis der Innen- und Außenluft verglichen.

Kondensation kann entstehen, wenn die Oberflächentemperatur unter der Taupunkttemperatur der umgebenden Luft liegt:

```text
Oberflächentemperatur ≤ Taupunkt der Innenluft
```

Deshalb kombiniert die Analyse Raumtemperatur, Luftfeuchtigkeit und Taupunkt sowie – sofern verfügbar – die Oberflächentemperatur. Die Ergebnisse dienen als Hinweise zur Unterstützung besserer Entscheidungen im Lagerbetrieb.

## 10. Power-BI-Dashboard

Das Dashboard ist in drei Analysebereiche gegliedert:

### 1. Dispositions-Übersicht

- Klimastatus der vier Lagerräume.
- Eignung der Produkte für die Lagerräume und Vergleich der Ist-Werte mit den Soll-Werten.
- Kennzahlen zu kritischen Messwerten.
- Hinweise zu Lüftung und Heizung.

### 2. Explorative Datenanalyse (EDA)

- Zeitliche Entwicklung von Temperatur und Luftfeuchtigkeit.
- Vergleich des Innenklimas mit den Außenwetterbedingungen.
- Analyse nach Tageszeit und Schicht: Früh, Spät und Nacht.
- Erkennung wiederkehrender Muster und Veränderungen.

### 3. Datenqualität und Sensor-Monitoring

- Sensorverfügbarkeit und Abdeckung der Messwerte.
- Zeitliche Verteilung der Daten.
- Darstellung der erfassten Stunden mit Sensorausfällen.
- Kennzahlen zum Umfang und zur Qualität der Daten.

## 11. Projektteam

| Angela | Alex | Royar |
|:---|:---|:---|

## 12. Projektorganisation und Meilensteine

Das Team arbeitet mit einer Sprintstruktur und gemeinsamer Aufgabenverwaltung. Die folgenden Phasen sind in der Projektpräsentation vorgesehen:

| Phase | Zeitraum | Hauptaufgaben |
|:---|:---|:---|
| Sprint 1 | 23.11–27.11.2026 | Projektvorbereitung, Datenbereinigung mit Python und Import der Daten in Power BI. |
| Sprint 2 | 30.11–04.12.2026 | Datenmodell, Integration der Wetterdaten, Taupunktberechnung und DAX-Kennzahlen. |
| Sprint 3 | 07.12–11.12.2026 | Aufbau des Dashboards, explorative Datenanalyse und Team-Review. |
| Sprint 4 | 14.12–17.12.2026 | Dokumentation, GitHub und Abschlusspräsentation. |

**Geplanter Projektabschluss:** 17.12.2026.

## 13. Praktischer Mehrwert des Projekts

Das Projekt schafft eine zentrale visuelle und analytische Grundlage, um die Lagerverwaltung anhand der klimatischen Bedingungen zu unterstützen. Es verbindet Sensordaten, Wetterinformationen und Produktanforderungen und macht die Zusammenhänge zwischen Raumklima, Lagerbedingungen und Produkteignung nachvollziehbar.

Die wichtigsten Vorteile sind:

- Datenbasierter Vergleich der vier Lagerräume.
- Transparente Bewertung der Lageranforderungen einzelner Produkte.
- Frühzeitiges Erkennen klimatischer Abweichungen.
- Unterstützung bei der Bewertung von Lüftungs- und Heizungsbedingungen.
- Transparente Darstellung der Datenqualität und zeitlichen Entwicklungen.

## 14. Projektinformationen

**Repository:** `Smarte-Lagerraum-Ueberwachung-Klima-Disposition`

**Technologien:** IoT · Python · Data Analytics · Power BI · DAX · EDA · Data Modeling · GitHub

---

