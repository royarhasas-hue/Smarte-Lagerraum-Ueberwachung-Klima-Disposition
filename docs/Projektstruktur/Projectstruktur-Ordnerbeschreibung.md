# Zweck und Aufbau der Projektordner
## Smarte Lagerraum-Überwachung – Klima & Disposition

## Ziel der Ordnerstruktur

Die Ordnerstruktur sorgt dafür, dass alle Bestandteile des Projekts übersichtlich und nachvollziehbar organisiert sind. Daten, Programmcode, Analysen, Power-BI-Inhalte und Dokumentationen werden voneinander getrennt abgelegt. Dadurch finden Projektbeteiligte benötigte Inhalte schneller, können Arbeitsschritte besser nachvollziehen und das Projekt langfristig leichter erweitern und pflegen.

Die folgenden Beschreibungen legen fest, welche Arten von Inhalten in die jeweiligen Ordner gehören. Sie schreiben keine bestimmten Dateinamen vor.

## `data/` – Daten

Dieser Bereich ist für die im Projekt verwendeten Daten vorgesehen. Die Unterteilung macht deutlich, ob Daten direkt aus einer Quelle stammen oder bereits verarbeitet wurden.

### `data/raw/` – Ursprüngliche Daten

Hier werden Daten in ihrer ursprünglichen Form abgelegt, wie sie aus den jeweiligen Quellen übernommen wurden. Sie dienen als unveränderte Ausgangsbasis für die weitere Verarbeitung und Analyse.

Die Originaldaten sollten erhalten bleiben und nicht durch bearbeitete Versionen überschrieben werden. So können Verarbeitungsergebnisse überprüft und bei Bedarf erneut erstellt werden.

### `data/processed/` – Verarbeitete Daten

Hier werden Daten abgelegt, nachdem sie bereinigt, vereinheitlicht, umgewandelt oder für weitere Verarbeitungsschritte vorbereitet wurden.

Dieser Bereich enthält die aufbereiteten Datengrundlagen, die für Analysen, das Datenmodell und die Visualisierung verwendet werden. Die Trennung von ursprünglichen und verarbeiteten Daten schafft Transparenz und erleichtert die Qualitätskontrolle.

## `notebooks/` – Datenanalyse und Experimente

Dieser Ordner ist für interaktive und schrittweise Analysen vorgesehen. Hier werden Daten untersucht, Zusammenhänge erkundet, Berechnungen ausprobiert und Ergebnisse grafisch dargestellt.

Die Notebooks unterstützen das Verständnis der Daten und helfen dabei, neue Analyseansätze zu testen. Sie dienen vor allem der Exploration, Entwicklung und nachvollziehbaren Darstellung einzelner Untersuchungsschritte.

## `src/` – Programmcode

In diesem Ordner wird der eigentliche Quellcode des Projekts organisiert. Dazu gehören Programme, Funktionen und wiederverwendbare Verarbeitungsschritte, die für die Datenaufbereitung, Berechnung und weitere Projektlogik benötigt werden.

Der Code sollte logisch gegliedert und möglichst wiederverwendbar aufgebaut sein. Dadurch lassen sich einzelne Aufgaben gezielt warten, testen und erweitern, ohne dieselbe Logik an mehreren Stellen erneut zu implementieren.

## `powerbi/` – Datenmodell und Berichte

Dieser Ordner umfasst die Bestandteile der Power-BI-Lösung. Dazu gehören die Berichts- und Modellierungsinhalte sowie ergänzende visuelle Darstellungen, die den Aufbau und die Ergebnisse des Projekts erläutern.

Hier werden die Ergebnisse der Datenaufbereitung in einem analytischen Modell zusammengeführt und für interaktive Auswertungen und Dashboards genutzt. Die Inhalte sollen den fachlichen Zustand des Projekts verständlich und übersichtlich präsentieren.

## `docs/` – Projektdokumentation

In diesem Ordner wird das Projekt schriftlich beschrieben. Die Dokumentation erläutert die technische Architektur, den Ablauf der Datenverarbeitung, das Datenmodell, fachliche Regeln sowie wichtige Entscheidungen und Vorgehensweisen.

Der Zweck besteht darin, Wissen dauerhaft festzuhalten und den Einstieg für andere Projektbeteiligte zu erleichtern. Die Dokumentation soll mit dem tatsächlichen Entwicklungsstand übereinstimmen und bei Änderungen aktualisiert werden.

## `reports/` – Analyseergebnisse und Berichte

Dieser Ordner ist für aufbereitete Ergebnisse und zusammenfassende Auswertungen vorgesehen. Dazu gehören fachliche Erkenntnisse, Qualitätsbewertungen, Analysezusammenfassungen und Ergebnisse, die für Besprechungen oder Präsentationen benötigt werden.

Im Mittelpunkt stehen verständlich aufbereitete Resultate – nicht die Rohdaten oder der Programmcode selbst. So können wichtige Erkenntnisse schnell gefunden und weitergegeben werden.

## Zusammenspiel der Ordner

Die Ordner bilden gemeinsam einen nachvollziehbaren Projektablauf:

1. Ursprüngliche Daten werden geordnet bereitgestellt.
2. Die Daten werden mit dem Projektcode verarbeitet und aufbereitet.
3. In interaktiven Analysen werden Daten untersucht und Zusammenhänge geprüft.
4. Die aufbereiteten Daten werden für das analytische Modell und die Berichte in Power BI verwendet.
5. Die Ergebnisse werden zusammengefasst und dokumentiert.
6. Die technische und fachliche Dokumentation hält Vorgehensweisen und Entscheidungen fest.

Die tatsächliche Reihenfolge einzelner Arbeitsschritte kann je nach Verarbeitung variieren. Die Ordnerstruktur dient der klaren Organisation und bildet nicht automatisch eine vollständig automatisierte Pipeline ab.

## Grundsätze für eine saubere Projektorganisation

- Ursprüngliche Daten und verarbeitete Daten getrennt halten.
- Programmcode, Analysen, Berichte und Dokumentation nicht miteinander vermischen.
- Inhalte im jeweils passenden Ordner ablegen.
- Keine vertraulichen Zugangsdaten oder nicht zur Veröffentlichung freigegebenen Informationen in das öffentliche Repository aufnehmen.
- Große oder sensible Datensätze vor einer Veröffentlichung sorgfältig prüfen.
- Die Dokumentation aktuell halten und geplante Arbeiten klar von bereits umgesetzten Arbeiten unterscheiden.
- Eine einheitliche und nachvollziehbare Struktur im gesamten Repository beibehalten.

## Zusammenfassung

Die Ordnerstruktur schafft eine klare Trennung zwischen Daten, Code, Analyse, Visualisierung, Ergebnissen und Dokumentation. Dadurch bleibt das GitHub-Repository übersichtlich, nachvollziehbar, wartbar und für die Zusammenarbeit im Projekt geeignet.
