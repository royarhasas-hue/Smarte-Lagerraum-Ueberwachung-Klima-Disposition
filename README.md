<div align="center">

# Smarte Lagerraum-Überwachung & Klima-Disposition

### Von IoT-Sensordaten zu fundierten Lager-, Klima- und Energieentscheidungen

**Abschlussprojekt Data Analyst · 2026**  
**Teamprojekt · Rollen A, B und C**

[Projektüberblick](#projektidee) · [Nutzen](#welchen-mehrwert-bietet-das-projekt) · [Datenfluss](#vom-rohdatenbestand-zur-analyse) · [Team](#teambeiträge) · [Repository](#repository-navigation)

</div>

---

## Projektidee

Wie lässt sich sicherstellen, dass Produkte unter geeigneten klimatischen Bedingungen gelagert werden – und wie können gleichzeitig Energieverbrauch und Kosten transparenter werden?

Genau mit dieser Frage beschäftigt sich unser Projekt **„Smarte Lagerraum-Überwachung & Klima-Disposition“**.

Temperatur und Luftfeuchtigkeit verändern sich im Laufe des Tages und der Jahreszeiten. Werden diese Veränderungen nicht erkannt, können ungeeignete Lagerbedingungen entstehen. Das kann die Qualität empfindlicher Waren beeinträchtigen, das Risiko von Feuchtigkeitsschäden erhöhen und unnötige Heiz- oder Kühlkosten verursachen.

Unser Ansatz: Wir machen aus einzelnen Messwerten eine nachvollziehbare Entscheidungsgrundlage. Dafür verbinden wir reale IoT-Sensordaten aus vier Lagerräumen mit Wetter- und weiteren Projektdaten. Die Daten werden bereitgestellt, bereinigt, strukturiert und in Power BI ausgewertet.

Das Projekt umfasst zwei miteinander verbundene Analyseperspektiven:

- **Disposition und Lagerklima:** Welche Räume weisen geeignete beziehungsweise kritische Klimabedingungen auf? Wann treten Abweichungen und Sensorausfälle auf?
- **Energieverbrauch und Kosten:** Wie entwickelt sich der Energieverbrauch? Wie verteilen sich Verbrauch und Kosten auf die Lagerräume und Zeiträume? Wo lassen sich Auffälligkeiten und mögliche Optimierungsansätze erkennen?

## Welchen Mehrwert bietet das Projekt?

Das Projekt soll nicht nur zeigen, *was* gemessen wurde, sondern dabei helfen, *was als Nächstes zu tun ist*.

- **Bessere Einlagerungsentscheidungen:** Klimawerte und definierte Produktanforderungen können als Grundlage dienen, um geeignete Lagerräume zu beurteilen.
- **Frühzeitiges Erkennen kritischer Bedingungen:** Temperatur- und Feuchteabweichungen werden sichtbar, statt in großen Rohdatentabellen unterzugehen.
- **Unterstützung bei Lüftungs- und Heizentscheidungen:** Innen- und Außenbedingungen sowie die Taupunktbetrachtung liefern eine Grundlage zur Bewertung möglicher Maßnahmen. Konkrete automatische Steuerungen sind von der fachlichen Freigabe und einer entsprechenden technischen Anbindung abhängig.
- **Mehr Transparenz bei Sensorausfällen:** Fehlende Messstunden werden kenntlich gemacht und können bei der Interpretation der Ergebnisse berücksichtigt werden.
- **Besseres Verständnis des Energieeinsatzes:** Verbrauchs- und Kostenverläufe lassen sich nach Zeitraum und Lagerraum untersuchen.
- **Ansatzpunkte zur Kostenoptimierung:** Auffällige Entwicklungen und Unterschiede zwischen Lagerräumen können gezielter untersucht werden.

## Datengrundlage

Die Projektpräsentation beschreibt eine reale Zeitreihenbasis aus Home Assistant:

- **47.796 stündliche Sensormesswerte** für vier Lagerräume.
- Erfasster Zeitraum laut Project Pitch: **18.03.2026 bis 24.11.2026**.
- Temperatur- und Luftfeuchtigkeitsmessungen als zentrale Messgrößen.
- Ergänzung durch historische Wetterdaten, unter anderem aus Open-Meteo beziehungsweise OpenWeather.
- In der Bereinigungsphase wurden **4.969 Datumswerte (ca. 10,4 %)** mit einem fehlerhaften Datumsformat erkannt und korrigiert.
- **194 fehlende Sensorstunden** wurden in einem lückenlosen Stundenraster explizit als Sensorausfall gekennzeichnet.
- Als Ergebnis der im Pitch beschriebenen Bereinigung wird eine Faktentabelle mit **24.092 Zeilen und 7 Spalten** genannt.

Die genannten Kennzahlen beschreiben die im Project Pitch dokumentierte Klima-/Dispositions-Datenbasis. Sie sind nicht automatisch mit dem Umfang der separaten Energiedaten gleichzusetzen.

## Vom Rohdatenbestand zur Analyse

Der Projektablauf führt von der Datenerfassung bis zur verständlichen Auswertung:

1. **Datenbereitstellung:** Sensordaten aus Home Assistant und ergänzende Wetterinformationen werden für die weitere Verarbeitung bereitgestellt. Die zugehörigen Unterlagen zum n8n-Workflow und zur Google-Drive-Anbindung sind im Repository dokumentiert.
2. **Datenbereinigung und Transformation:** Python-Skripte bereinigen und standardisieren die Daten und bereiten sie für die Analyse vor. Die konkreten Skripte liegen unter `src/`; die bereinigten Datendateien liegen unter `data/processed/`.
3. **Zentrale Datenablage und Versionierung:** Die Projektdateien und Dokumentation werden strukturiert abgelegt und im GitHub-Repository versioniert.
4. **Datenmodellierung:** In Power BI werden Fakten- und Dimensionstabellen für die jeweiligen Analysebereiche verwendet. Die zugehörigen DAX-Unterlagen sind im Dokumentationsbereich abgelegt.
5. **Interaktive Auswertung:** Die Power-BI-Berichte machen Kennzahlen, zeitliche Entwicklungen, Raumvergleiche und Kostenverteilungen nachvollziehbar.

Eine detaillierte Beschreibung der Verzeichnisstruktur steht in [`docs/Projektstruktur/`](docs/Projektstruktur/). Die technischen Einzelheiten werden bewusst in den jeweiligen Dokumentationsordnern gepflegt.

## Zwei Power-BI-Berichte – zwei Blickwinkel auf den Betrieb

Die Umsetzung umfasst zwei Power-BI-Analysebereiche. Die Berichtsdateien befinden sich im Ordner [`powerbi/`](powerbi/).

### 1. Lagerklima und Disposition

Dieser Bericht betrachtet die klimatischen Bedingungen in den Lagerräumen und unterstützt die Bewertung der Raumeignung und möglicher Risiken.

Die dokumentierten Berichtseiten umfassen:

- **Dispositions-Übersicht:** zentrale Kennzahlen, Ampelstatus und Vergleich der Lagerräume.
- **Zeitverlauf & Trends:** zeitliche Entwicklung von Temperatur und Luftfeuchtigkeit.
- **Ursachen- & Risikoanalyse:** Untersuchung von Innen-/Außenbedingungen und Sensorausfällen.

Weiterführende Unterlagen: [`docs/Doku-Dispo/`](docs/Doku-Dispo/) und [`docs/Doku-Dax/`](docs/Doku-Dax/).

### 2. Energieverbrauch und Energiekosten

Der zweite Bericht richtet den Blick auf den Energieeinsatz und die damit verbundenen Kosten. Er ergänzt die Klimaperspektive um eine betriebswirtschaftliche Sicht.

Die drei umgesetzten Berichtsseiten sind:

- **Kostenübersicht:** Gesamtkosten, Gesamtverbrauch, Kostenverteilung und Vergleich nach Lagerraum beziehungsweise Zeitraum.
- **Verbrauch Analyse:** Entwicklung des Energieverbrauchs und Vergleich der Lagerräume.
- **Optimierung:** Betrachtung von Kostenabweichungen, Kostenverläufen und möglichen Optimierungsbereichen.

Weiterführende Dateien und Erläuterungen: [`powerbi/`](powerbi/), [`src/`](src/), [`data/processed/`](data/processed/), [`docs/Doku-Python/`](docs/Doku-Python/) und [`docs/Doku-Dax/`](docs/Doku-Dax/).

## Teambeiträge

Das Projekt wurde arbeitsteilig umgesetzt. Die folgende Übersicht beschreibt die Beiträge anhand der Projektaufteilung und der im Repository abgelegten Unterlagen.

### Person A – Datenbereitstellung und Workflow

Person A übernahm die technische Bereitstellung der Ausgangsdaten. Dazu gehört der n8n-Workflow, der die Datenbereitstellung und Ablage in Google Drive unterstützt. Die Workflow-Dokumentation und ein Screenshot des Ablaufs sind im Ordner [`docs/n8n/`](docs/n8n/) abgelegt. Ergänzende Informationen zur Google-Drive-Anbindung finden sich unter [`docs/Google-Drive-Pipeline/`](docs/Google-Drive-Pipeline/).

### Person B – Lagerklima und Disposition

Person B bearbeitete den fachlichen und analytischen Bereich der Lagerklimaüberwachung und Disposition. Dazu gehören die Auswertung der Messwerte, die Betrachtung der Lagerraumbedingungen und die zugehörigen Power-BI-Auswertungen. Die entsprechenden Berichtsdateien und Detailunterlagen sind unter [`powerbi/`](powerbi/), [`docs/Doku-Dispo/`](docs/Doku-Dispo/) und [`docs/Doku-Dax/`](docs/Doku-Dax/) zu finden.

### Person C – Python-Datenaufbereitung und Energieanalyse

Person C verantwortete die Google-Drive-zu-Python-Verarbeitung, die Bereinigung und Aufbereitung der bereitgestellten Dateien sowie die Bereitstellung der verarbeiteten Daten für die weitere Nutzung. Die Python-Skripte befinden sich in [`src/`](src/); die aufbereiteten Dateien sind unter [`data/processed/`](data/processed/) abgelegt.

Darauf aufbauend erstellte Person C den Power-BI-Bericht zur Analyse des Energieverbrauchs und der Energiekosten mit den Seiten **Kostenübersicht**, **Verbrauch Analyse** und **Optimierung**. Die dazugehörigen Dateien und Erläuterungen sind in [`powerbi/`](powerbi/), [`docs/Doku-Python/`](docs/Doku-Python/) und [`docs/Doku-Dax/`](docs/Doku-Dax/) dokumentiert. Die übergreifende Beschreibung der Google-Drive-Anbindung befindet sich unter [`docs/Google-Drive-Pipeline/`](docs/Google-Drive-Pipeline/).

## Repository-Navigation

Die Verzeichnisstruktur wird in [`docs/Projektstruktur/`](docs/Projektstruktur/) separat erläutert. Die wichtigsten Einstiegsstellen sind:

| Inhalt | Pfad |
|---|---|
| Python-Quellcode und Bereinigungsskripte | [`src/`](src/) |
| Rohdaten | [`data/raw/`](data/raw/) |
| Bereinigte/verarbeitete Daten | [`data/processed/`](data/processed/) |
| Power-BI-Berichte | [`powerbi/`](powerbi/) |
| DAX-Dokumentation | [`docs/Doku-Dax/`](docs/Doku-Dax/) |
| Dispositionsdokumentation | [`docs/Doku-Dispo/`](docs/Doku-Dispo/) |
| Python-Dokumentation | [`docs/Doku-Python/`](docs/Doku-Python/) |
| Google-Drive-Pipeline-Dokumentation | [`docs/Google-Drive-Pipeline/`](docs/Google-Drive-Pipeline/) |
| n8n-Workflow und Screenshot | [`docs/n8n/`](docs/n8n/) |
| Erklärung der Projektordner | [`docs/Projektstruktur/`](docs/Projektstruktur/) |

## Technologien

`Python` · `pandas` · `NumPy` · `Regex` · `Home Assistant` · `DBeaver` · `n8n` · `Google Drive` · `Power BI` · `Power Query` · `DAX` · `Git` · `GitHub`

## Hinweise zu Daten und Sicherheit

- Zugangsdaten, Passwörter, API-Schlüssel, OAuth-Secrets und Tokens gehören nicht in das öffentliche Repository.
- Personenbezogene oder vertrauliche Daten müssen vor einer Veröffentlichung entfernt oder anonymisiert werden.
- Rohdaten dürfen nur veröffentlicht werden, wenn die dafür erforderlichen Rechte vorliegen.
- Fachliche Grenzwerte und Empfehlungen sind anhand der Projektdokumentation zu prüfen. Eine Dashboard-Auswertung allein ersetzt keine sicherheits- oder anlagentechnische Freigabe.

---

<div align="center">

**Aus Daten werden Entscheidungen.**  
*Data Analytics · IoT · Python · Power BI*

</div>
