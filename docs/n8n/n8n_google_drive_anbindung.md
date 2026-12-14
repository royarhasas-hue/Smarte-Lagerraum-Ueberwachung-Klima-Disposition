# Selbst gehostetes n8n mit Google Drive verbinden und Workflows einrichten

Dokumentation zum Abschlussprojekt (Data-Analyst-Qualifizierung).
Ziel: Sensordaten aus Home Assistant, Wetterdaten und mehrere Dimensionstabellen mit n8n in Google Drive speichern. Das Sternschema wurde anschließend in Power BI umgesetzt, die Dashboards sind erstellt.

## Inhalt

1. [Überblick und Architektur](#1-überblick-und-architektur)
2. [Voraussetzungen](#2-voraussetzungen)
3. [Datenquelle: Home Assistant exportieren](#3-datenquelle-home-assistant-exportieren)
4. [n8n: Dateizugriff auf die NAS einrichten](#4-n8n-dateizugriff-auf-die-nas-einrichten)
5. [n8n über HTTPS erreichbar machen](#5-n8n-über-https-erreichbar-machen)
6. [Google Cloud: OAuth-Zugang einrichten](#6-google-cloud-oauth-zugang-einrichten)
7. [n8n: Google-Drive-Credential anlegen](#7-n8n-google-drive-credential-anlegen)
8. [Workflow im Überblick](#8-workflow-im-überblick)
9. [Zweig Messwerte](#9-zweig-messwerte)
10. [Zweig Wetterdaten](#10-zweig-wetterdaten)
11. [Dimensionstabellen](#11-dimensionstabellen)
12. [Datenmodell in Power BI](#12-datenmodell-in-power-bi)
13. [Workflow-JSON im Repository](#13-workflow-json-im-repository)
14. [Fehlerbehebung](#14-fehlerbehebung)
15. [Sicherheitshinweise](#15-sicherheitshinweise)
16. [Prüfliste](#16-prüfliste)

---

## 1. Überblick und Architektur

```
Home Assistant (SQLite)         Open-Meteo Archiv-API
        |                                |
   DBeaver: SQL-Abfrage                  |
   Export als CSV                        |
        |                                |
   NAS-Ordner /files                     |
        |                                |
   n8n (Zweig Messwerte)            n8n (Zweig Wetter, Dimensionen)
   (Datei lesen)                    (API abrufen, Tabellen erzeugen, CSV)
        |                                |
        +---------> Google Drive <-------+
                         |
                      Power BI (Sternschema)
```

| Komponente | Rolle |
|---|---|
| Home Assistant (VM auf der NAS) | Quelle der Temperatur- und Feuchtedaten |
| DBeaver | SQL-Abfrage auf die HA-Datenbank, CSV-Export |
| Synology NAS mit Container Manager | Betrieb von n8n und Postgres (n8n-Datenbank) |
| n8n | Ablaufsteuerung, Upload nach Google Drive |
| Google Drive | Ablage der CSV-Dateien |
| Open-Meteo | Historische Wetterdaten |
| Power BI | Datenmodell (Sternschema) und Auswertung |

---

## 2. Voraussetzungen

- Synology NAS mit Container Manager. n8n läuft als Projekt (Docker Compose) mit eigenem Postgres.
- Google-Konto (privat) für Drive.
- Erreichbarkeit von n8n über **HTTPS** mit gültigem Zertifikat. Grund: Google akzeptiert als Weiterleitungs-URI nur `https`-Adressen oder `http://localhost`, keine private IP-Adresse.
- Router mit Portfreigabe für 80 und 443 auf die NAS (hier FRITZ!Box).
- DBeaver auf dem PC für den einmaligen Export.

Platzhalter in dieser Dokumentation:

| Platzhalter | Bedeutung |
|---|---|
| `<NAS-IP>` | Interne IP-Adresse der NAS |
| `<DEINE-DOMAIN>` | Öffentliche Adresse von n8n, z. B. die MyFRITZ- oder DDNS-Adresse |

Keine Zugangsdaten, Client-Secrets oder den `N8N_ENCRYPTION_KEY` ins Repository einchecken.

---

## 3. Datenquelle: Home Assistant exportieren

### 3.1 Ausgangslage

- Home Assistant nutzt den Standard-Recorder (SQLite, Datei `home-assistant_v2.db`). In der `configuration.yaml` gibt es keinen `recorder:`-Block.
- n8n kann SQLite-Dateien nicht direkt lesen. Deshalb wird die Datenbank einmalig mit DBeaver abgefragt und als CSV exportiert.
- Die Rohdaten (`states`) werden nur ca. 10 Tage gehalten. Die **Langzeitstatistik** (`statistics`, stündliche Werte) reicht dagegen weiter zurück (hier ab Mitte März 2026) und ist für die Analyse ausreichend.

### 3.2 Datenbank sichern

Die Datei nicht aus der laufenden Instanz kopieren (WAL-Modus, ungeschriebene Daten in `.db-wal`). Stattdessen in Home Assistant ein Backup erstellen (Einstellungen > System > Backups) und die `home-assistant_v2.db` daraus verwenden. Alternativ Home Assistant vor dem Kopieren stoppen.

### 3.3 Sensoren sichten

In DBeaver einen SQL-Editor auf der SQLite-Verbindung öffnen:

```sql
-- Alle Sensoren mit Langzeitstatistik, sortiert nach Einheit
SELECT id, statistic_id, unit_of_measurement
FROM statistics_meta
ORDER BY unit_of_measurement, statistic_id;
```

Ein Filter allein über die Einheit (`%`, `°C`) ist falsch, weil auch Batterie, Drucker, CPU und Server-Temperaturen diese Einheiten haben. Deshalb wird über den Sensornamen gefiltert.

Relevante Sensoren: vier Geräte `temperatur_und_feuchtigkeitssensor_001` bis `_004`, jeweils mit `_temperature` und `_humidity`.

Zuordnung der Räume:

| Sensor | Bezeichnung |
|---|---|
| 001 | Lagerraum 1 |
| 002 | Lagerraum 2 |
| 003 | Lagerraum 3 |
| 004 | Lagerraum 4 |

### 3.4 Abfrage der bereinigten Daten

```sql
-- Messwerte der vier Sensoren mit Lagerraum-Bezeichnung
SELECT
    m.statistic_id,                                   -- Originaler Sensorname
    -- Spalte "lagerraeume": Lagerraum je nach Sensornummer im Namen
    CASE
        WHEN m.statistic_id LIKE '%sensor_001_%' THEN 'Lagerraum 1'
        WHEN m.statistic_id LIKE '%sensor_002_%' THEN 'Lagerraum 2'
        WHEN m.statistic_id LIKE '%sensor_003_%' THEN 'Lagerraum 3'
        WHEN m.statistic_id LIKE '%sensor_004_%' THEN 'Lagerraum 4'
    END AS lagerraeume,
    -- Spalte "messgroesse": Temperatur oder Luftfeuchte
    CASE
        WHEN m.statistic_id LIKE '%_temperature' THEN 'Temperatur'
        WHEN m.statistic_id LIKE '%_humidity'    THEN 'Luftfeuchte'
    END AS messgroesse,
    m.unit_of_measurement,                            -- Einheit (°C oder %)
    -- Zeitpunkt als Text im ISO-Format (UTC)
    strftime('%Y-%m-%d %H:%M:%S', s.start_ts, 'unixepoch') AS zeitpunkt,
    -- Mittelwert auf 2 Nachkommastellen gerundet
    ROUND(s.mean, 2) AS mittelwert
FROM statistics AS s
JOIN statistics_meta AS m ON s.metadata_id = m.id
-- Nur Temperatur und Feuchte der vier Sensoren
WHERE m.statistic_id LIKE 'sensor.temperatur_und_feuchtigkeitssensor_%_temperature'
   OR m.statistic_id LIKE 'sensor.temperatur_und_feuchtigkeitssensor_%_humidity'
ORDER BY lagerraeume, messgroesse, s.start_ts;
```

Hinweise zur Abfrage:

- `ROUND(s.mean, 2)` ist wichtig. Ohne Rundung exportierte DBeaver Werte mit sehr vielen Nachkommastellen mit Tausenderpunkten (z. B. `4.114.831.498.906.200` statt `41,15`). Die Spalte war dadurch Text und unbrauchbar.
- Alle Zeitstempel sind **UTC**. Die Umrechnung auf lokale Zeit erfolgt später in Power BI.

### 3.5 Kontrolle

Ergebnis der Prüfabfrage (Zeilen je Lagerraum und Messgröße):

| Lagerraum | Messgröße | Zeilen |
|---|---|---|
| 1 | Temperatur, Luftfeuchte | je 5.976 |
| 2 bis 4 | Temperatur, Luftfeuchte | je 5.974 |

Gesamt 47.796 Zeilen, Zeitraum 18.03.2026 09:00 bis 24.11.2026 07:00 (UTC). Je Sensorreihe gibt es zwei Lücken mit maximal etwa einem Tag und einer Stunde. Sie sind bei der späteren Analyse bewusst zu behandeln.

### 3.6 CSV-Export in DBeaver

Rechtsklick auf das Ergebnis > Daten exportieren > CSV. Einstellungen:

| Einstellung | Wert |
|---|---|
| Spaltentrennzeichen | `;` |
| Überschrift | top |
| Header format | label |
| Zahlen formatieren | aus |
| Kodierung | UTF-8 |
| BOM einfügen | aus |

Die Datei in `Lagerraum_Messwerte.csv` umbenennen und in den NAS-Ordner `/volume1/docker/n8n/files` legen.

---

## 4. n8n: Dateizugriff auf die NAS einrichten

n8n läuft im Container und sieht die NAS-Dateien nur, wenn ein Ordner eingebunden ist. Zusätzlich beschränkt n8n die Datei-Nodes auf freigegebene Ordner.

### 4.1 Ordner anlegen

In File Station: `/volume1/docker/n8n/files` anlegen und die CSV hineinlegen.

### 4.2 Compose-Projekt anpassen

Die Konfiguration wird in **DSM > Container Manager > Projekt > Bearbeiten** geändert. Ein dort gestartetes Projekt wird von Container Manager verwaltet. Änderungen in anderen Werkzeugen (z. B. Portainer) werden nicht übernommen.

Auszug aus dem n8n-Service:

```yaml
    environment:
      # Datei-Nodes dürfen nur auf diesen Ordner zugreifen
      N8N_RESTRICT_FILE_ACCESS_TO: /files

    volumes:
      # NAS-Ordner : Pfad im Container
      - /volume1/docker/n8n/data:/root/.n8n
      - /volume1/docker/n8n/custom-nodes:/root/.n8n/custom
      - /volume1/docker/n8n/files:/files
```

Wichtig:

- Im `environment:`-Block steht das Format `SCHLÜSSEL: Wert`, ohne Bindestrich. Die Schreibweise `- SCHLÜSSEL=Wert` gehört zu einem anderen Format und darf nicht gemischt werden.
- Einrückung mit Leerzeichen, keine Tabs.
- Nach dem Speichern das Projekt **neu erstellen** lassen. Ein bloßer Neustart des Containers übernimmt neue Umgebungsvariablen nicht zuverlässig.

### 4.3 Daten sicher?

Ein Neuaufbau des Projekts löscht die Datenbank nicht, wenn Postgres seine Daten in einen NAS-Ordner schreibt:

```yaml
  postgres:
    volumes:
      - /volume1/docker/n8n/postgres:/var/lib/postgresql
```

Vor Änderungen den Ordner `/volume1/docker/n8n` kopieren, das Projekt nicht löschen und `N8N_ENCRYPTION_KEY` nicht ändern (sonst sind gespeicherte Zugangsdaten unbrauchbar).

---

## 5. n8n über HTTPS erreichbar machen

Google lehnt Weiterleitungs-URIs wie `http://<NAS-IP>:5678/...` ab. Daher braucht n8n eine HTTPS-Adresse.

### 5.1 Portfreigabe im Router

Ports 80 und 443 auf die NAS weiterleiten. Port 80 wird für die Zertifikatsausstellung bzw. -erneuerung benötigt. Wenn der Internetzugriff auf die Router-Oberfläche selbst über HTTPS aktiv ist, darf der Port nicht mit der Freigabe kollidieren.

### 5.2 Zertifikat

DSM > Systemsteuerung > Sicherheit > Zertifikat. Hier wird ein Let's-Encrypt-Zertifikat für die Adresse `<DEINE-DOMAIN>` verwendet. Ablaufdatum notieren und die Erneuerung im Blick behalten.

### 5.3 Reverse Proxy

DSM > Systemsteuerung > Anmeldeportal > Erweitert > Reverse Proxy > Erstellen:

| Feld | Wert |
|---|---|
| Quelle Protokoll / Hostname / Port | HTTPS / `<DEINE-DOMAIN>` / 443 |
| Ziel Protokoll / Hostname / Port | HTTP / `localhost` / 5678 |
| Benutzerdefinierte Kopfzeile | WebSocket (Eintrag erstellen) |

Ohne den WebSocket-Eintrag lädt die n8n-Oberfläche nicht sauber. Anschließend unter Zertifikat > Einstellungen dem Reverse-Proxy-Eintrag das Zertifikat zuweisen.

### 5.4 n8n-Adressen setzen

Im `environment:`-Block des n8n-Service:

```yaml
      # Öffentliche Adresse von n8n (daraus baut n8n die Redirect-URL)
      N8N_EDITOR_BASE_URL: https://<DEINE-DOMAIN>/
      WEBHOOK_URL: https://<DEINE-DOMAIN>/
```

Projekt neu erstellen. Falls Fehlermeldungen zu Proxy oder Client-IP auftreten, zusätzlich `N8N_PROXY_HOPS: "1"` setzen.

### 5.5 Test

Mit dem Handy über Mobilfunk (WLAN aus) `https://<DEINE-DOMAIN>` öffnen. Erwartet: n8n-Anmeldeseite ohne Zertifikatswarnung. Aus dem Heimnetz hängt die Erreichbarkeit der eigenen externen Adresse vom Router ab.

---

## 6. Google Cloud: OAuth-Zugang einrichten

In der [Google Cloud Console](https://console.cloud.google.com):

1. **Projekt anlegen.**
2. **Google Drive API aktivieren:** APIs und Dienste > Bibliothek > Google Drive API > Aktivieren.
3. **Google Auth Platform einrichten** ("Erste Schritte"): App-Name, Support-E-Mail, Zielgruppe **Extern** (für ein normales Google-Konto), Kontakt-E-Mail.
4. **Testnutzer:** Zielgruppe > Testnutzer > das eigene Google-Konto eintragen. Ohne Eintrag erscheint "App nicht überprüft / nur Tester haben Zugriff".
5. **Status veröffentlichen:** Zielgruppe > Status auf "In Produktion" setzen. Eine App im Teststatus verliert nach ca. 7 Tagen den Zugang (nach bisherigem Kenntnisstand), geplante Läufe würden dann mit einem Authentifizierungsfehler abbrechen. Für den privaten Gebrauch ist keine Verifizierung nötig, Google zeigt nur die Warnung "nicht überprüfte App".
6. **Client erstellen:** Clients > Client erstellen > Typ **Webanwendung**.
7. **Autorisierte Weiterleitungs-URI** eintragen, exakt die Adresse, die n8n im Credential anzeigt:
   ```
   https://<DEINE-DOMAIN>/rest/oauth2-credential/callback
   ```
8. **Client-ID und Client-Secret** kopieren. Das Secret direkt nach dem Erzeugen kopieren, ohne Leerzeichen oder Zeilenumbruch.

---

## 7. n8n: Google-Drive-Credential anlegen

n8n **immer über `https://<DEINE-DOMAIN>`** öffnen und dort angemeldet sein. Eine Anmeldung über `http://<NAS-IP>:5678` gilt für die HTTPS-Adresse nicht und führt zu "Unauthorized".

1. In einem Google-Drive-Node: Credential > **Google Drive OAuth2 API** > neu anlegen.
2. Prüfen, dass die angezeigte **OAuth Redirect URL** mit `https://<DEINE-DOMAIN>/rest/oauth2-credential/callback` beginnt und der bei Google eingetragenen URI genau entspricht.
3. **Client ID** und **Client Secret** einfügen.
4. **Sign in with Google**, das als Testnutzer eingetragene Konto wählen.
5. Im Zustimmungsfenster **alle Berechtigungen** anhaken, mindestens "Google Drive-Dateien aufrufen, bearbeiten, erstellen und löschen". Ist das Häkchen nicht gesetzt, kommt später beim Laden der Ordnerliste ein Fehler 403.
6. Erwartet: "Account connected". Credential speichern.

---

## 8. Workflow im Überblick

Alle Schritte laufen in **einem** n8n-Workflow (`Datenexport + Wetterdatenexport`, Export siehe [Abschnitt 13](#13-workflow-json-im-repository)). Ein Manual Trigger startet sieben parallele Zweige. Jeder Zweig endet mit einem Upload in denselben Google-Drive-Ordner `input`.

```
                         +-> Read/Write Files -> Upload            -> Fact_Lagerraum_Messwerte.csv
                         +-> HTTP Request -> Code -> Convert -> Upload -> dim_wetter.csv
                         +-> Code dim_lagerraum      -> Convert -> Upload -> dim_lagerraum.csv
Manual Trigger ----------+-> Code dim_produktgruppe  -> Convert -> Upload -> dim_produktgruppe.csv
                         +-> Code dim_datum          -> Convert -> Upload -> dim_datum.csv
                         +-> Code dim_zeit           -> Convert -> Upload -> dim_zeit.csv
                         +-> Code dim_ampelstatus    -> Convert -> Upload -> dim_ampelstatus.csv
```

Ergebnis in Google Drive (Ordner `input`):

| Datei | Rolle im Sternschema | Quelle | Zeilen |
|---|---|---|---|
| `Fact_Lagerraum_Messwerte.csv` | Faktentabelle | NAS-Ordner `/files` (Export aus Home Assistant) | 47.796 |
| `dim_wetter.csv` | Dimension | Open-Meteo Archiv-API | ca. 6.050 |
| `dim_lagerraum.csv` | Dimension | Code-Node (fest hinterlegt) | 4 |
| `dim_produktgruppe.csv` | Dimension | Code-Node (Platzhalterwerte) | 6 |
| `dim_datum.csv` | Dimension | Code-Node (berechnet) | 252 |
| `dim_zeit.csv` | Dimension | Code-Node (berechnet) | 24 |
| `dim_ampelstatus.csv` | Dimension | Code-Node (fest hinterlegt) | 4 |

Gemeinsame Einstellungen aller Convert-to-File-Nodes: Delimiter `;`, Kopfzeile an. Alle Upload-Nodes verwenden dasselbe Credential, Parent Drive `My Drive` und denselben Ordner.

---

## 9. Zweig Messwerte

Zweck: die CSV aus dem NAS-Ordner unverändert nach Google Drive kopieren. Die Bereinigung ist bereits in der SQL-Abfrage erfolgt.

```
Manual Trigger  ->  Read/Write Files from Disk  ->  Upload file
```

| Node | Einstellung |
|---|---|
| Read/Write Files from Disk | Operation: Read File(s) From Disk. File(s) Selector: `/files/Lagerraum_Messwerte.csv` |
| Upload file (Google Drive) | Resource: File, Operation: Upload. Input Data Field Name: `data`. File Name: `Fact_Lagerraum_Messwerte.csv`. Parent Drive: My Drive. Parent Folder: `input` |

Spalten der Faktentabelle:

| Spalte | Inhalt |
|---|---|
| `statistic_id` | Originaler Sensorname aus Home Assistant |
| `lagerraeume` | `Lagerraum 1` bis `Lagerraum 4` |
| `messgroesse` | `Temperatur` oder `Luftfeuchte` |
| `unit_of_measurement` | `°C` oder `%` |
| `zeitpunkt` | Stundenbeginn, UTC, Format `2026-03-18 09:00:00` |
| `mittelwert` | Stundenmittelwert, 2 Nachkommastellen |

Erwartetes Ergebnis des Lese-Nodes: ein Item mit Binärfeld `data` (ca. 5 MB). Erwartetes Ergebnis des Upload-Nodes: Item mit `id`, `name`, `mimeType`.

---

## 10. Zweig Wetterdaten

Zweck: stündliche Außenwetterdaten für den Standort der Lagerräume (Ilmenau) abrufen und als `dim_wetter.csv` speichern.

Quelle: [Open-Meteo Archiv-API](https://open-meteo.com), kein API-Schlüssel nötig.

```
Manual Trigger -> HTTP Request -> Code in JavaScript -> Convert to File -> Upload file1
```

### 10.1 HTTP Request

| Feld | Wert |
|---|---|
| Method | GET |
| URL | `https://archive-api.open-meteo.com/v1/archive` |
| Send Query Parameters | an |

| Parameter | Wert |
|---|---|
| `latitude` | `50.6817` |
| `longitude` | `10.9402` |
| `start_date` | `2026-03-18` |
| `end_date` | `2026-11-24` |
| `hourly` | `temperature_2m,relative_humidity_2m,surface_pressure` |
| `timezone` | `GMT` |

`timezone=GMT` liefert UTC-Zeiten, dieselbe Zeitbasis wie die Messwerte. Die Antwort enthält je Messgröße eine Liste. Für das Sternschema wird eine Zeile je Stunde benötigt.

### 10.2 Code in JavaScript

Language: JavaScript, Mode: Run Once for All Items.

```javascript
// Das Ergebnis des HTTP-Request-Nodes lesen (ein Item mit dem Block "hourly")
const hourly = $input.first().json.hourly;

// Liste der Zeitpunkte, z. B. "2026-03-18T00:00"
const zeiten = hourly.time;

// Hier sammeln wir die fertigen Zeilen
const zeilen = [];

// Schleife: für jeden Zeitpunkt (Position i) eine Zeile bauen
for (let i = 0; i < zeiten.length; i++) {
  zeilen.push({
    json: {
      // "T" durch Leerzeichen ersetzen und Sekunden anhängen -> "2026-03-18 00:00:00" (UTC)
      zeitpunkt: zeiten[i].replace('T', ' ') + ':00',
      // Wert an der gleichen Position i aus jeder Messliste
      aussentemperatur: hourly.temperature_2m[i],
      aussenfeuchte: hourly.relative_humidity_2m[i],
      luftdruck: hourly.surface_pressure[i]
    }
  });
}

// Zeilen an den nächsten Node weitergeben
return zeilen;
```

Das Zeitformat entspricht dem der Messwerte (`2026-03-18 09:00:00`). Fehlende Werte (`null`) bleiben leer und werden nicht ersetzt.

### 10.3 Convert to File und Upload

Convert to File: Delimiter `;`, Kopfzeile an, File Name `dim_wetter.csv`. Upload: File Name `dim_wetter.csv`.

### 10.4 Prüfung

- Erwartet ca. 6.050 Zeilen plus Kopfzeile (252 Tage x 24 Stunden).
- Erste Zeile `2026-03-18 00:00:00`, letzte Zeile `2026-11-24 23:00:00`.
- Das Archiv kann den jüngsten Tagen hinterherhinken. Leere Werte am Ende wären dann kein Fehler im Workflow. Ob und in welchem Umfang das zutrifft, ist am tatsächlichen Abruf zu prüfen.

---

## 11. Dimensionstabellen

Fünf Dimensionen werden direkt in n8n per Code-Node erzeugt, ohne externe Quelle. Der vollständige Code steht in der Workflow-JSON-Datei.

### 11.1 dim_lagerraum

Zuordnung der vier Räume zu den Home-Assistant-Sensoren.

| lagerraum_key | lagerraum_name | sensor_id_temperatur | sensor_id_luftfeuchte |
|---|---|---|---|
| 1 | Lagerraum 1 | `sensor.temperatur_und_feuchtigkeitssensor_001_temperature` | `sensor.temperatur_und_feuchtigkeitssensor_001_humidity` |
| 2 | Lagerraum 2 | `..._002_temperature` | `..._002_humidity` |
| 3 | Lagerraum 3 | `..._003_temperature` | `..._003_humidity` |
| 4 | Lagerraum 4 | `..._004_temperature` | `..._004_humidity` |

### 11.2 dim_produktgruppe

Soll-Bereiche für Temperatur und Luftfeuchte je Produktgruppe (Grundlage für die Ampelbewertung).

**Achtung: Die Werte sind Platzhalter-Annahmen (typische Richtwerte) und nicht fachlich geprüft.** Der Code-Node trägt dazu den Vermerk "Platzhalter-Annahme, fachlich pruefen" in der Spalte `quelle`. Vor der Auswertung durch belastbare Vorgaben ersetzen und die Quelle angeben.

| key | produktgruppe_name | temp_min_c | temp_max_c | feuchte_min_pct | feuchte_max_pct | toleranz_temp_c | toleranz_feuchte_pct |
|---|---|---|---|---|---|---|---|
| 1 | Elektronik und Bauteile | 15 | 25 | 30 | 60 | 3 | 5 |
| 2 | Papier und Verpackung | 18 | 24 | 40 | 55 | 2 | 5 |
| 3 | Lebensmittel trocken | 10 | 20 | 30 | 60 | 3 | 5 |
| 4 | Textilien | 15 | 25 | 40 | 60 | 3 | 5 |
| 5 | Holz und Holzprodukte | 15 | 25 | 45 | 65 | 3 | 5 |
| 6 | Metall- und Maschinenteile | 10 | 30 | 20 | 50 | 3 | 5 |

Die Zuordnung, welche Produktgruppe in welchem Lagerraum liegt, ist nicht Teil der n8n-Dateien. Sie ist im Power-BI-Modell festgelegt (siehe Kapitel 12) und Grundlage der Ampelbewertung je Raum.

### 11.3 dim_datum

Eine Zeile je Kalendertag von 2026-03-18 bis 2026-11-24 (252 Tage). Das entspricht dem Zeitraum der Messwerte.

| Spalte | Inhalt |
|---|---|
| `datum_key` | Datum im Format `JJJJ-MM-TT` |
| `jahr`, `monat_nr`, `tag` | Zahlen |
| `monat_name` | Deutscher Monatsname ohne Umlaut (`Maerz`) |
| `kalenderwoche` | ISO-Kalenderwoche |
| `wochentag_nr` | Montag = 1 bis Sonntag = 7 |
| `wochentag_name` | `Montag` bis `Sonntag` |
| `ist_wochenende` | `true` für Samstag und Sonntag |
| `jahreszeit` | Meteorologisch: Frühling (März bis Mai), Sommer (Juni bis August), Herbst (September bis November), Winter (Dezember bis Februar), geschrieben ohne Umlaut (`Fruehling`) |

Start- und Enddatum sind im Code fest eingetragen. Ändert sich der Zeitraum, müssen sie im Node `Code dim_datum` angepasst werden.

### 11.4 dim_zeit

24 Zeilen, eine je Stunde.

| Spalte | Inhalt |
|---|---|
| `stunde_key` | 0 bis 23 |
| `uhrzeit` | `00:00` bis `23:00` |
| `schicht` | `Frueh`, `Spaet`, `Nacht` |
| `schicht_nr` | 1, 2, 3 |

**Annahme Schichtmodell (nicht belegt):** Früh 06 bis 13 Uhr, Spät 14 bis 21 Uhr, Nacht 22 bis 05 Uhr. Gegebenenfalls an die tatsächlichen Schichten anpassen.

### 11.5 dim_ampelstatus

| ampel_key | ampel_status | farbe_hex | bedeutung |
|---|---|---|---|
| 1 | Gruen | `#2E7D32` | Messwert innerhalb des Soll-Bereichs |
| 2 | Gelb | `#F9A825` | Messwert außerhalb Soll, innerhalb Toleranz |
| 3 | Rot | `#C62828` | Messwert außerhalb der Toleranz |
| 4 | Ausfall | `#9E9E9E` | Kein Messwert (Sensorausfall) |

Die Tabelle enthält nur die Stufen. Die Bewertungslogik (Vergleich Messwert gegen Soll und Toleranz) ist im Workflow nicht enthalten und wird im Datenmodell umgesetzt.

---

## 12. Datenmodell in Power BI

Die CSV-Dateien aus dem Ordner `input` werden in Power BI importiert. Das Datenmodell ist in Power BI umgesetzt, die Dashboards sind erstellt. Die Tabelle zeigt die Beziehungen, wie sie aus den Spalten der CSV-Dateien abgeleitet wurden. Weicht das fertige Modell davon ab, ist die Tabelle entsprechend anzupassen.

| Von (Fakt) | Nach (Dimension) | Hinweis |
|---|---|---|
| `lagerraeume` | `dim_lagerraum[lagerraum_name]` | Viele zu eins, ohne Umformung möglich |
| `zeitpunkt` (Datumsteil) | `dim_datum[datum_key]` | Datumsteil in Power Query als eigene Spalte ableiten, beide Spalten als Datum typisieren |
| `zeitpunkt` (Stundenteil) | `dim_zeit[stunde_key]` | Stunde (0 bis 23) als eigene Spalte ableiten |
| `zeitpunkt` | `dim_wetter[zeitpunkt]` | `dim_wetter` hat genau eine Zeile je Stunde |
| (berechnet) | `dim_ampelstatus[ampel_key]` | Spalte oder Measure aus Soll- und Toleranzwerten |

Hinweise:

- **Zahlenformat:** Die CSV-Dateien verwenden den Punkt als Dezimaltrenner (`41.15`). Bei deutscher Spracheinstellung Spalten über "Typ ändern mit Gebietsschema" und Englisch (USA) einlesen, sonst werden Werte falsch gelesen.
- **Zeitzone:** Messwerte und Wetterdaten sind UTC. Wird auf lokale Zeit (Europe/Berlin) umgerechnet, muss das für beide Tabellen gleich geschehen. Die Schichtzuordnung in `dim_zeit` ergibt nur auf lokaler Zeit fachlich Sinn.
- **Datumsbereich:** Nach der Umrechnung fällt die letzte Wetterstunde (24.11. 23:00 UTC) auf den 25.11. und liegt dann außerhalb von `dim_datum`. Entweder den Enddatumswert im Node `Code dim_datum` um einen Tag verlängern oder die Stunde filtern.
- **Lücken:** Die Messwerte haben je Sensorreihe zwei Lücken (siehe Abschnitt 3.5). Die Ampelstufe `Ausfall` ist dafür vorgesehen.

---

## 13. Workflow-JSON im Repository

Der Workflow wurde aus n8n exportiert (Workflow > Download) und liegt als Datei `Datenexport_Wetterdatenexport_mit_Dim_Tabellen.json` vor. Import in eine andere Instanz: Workflow > Import from File. Danach das Google-Drive-Credential neu verbinden und den Zielordner im Upload-Node neu auswählen.

Der Workflow ist beim Export **nicht aktiviert** (`active: false`) und wird manuell gestartet.

Vor dem Hochladen auf GitHub in der JSON-Datei prüfen:

| Eintrag | Inhalt | Empfehlung |
|---|---|---|
| `meta.instanceId` | Kennung der n8n-Instanz | Entfernen oder durch Platzhalter ersetzen |
| `folderId` (in den Upload-Nodes) | Kennung des Drive-Ordners | Durch Platzhalter ersetzen |
| `credentials` | Interne ID und Name des Credentials | Enthält keine Zugangsdaten, nur einen Verweis. Zur Sicherheit ebenfalls ersetzen |

Client-ID, Client-Secret und Tokens sind nicht in der Exportdatei enthalten.

---

## 14. Fehlerbehebung

| Meldung | Ursache | Lösung |
|---|---|---|
| `Access to the file is not allowed` im Datei-Node | Ordner nicht freigegeben, Variable nicht im Container | `N8N_RESTRICT_FILE_ACCESS_TO: /files` im DSM-Projekt setzen, Projekt neu erstellen, Pfad beginnt mit `/files` |
| Rote Unterringelung im YAML-Editor | Falsches Format im `environment:`-Block (Bindestrich und `=`) | `SCHLÜSSEL: Wert` mit gleicher Einrückung wie die anderen Variablen |
| Google lehnt die Redirect-URI ab | `http://<NAS-IP>:5678/...` ist für Google ungültig | HTTPS-Adresse einrichten (Abschnitt 5), `N8N_EDITOR_BASE_URL` setzen |
| "App nicht überprüft / nur Tester haben Zugriff" | Konto nicht als Testnutzer eingetragen | Zielgruppe > Testnutzer > Konto eintragen |
| `Error: Unauthorized`, "Failed to connect" | Client-Secret falsch kopiert oder n8n über falsche Adresse geöffnet | Neues Client-Secret erzeugen und komplett neu einfügen, n8n nur über `https://<DEINE-DOMAIN>` verwenden |
| `403 Forbidden`, "granted scopes do not give access" | Drive-Berechtigung im Zustimmungsfenster nicht erteilt | Zugriff entziehen (myaccount.google.com/connections), Login wiederholen, alle Berechtigungen anhaken |
| `Parent Drive` / `Parent Folder` is required | Pflichtfelder im Drive-Node leer | My Drive und Zielordner wählen (setzt funktionierendes Credential voraus) |
| Zugang bricht nach etwa einer Woche ab | App im Teststatus | Zielgruppe > Status veröffentlichen |

---

## 15. Sicherheitshinweise

n8n ist mit dieser Konfiguration aus dem Internet erreichbar.

- Starkes Passwort für den n8n-Besitzer-Account.
- In DSM: 2-Faktor-Authentifizierung aktivieren, das Konto `admin` deaktivieren.
- Nach der einmaligen Google-Anmeldung bleibt das Token gespeichert. Port 443 am Router kann geschlossen werden, wenn n8n nur im Heimnetz gebraucht wird. Port 80 bleibt für die Zertifikatserneuerung offen. Nach dem Schließen den Workflow einmal erneut ausführen.
- Nicht ins Repository: Client-Secret, `N8N_ENCRYPTION_KEY`, Datenbank-Passwörter, die externe IP-Adresse, die produktiven CSV-Dateien.

---

## 16. Prüfliste

- [ ] CSV mit 47.796 Zeilen in `/volume1/docker/n8n/files` abgelegt (`Lagerraum_Messwerte.csv`)
- [ ] DSM-Projekt mit `N8N_RESTRICT_FILE_ACCESS_TO` und Volume `/files` neu erstellt
- [ ] n8n über `https://<DEINE-DOMAIN>` erreichbar (Test per Mobilfunk)
- [ ] Google-Drive-API aktiviert, Testnutzer eingetragen, App veröffentlicht
- [ ] Credential "Account connected", Ordnerliste im Drive-Node lädt
- [ ] Workflow-JSON importiert, Credential und Zielordner neu gewählt
- [ ] Workflow ausgeführt: alle 7 Dateien im Drive-Ordner `input`
- [ ] `Fact_Lagerraum_Messwerte.csv`: 47.796 Zeilen, Spalten korrekt
- [ ] `dim_wetter.csv`: ca. 6.050 Zeilen, Zeitraum 18.03. bis 24.11.2026 (UTC) geprüft
- [ ] Dimensionen: 4 / 6 / 252 / 24 / 4 Zeilen (Lagerraum, Produktgruppe, Datum, Zeit, Ampelstatus)
- [ ] Platzhalterwerte in `dim_produktgruppe` und das Schichtmodell in `dim_zeit` fachlich bestätigt oder ersetzt
- [x] Zuordnung Produktgruppe zu Lagerraum festgelegt (im Power-BI-Modell)
- [x] Beziehungen in Power BI aufgebaut, Dashboards erstellt
