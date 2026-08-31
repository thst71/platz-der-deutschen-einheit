# Städte-Projekt: Platz der Deutschen Einheit Finder

Ein Python-basiertes Werkzeug zur automatisierten Recherche und Lokalisierung von Plätzen, Straßen und Orten mit dem Namen **„Platz der Deutschen Einheit“** in deutschen Städten über die **Google Places Text Search API**.

Das Projekt liest eine CSV-Datei mit Städtenamen und Einwohnerzahlen ein, fragt für jede Stadt die Google Places API ab und exportiert die Ergebnisse in eine neue, zeitgestempelte CSV-Datei.

---

## Inhaltsverzeichnis

- [Überblick & Evolution](#überblick--evolution)
- [Unterschiede der Skript-Versionen](#unterschiede-der-skript-versionen)
  - [find-places.py (Version 1)](#find-placespy-version-1---basisversion)
  - [find-places-v2.py (Version 2)](#find-places-v2py-version-2---standardbibliothek--adressvalidierung)
  - [find-places-v3.py (Version 3)](#find-places-v3py-version-3---formatierte-ortsnachweise)
  - [find-places-v4.py (Version 4 – Empfohlen)](#find-places-v4py-version-4---fuzzy-matching--score-analyse-empfohlen)
- [Übersichtstabelle der Versionen](#übersichtstabelle-der-versionen)
- [Voraussetzungen](#voraussetzungen)
- [Installation & Einrichtung](#installation--einrichtung)
- [API-Schlüssel Konfiguration](#api-schlüssel-konfiguration)
- [Nutzung / Ausführung](#nutzung--ausführung)
- [CSV-Datenstrukturen](#csv-datenstrukturen)
  - [Eingabeformat](#eingabeformat)
  - [Ausgabeformate im Vergleich](#ausgabeformate-im-vergleich)
- [Lizenz](#lizenz)

---

## Überblick & Evolution

Das Projekt entstand iterativ, um bei der automatischen Abfrage von Orten über die Google Maps / Places API eine stetig höhere Ergebnisqualität und präzisere Datenaufbereitung zu erzielen:

1. **find-places.py**: Erste Machbarkeitsversion mit dem Drittanbieter-Modul `requests`.
2. **find-places-v2.py**: Entfernung externer Abhängigkeiten (nur noch Python-Standardbibliothek `urllib`) und Einführung einer Adressvalidierung gegen die Zielstadt.
3. **find-places-v3.py**: Ausgabe mit lesbaren Ortsbezeichnungen vor den Google Maps Links (`"Name" [URL]`).
4. **find-places-v4.py**: Textähnlichkeitsanalyse (Fuzzy Matching via `difflib`) zur Bewertung der Treffergenauigkeit sowie Einführung einer dedizierten `Match_Score`-Spalte.

---

## Unterschiede der Skript-Versionen

### `find-places.py` (Version 1 - Basisversion)
- **Abhängigkeiten**: Benötigt die externe Bibliothek `requests` (`pip install requests`).
- **Suchanfrage**: Baut die Abfrage im Format `Platz der Deutschen Einheit, {Stadt}` auf.
- **Keine Adressvalidierung**: Alle von Google zurückgegebenen Ergebnisse mit einer `place_id` werden ungeprüft übernommen. Dadurch können bei Städten ohne eigenen Platz der Deutschen Einheit auch Ergebnisse aus umliegenden oder andersnamigen Städten in der CSV landen (False Positives).
- **Link-Format**: Reiner Google Maps URL-Link (`https://www.google.com/maps/place/?q=place_id:{place_id}`).
- **CSV-Spalten**: `Stadt, Einwohner, Google_Maps_Link_1, Google_Maps_Link_2, ...`

### `find-places-v2.py` (Version 2 - Standardbibliothek & Adressvalidierung)
- **Abhängigkeiten**: Vollständig frei von externen Paketen. Nutzt ausschließlich Standardbibliotheksmodule (`urllib.request`, `urllib.parse`, `json`).
- **Suchanfrage**: Präzisierte Query `Platz der Deutschen Einheit in {Stadt}`, explizite Angabe von `language=de` und Setzen eines `User-Agent`-Headers.
- **Adressvalidierung**: Filtert Ergebnisse heraus, deren `formatted_address` den Namen der Zielstadt nicht enthält (`base_city.lower() in address.lower()`). Dadurch werden irrelevante Treffer aus Nachbarregionen effektiv eliminiert.
- **Link-Format**: Reiner Google Maps URL-Link (`https://www.google.com/maps/place/?q=place_id:{place_id}`).
- **CSV-Spalten**: `Stadt, Einwohner, Google_Maps_Link_1, Google_Maps_Link_2, ...`

### `find-places-v3.py` (Version 3 - Formatierte Ortsnachweise)
- **Abhängigkeiten**: Standardbibliothek (`urllib`, `json`).
- **Suchanfrage & Validierung**: Identisch zu Version 2.
- **Formatierte Ausgabe**: Statt nur der URL wird der von der API gelieferte Ortsname mit dem Link kombiniert:
  ```text
  "<Name des Ortes>" [https://www.google.com/maps/place/?q=place_id:...]
  ```
- **CSV-Header**: Umbenennung der Treffer-Spalten von `Google_Maps_Link_i` zu `Ort_Link_i`:
  `Stadt, Einwohner, Ort_Link_1, Ort_Link_2, ...`

### `find-places-v4.py` (Version 4 - Fuzzy Matching & Score-Analyse, Empfohlen)
- **Abhängigkeiten**: Standardbibliothek inkl. `difflib.SequenceMatcher`.
- **Textähnlichkeitsbewertung**: Berechnet für jedes Ergebnis die Ähnlichkeit zwischen dem Zielnamen (`"Platz der Deutschen Einheit"`) und dem tatsächlichen Namen des gefundenen Ortes (`place_name`) auf einer Skala von `0.0000` (keine Übereinstimmung) bis `1.0000` (exakte Übereinstimmung).
- **Formatierte Ausgabe mit Score-Präfix**:
  ```text
  [Score: 1.0000] "Platz der Deutschen Einheit" [https://www.google.com/maps/place/?q=place_id:...]
  ```
- **Neue Spalte `Match_Score`**:
  - Ermittelt den höchsten Ähnlichkeitswert (`best_score`) pro Stadt und speichert ihn in einer eigenen CSV-Spalte.
  - Ermöglicht direktes Sortieren und Filtern in Tabellenkalkulationen (z. B. Excel, LibreOffice, Pandas), um Städte mit echtem Treffer (`1.0000`), abweichenden Namen (`0.7727` für z. B. „Platz der Einheit“) oder reinen Ausweichtreffern (`< 0.5000`) zu unterscheiden.
- **CSV-Header**: `Stadt, Einwohner, Match_Score, Ort_Link_1, Ort_Link_2, ...`

---

## Übersichtstabelle der Versionen

| Merkmal / Skript | `find-places.py` (v1) | `find-places-v2.py` (v2) | `find-places-v3.py` (v3) | `find-places-v4.py` (v4) |
| :--- | :--- | :--- | :--- | :--- |
| **Externe Abhängigkeiten** | `requests` | *Keine (Standardlib)* | *Keine (Standardlib)* | *Keine (Standardlib)* |
| **HTTP-Client** | `requests.get()` | `urllib.request` | `urllib.request` | `urllib.request` |
| **Suchquery** | `..., {Stadt}` | `... in {Stadt}` (`lang=de`) | `... in {Stadt}` (`lang=de`) | `... in {Stadt}` (`lang=de`) |
| **Adress-Filterung** | ❌ Keine | ✅ Stadtname in Adresse | ✅ Stadtname in Adresse | ✅ Stadtname in Adresse |
| **Link-Format** | Nur URL | Nur URL | `"<Name>" [<URL>]` | `[Score: X.XXXX] "<Name>" [<URL>]` |
| **Ähnlichkeitsscore** | ❌ Nein | ❌ Nein | ❌ Nein | ✅ Score pro Treffer + `Match_Score`-Spalte |
| **CSV-Header-Struktur** | `Stadt, Einwohner, Google_Maps_Link_1...` | `Stadt, Einwohner, Google_Maps_Link_1...` | `Stadt, Einwohner, Ort_Link_1...` | `Stadt, Einwohner, Match_Score, Ort_Link_1...` |

---

## Voraussetzungen

- **Python 3.10** oder neuer
- Ein aktiver **Google Maps API-Schlüssel** mit aktivierter **Places API** (insb. Text Search API).
- Für `find-places.py` (v1): Paket `requests` (`pip install requests`). Die Versionen `v2`, `v3` und `v4` benötigen keine zusätzlichen Pakete.

---

## Installation & Einrichtung

1. **Repository klonen oder Verzeichnis öffnen**:
   ```bash
   cd städte-projekt
   ```

2. **(Optional) Virtuelle Umgebung erstellen**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **(Nur bei Verwendung von v1)** `requests` installieren:
   ```bash
   pip install requests
   ```

---

## API-Schlüssel Konfiguration

Der Google Maps API-Schlüssel kann auf zwei Arten übergeben werden:

1. **Über eine Umgebungsvariable (empfohlen)**:
   ```bash
   export GOOGLE_MAPS_API_KEY="DEIN_API_SCHLUESSEL"
   ```

2. **Direkt als Kommandozeilen-Argument**:
   ```bash
   python3 find-places-v4.py städte-einwohner.csv --api-key "DEIN_API_SCHLUESSEL"
   ```

---

## Nutzung / Ausführung

Jedes Skript erwartet als ersten Parameter den Pfad zu einer Eingabe-CSV-Datei.

### Empfohlene Ausführung mit Version 4:
```bash
python3 find-places-v4.py städte-einwohner.csv
```

### Ausführung früherer Versionen:
```bash
# Version 1 (benötigt requests)
python3 find-places.py städte-einwohner.csv

# Version 2
python3 find-places-v2.py städte-einwohner.csv

# Version 3
python3 find-places-v3.py städte-einwohner.csv
```

Die Ausgabe wird automatisch in einer neuen Datei im Format `<Eingabedatei>_YYYYMMDD_HHMMSS.csv` gespeichert (z. B. `städte-einwohner_20260831_213548.csv`).

---

## CSV-Datenstrukturen

### Eingabeformat

Die Eingabedatei muss mindestens die Spalten `Stadt` und `Einwohner` enthalten:

```csv
Stadt,Einwohner
Berlin,3700577
Hamburg,1869473
München,1505036
Köln,1025523
Frankfurt am Main,760656
```

### Ausgabeformate im Vergleich

#### Ausgabe von `find-places.py` und `find-places-v2.py`:
```csv
Stadt,Einwohner,Google_Maps_Link_1,Google_Maps_Link_2
Hamburg,1869473,https://www.google.com/maps/place/?q=place_id:ChIJteZe9AaPsUcR51ZS989I3JI,
```

#### Ausgabe von `find-places-v3.py`:
```csv
Stadt,Einwohner,Ort_Link_1,Ort_Link_2
Hamburg,1869473,"""Platz der Deutschen Einheit"" [https://www.google.com/maps/place/?q=place_id:ChIJteZe9AaPsUcR51ZS989I3JI]",
```

#### Ausgabe von `find-places-v4.py` (Empfohlen):
```csv
Stadt,Einwohner,Match_Score,Ort_Link_1,Ort_Link_2
Hamburg,1869473,1.0000,"[Score: 1.0000] ""Platz der Deutschen Einheit"" [https://www.google.com/maps/place/?q=place_id:ChIJteZe9AaPsUcR51ZS989I3JI]",
Berlin,3700577,0.6222,"[Score: 0.6222] ""Flagge der Einheit"" [https://www.google.com/maps/place/?q=place_id:ChIJL_feWMdRqEcRkc3Z5AcVVD0]","[Score: 0.5778] ""Platz der Republik"" [...]"
```

---

## Lizenz

Dieses Projekt ist unter der **GNU General Public License Version 2 (GPLv2)** lizenziert. Weitere Details finden sich in der beiliegenden Datei [LICENSE.TXT](LICENSE.TXT).
