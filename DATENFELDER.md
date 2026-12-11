# Datenfelder

[Regeln](#regeln) · [Stellen](#stellen)  
[Importanleitung](IMPORT.md) · [Prüfanleitung](PRUEFEN.md)

## Regeln

Die Tabelle zeigt den vereinbarten Aufbau für neue Regel-Datensätze. Unbekannte Angaben bleiben leer. Nur die interne Dokument-ID und redaktionell vergebene Themen brauchen keinen Beleg. `art` wird aus dem Regeltyp abgeleitet.

**Stand:** Das ist die neue Lesefassung. Bis zur technischen Umstellung bleiben das bisherige Speicherformat mit `feldbelege` und der GitHub-Check unverändert. Die unten aufklappbare Feldliste ist maßgeblich für Importe. Bestehende Anfrage-Daten werden nicht gelöscht.

Pfeile zeigen, welche Angaben zusammengehören. Bei **Liste** wird der eingerückte Block einmal pro Eintrag wiederholt. Die Pfeile selbst gehören nicht ins YAML.

| Datenfeld | Was kommt rein? |
| --- | --- |
| **`titel`** | Wortlaut des Titels |
| ↳ `fundstelle` | Link zum Original oder zur Namensliste |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo der Titel steht, z. B. „Seite 1, Überschrift“ |
| **`regeltyp`** | Dokumenttyp, z. B. `rahmendienstvereinbarung` |
| ↳ `fundstelle` | Link zur Quelle, die den Typ belegt. Kann dieselbe wie beim Titel sein. |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Woran der Typ erkennbar ist |
| **`sprache`** | Sprache des Dokuments, z. B. `de` |
| ↳ `fundstelle` | Link zum Dokument, an dem die Sprache geprüft wurde |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Z. B. „Der Haupttext ist auf Deutsch.“ |
| **`bereitgestellt_von`** | `bs…`-ID der bereitstellenden Stelle. Das sagt nicht, für wen die Regel gilt. |
| ↳ `fundstelle` | Link zur Veröffentlichung oder zur Nachricht mit dem bereitgestellten Dokument |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wie die Bereitstellung erkennbar ist |
| `dokument_id` | Eindeutige interne `r…`-ID, passend zum Ordnernamen. **Kein Beleg nötig.** |
| **`gilt_fuer`** | **Liste:** Ein Eintrag pro `bs…`-ID, für die die Regel direkt gilt. |
| ↳ `fundstelle` | Link zum Beleg für die jeweilige Stelle, z. B. zum Geltungsabschnitt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Warum die Stelle erfasst ist |
| **`gilt_nicht_fuer`** | **Optionale Liste:** Ein Eintrag pro `bs…`-ID, die die Regel ausdrücklich ausnimmt. |
| ↳ `fundstelle` | Link zum Beleg für die jeweilige Ausnahme |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Warum die Stelle ausgenommen ist |
| **`tarifgebiet`** | **Liste:** Ein Eintrag pro räumlichem Tarifgebiet laut Vertrag. |
| ↳ `fundstelle` | Link zur Quelle, die das jeweilige Tarifgebiet belegt, z. B. zur Klausel im Original. |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo das Gebiet genannt ist und welche räumlichen Einschränkungen die Quelle nennt. |
| **`unterzeichnet_am`** | Datum der Unterzeichnung (`JJJJ-MM-TT`) |
| ↳ `fundstelle` | Link zur Quelle mit dem Unterzeichnungsdatum |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo das Datum steht, z. B. „Letzte Seite, über den Unterschriften“ |
| **`inkrafttreten`** | Beginn der Geltung (`JJJJ-MM-TT`), nicht automatisch das Unterzeichnungsdatum |
| ↳ `fundstelle` | Link zur Quelle, die den Beginn der Geltung belegt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo der Beginn steht, z. B. „§ 12 Abs. 1“ |
| **`gueltig_bis`** | Belegtes Ende der Geltung (`JJJJ-MM-TT`). Ein Kündigungstermin allein reicht nicht. |
| ↳ `fundstelle` | Link zur Befristung, Aufhebung oder sonstigen Quelle für das Ende |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Warum die Geltung an diesem Datum endet |
| **`heutige_geltung`** | Gilt noch oder gilt nicht mehr. Ohne Beleg bleibt das Feld leer; die Anzeige lautet „Nicht geprüft“. |
| ↳ `fundstelle` | Link zum Beleg für den Status genau dieser Fassung |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Was die Quelle bestätigt |
| **`volltext`** | Transkribierter Wortlaut des Hauptdokuments in Markdown |
| ↳ `fundstelle` | Link zum Original der erfassten Fassung, auch wenn noch keine Transkription vorliegt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Was transkribiert oder nur verlinkt ist |
| ↳ `link_zum_dokument_im_repo` | Optional: Dateiname der vorhandenen PDF-Kopie in `dokumente/`, z. B. `original.pdf` |
| ↳ `transkriptionsstatus` | `nicht_transkribiert`, `teilweise` oder `vollstaendig`. Gilt nur für das Hauptdokument. |
| **`anlagen`** | **Liste:** Ein eigener Eintrag pro Anlage, in der Reihenfolge des Originals. |
| ↳ `bezeichnung` | Bezeichnung laut Original, z. B. „Anlage 1: Antragsformular“ |
| ↳ `fundstelle` | Link zum Original dieser Anlage |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Z. B. „Vordruck, nur verlinkt“ oder „Im Hauptdokument genannt, liegt nicht vor“ |
| ↳ `link_zum_dokument_im_repo` | Optional: Dateiname der vorhandenen PDF-Kopie dieser Anlage in `dokumente/`, z. B. `anlage-1.pdf` |
| ↳ `transkriptionsstatus` | Derselbe Status wie beim Volltext, aber nur für diese Anlage |
| **`verwandte_themen`** | **Liste:** Redaktionelle Schlagwörter, z. B. „Homeoffice“ oder „Datenschutz“. **Kein Beleg nötig.** |
| **`ersetzt`** | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer abgelösten Regel. |
| ↳ `fundstelle` | Link zur Quelle, die die Ablösung nennt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo die Ablösung steht |
| **`ersetzt_durch`** | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer Nachfolgeregel. |
| ↳ `fundstelle` | Link zur Quelle, die die Nachfolgeregel nennt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo steht, dass die neuere Regel diese Regel ablöst |

### Hinweise zur Anwendung

- **Geltung:** Die Website soll die belegten weiteren Stellen beim Regeltyp ergänzen und danach die Ausnahmen dieser Regel abziehen. Bloße Unterstellung oder ein passendes Tarifgebiet belegen nicht, dass die Regel für eine Stelle gilt.
- **Original und Kopie:** Bei FragDenStaat führt die Fundstelle zur Vorschau, nicht zum Direktdownload. Für eine vorhandene PDF-Kopie in `dokumente/` reicht im Feld `link_zum_dokument_im_repo` der Dateiname. Bilder liegen in `bilder/` und werden nur im Markdown-Transkript eingebunden.
- **Fehlende Anlage:** Fundstelle und Abrufdatum der Anlage bleiben leer. In der Bemerkung kann die Stelle im Hauptdokument stehen, an der die Anlage genannt wird. Anfragen sind nicht Teil des vorgeschlagenen Regel-Datensatzes.

<details>
<summary>Aktives Speicherformat und Feldliste für GitHub</summary>

## Stellen

Einrückung und Pfeile zeigen, welche Felder zusammengehören. Bei **Liste** wird der eingerückte Block einmal pro Eintrag wiederholt. Die Pfeile selbst gehören nicht ins YAML. Bei FragDenStaat und Wikidata bleiben die Originalschlüssel erhalten; `letzter_abgleich` ist unser eigenes Feld.

| Datenfeld | Was kommt rein? |
| --- | --- |
| `stellen_id` | Unsere eindeutige `bs…`-ID. Kein Beleg nötig. |
| **`name`** | Name, den Betriebsregeln anzeigt |
| ↳ `fundstelle` | Link zur Quelle, die den Namen belegt |
| ↳ `abrufdatum` | Datum des Abrufs |
| ↳ `bemerkung` | Wo der Name steht oder warum diese Namensform gewählt wurde |
| **`fragdenstaat`** | Angaben aus der FragDenStaat-Behördenliste |
| ↳ `id` | Numerische Behörden-ID. Den FragDenStaat-Profillink erzeugen wir daraus. |
| ↳ `name` | Name laut FragDenStaat |
| ↳ `address` | Anschrift als Text |
| ↳ `url` | Website der Stelle selbst |
| ↳ `email` | Öffentliches Funktionspostfach, falls hinterlegt |
| ↳ `jurisdiction` | Zuständigkeit laut FragDenStaat |
| ↳ `laws` | Verweise auf zugeordnete Informationszugangsregeln |
| ↳ `parent` | API-Link zur übergeordneten Stelle, falls hinterlegt |
| ↳ `wikidata_item` | Verknüpfter Wikidata-Eintrag, falls hinterlegt |
| ↳ `letzter_abgleich` | Datum unseres letzten erfolgreichen Abgleichs |
| **`wikidata`** | Angaben aus Wikidata |
| ↳ `id` | Wikidata-Q-ID |
| ↳ `P31` | Stellenart, z. B. Schule, Unternehmen oder Gewerkschaft |
| ↳ `P1454` | Rechtsform, z. B. GmbH oder eingetragener Verein |
| ↳ `P749` | Übergeordnete Organisation |
| ↳ `P127` | Eigentümer |
| ↳ `P797` | Aufsichtsbehörde |
| ↳ `P159` | Sitz der Stelle |
| ↳ `P6744` | FragDenStaat-ID laut Wikidata, zum Rückabgleich |
| ↳ `letzter_abgleich` | Datum unseres letzten erfolgreichen Abgleichs |
| **`regeltypen`** | **Liste:** ein Eintrag pro belegtem Regeltyp, der für diese Stelle selbst gilt |
| ↳ `regeltyp` | Z. B. `dienstvereinbarung` oder `rahmendienstvereinbarung` |
| ↳ `fundstelle` | Beleg dafür, dass dieser Typ für die Stelle gilt |
| ↳ `abrufdatum` | Datum des Abrufs dieses Belegs |
| ↳ `bemerkung` | Was der Beleg zeigt |
| ↳ **`namensliste`** | Block direkt unter diesem Regeltyp |
| │ ↳ `status` | `vollstaendig`, `teilweise` oder `unbekannt`. Gemeint sind Titel, nicht Volltexte. |
| │ ↳ `fundstelle` | Link zur Liste oder Antwort, die den Titelstand belegt |
| │ ↳ `abrufdatum` | Wann wir die Fundstelle geöffnet haben |
| │ ↳ `eingegangen_am` | Wann die Liste angekommen ist, falls bekannt |
| │ ↳ `bemerkung` | Z. B. welche Titel fehlen oder welchen Stand die Liste abbildet |
| │ ↳ **`anfragen`** | Optionale **Liste:** ein Eintrag pro Anfrage zu dieser Namensliste |
| │  ↳ `url` | Link zur Anfrage |
| │  ↳ `reaktion` | Z. B. Liste geliefert, Eingrenzung erbeten, Kosten angekündigt, abgelehnt. Sichtbar in Redaktion und GitHub-Markdown, nicht auf der öffentlichen Website. |
| │  ↳ `antwort` | Link zur konkreten Antwort als Beleg |
| ↳ **`gilt_auch_fuer`** | Optionale **Liste:** ein Eintrag pro weiterer Stelle |
|   ↳ `stellen_id` | Genau eine weitere `bs…`-ID pro Eintrag |
|   ↳ `fundstelle` | Beleg, dass dieser Regeltyp auch für diese Stelle gilt |
|   ↳ `abrufdatum` | Datum des Abrufs dieses Belegs |
|   ↳ `bemerkung` | Warum diese weitere Stelle erfasst ist |
| **`tarifbereiche`** | Optionale **Liste:** ein Eintrag pro belegter Zuordnung. Kein zusätzliches Branchen- oder Tarifgebietsfeld bei der Stelle. |
| ↳ `tarifbereich` | Z. B. „Metall- und Elektroindustrie in Bayern“ |
| ↳ `fundstelle` | Beleg für die Zuordnung der Stelle zu diesem Tarifbereich |
| ↳ `abrufdatum` | Datum des Abrufs |
| ↳ `bemerkung` | Warum die Zuordnung passt, ggf. für welchen Standort |

<details>
<summary>Aktive Feldliste für GitHub (nicht löschen)</summary>

