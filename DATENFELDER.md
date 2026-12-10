# Datenfelder

[Regeln](#regeln) · [Stellen](#stellen)  
[Importanleitung](IMPORT.md) · [Prüfanleitung](PRUEFEN.md)

## Regeln

Die Tabelle zeigt den vereinbarten Aufbau für neue Regel-Datensätze. Unbekannte Angaben bleiben leer. Nur die interne Dokument-ID und redaktionell vergebene Themen brauchen keinen Beleg. `art` wird aus dem Regeltyp abgeleitet.

**Stand:** Das ist die neue Lesefassung. Bis zur technischen Umstellung bleiben das bisherige Speicherformat mit `feldbelege` und der GitHub-Check unverändert. Die unten aufklappbare Feldliste ist maßgeblich für Importe. Bestehende Anfrage-Daten werden nicht gelöscht.

### Titel, Regeltyp, Sprache und Bereitstellung

| Datenfeld | Was kommt rein? |
| --- | --- |
| `titel` | Wortlaut des Titels |
| `titel.fundstelle` | Link zum Original oder zur Namensliste |
| `titel.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `titel.bemerkung` | Wo der Titel steht, z. B. „Seite 1, Überschrift“ |
| `regeltyp` | Dokumenttyp, z. B. `rahmendienstvereinbarung` |
| `regeltyp.fundstelle` | Link zur Quelle, die den Typ belegt. Kann dieselbe wie beim Titel sein. |
| `regeltyp.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `regeltyp.bemerkung` | Woran der Typ erkennbar ist |
| `sprache` | Sprache des Dokuments, z. B. `de` |
| `sprache.fundstelle` | Link zum Dokument, an dem die Sprache geprüft wurde |
| `sprache.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `sprache.bemerkung` | Z. B. „Der Haupttext ist auf Deutsch.“ |
| `bereitgestellt_von` | `bs…`-ID der bereitstellenden Stelle. Das sagt nicht, für wen die Regel gilt. |
| `bereitgestellt_von.fundstelle` | Link zur Veröffentlichung oder zur Nachricht mit dem bereitgestellten Dokument |
| `bereitgestellt_von.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `bereitgestellt_von.bemerkung` | Wie die Bereitstellung erkennbar ist |
| `dokument_id` | Eindeutige interne `r…`-ID, passend zum Ordnernamen. **Kein Beleg nötig.** |

### Für welche Stellen gilt die Regel?

Die Website ergänzt die beim Regeltyp der Stelle **belegt** hinterlegten weiteren Stellen. Danach zieht sie die Ausnahmen dieser einzelnen Regel ab. Die Liste bei der Stelle bleibt unverändert. Bloße Unterstellung reicht nicht als Beleg.

| Datenfeld | Was kommt rein? |
| --- | --- |
| `gilt_fuer` | Liste der `bs…`-IDs, für die die Regel direkt gilt |
| `gilt_fuer.fundstelle` | Link zum Beleg für die jeweilige Stelle, z. B. zum Geltungsabschnitt |
| `gilt_fuer.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `gilt_fuer.bemerkung` | Warum die Stelle erfasst ist |
| `gilt_nicht_fuer` | Optionale Liste der `bs…`-IDs, die diese Regel vollständig ausnimmt, obwohl sie sonst erfasst wären |
| `gilt_nicht_fuer.fundstelle` | Link zum Beleg für die jeweilige Ausnahme |
| `gilt_nicht_fuer.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `gilt_nicht_fuer.bemerkung` | Warum die Stelle ausgenommen ist |

### Tarifgebiet bei Tarifverträgen

| Datenfeld | Was kommt rein? |
| --- | --- |
| `tarifgebiet` | Räumlicher Geltungsbereich laut Tarifvertrag. Bei mehreren Tarifgebieten steht jedes in einem eigenen Eintrag. |
| `tarifgebiet.fundstelle` | Link zur Quelle, die das jeweilige Tarifgebiet belegt, z. B. zur Klausel im Original. |
| `tarifgebiet.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `tarifgebiet.bemerkung` | Wo das Gebiet genannt ist und welche räumlichen Einschränkungen die Quelle nennt. |

Das Tarifgebiet allein belegt nicht, dass der Tarifvertrag für eine konkrete Stelle gilt.

### Unterzeichnung und Gültigkeit

| Datenfeld | Was kommt rein? |
| --- | --- |
| `unterzeichnet_am` | Datum der Unterzeichnung (`JJJJ-MM-TT`) |
| `unterzeichnet_am.fundstelle` | Link zur Quelle mit dem Unterzeichnungsdatum |
| `unterzeichnet_am.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `unterzeichnet_am.bemerkung` | Wo das Datum steht, z. B. „Letzte Seite, über den Unterschriften“ |
| `inkrafttreten` | Beginn der Geltung (`JJJJ-MM-TT`), nicht automatisch das Unterzeichnungsdatum |
| `inkrafttreten.fundstelle` | Link zur Quelle, die den Beginn der Geltung belegt |
| `inkrafttreten.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `inkrafttreten.bemerkung` | Wo der Beginn steht, z. B. „§ 12 Abs. 1“ |
| `gueltig_bis` | Belegtes Ende der Geltung (`JJJJ-MM-TT`). Ein Kündigungstermin allein reicht nicht. |
| `gueltig_bis.fundstelle` | Link zur Befristung, Aufhebung oder sonstigen Quelle für das Ende |
| `gueltig_bis.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `gueltig_bis.bemerkung` | Warum die Geltung an diesem Datum endet |
| `heutige_geltung` | Gilt noch oder gilt nicht mehr. Ohne Beleg bleibt das Feld leer; die Anzeige lautet „Nicht geprüft“. |
| `heutige_geltung.fundstelle` | Link zum Beleg für den Status genau dieser Fassung |
| `heutige_geltung.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `heutige_geltung.bemerkung` | Was die Quelle bestätigt |

### Volltext und Anlagen

Der Markdown-Volltext, die Originalquelle und eine PDF-Kopie sind getrennte Angaben. Bei FragDenStaat führt die Fundstelle zur Vorschau, nicht zum Direktdownload.

PDF-Kopien liegen immer im Ordner `dokumente/` der jeweiligen Regel. Im Feld `link_zum_dokument_im_repo` steht nur der Dateiname, ohne `./dokumente/`. Bilder liegen in `bilder/` und werden nur im Markdown-Transkript eingebunden, z. B. `![Ablaufdiagramm](./bilder/abbildung-1.png)`.

| Datenfeld | Was kommt rein? |
| --- | --- |
| `volltext` | Transkribierter Wortlaut des Hauptdokuments in Markdown |
| `volltext.fundstelle` | Link zum Original der erfassten Fassung, auch wenn noch keine Transkription vorliegt |
| `volltext.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `volltext.bemerkung` | Was transkribiert oder nur verlinkt ist |
| `volltext.link_zum_dokument_im_repo` | Optional: Dateiname der vorhandenen PDF-Kopie in `dokumente/`, z. B. `original.pdf` |
| `volltext.transkriptionsstatus` | `nicht_transkribiert`, `teilweise` oder `vollstaendig`. Gilt nur für das Hauptdokument. |
| `anlagen[1].bezeichnung` | Bezeichnung laut Original, z. B. „Anlage 1: Antragsformular“ |
| `anlagen[1].fundstelle` | Link zum Original dieser Anlage |
| `anlagen[1].abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `anlagen[1].bemerkung` | Z. B. „Vordruck, nur verlinkt“ oder „Im Hauptdokument genannt, liegt nicht vor“ |
| `anlagen[1].link_zum_dokument_im_repo` | Optional: Dateiname der vorhandenen PDF-Kopie dieser Anlage in `dokumente/`, z. B. `anlage-1.pdf` |
| `anlagen[1].transkriptionsstatus` | Derselbe Status wie beim Volltext, aber nur für diese Anlage |

Anlage 2, 3 usw. bekommen jeweils denselben Feldblock. Fehlt die Originalanlage, bleiben ihre Fundstelle und ihr Abrufdatum leer. Die Fundstelle im Hauptdokument kann in der Bemerkung belegen, dass die Anlage erwähnt wird.

### Themen, Vorgänger und Nachfolger

| Datenfeld | Was kommt rein? |
| --- | --- |
| `verwandte_themen` | Redaktionelle Schlagwörter, z. B. „Homeoffice“ oder „Datenschutz“. **Kein Beleg nötig.** |
| `ersetzt` | `r…`-ID einer früheren Regel, die diese Regel ablöst |
| `ersetzt.fundstelle` | Link zur Quelle, die die Ablösung nennt |
| `ersetzt.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `ersetzt.bemerkung` | Wo die Ablösung steht |
| `ersetzt_durch` | `r…`-ID einer neueren Regel, die diese Regel ablöst |
| `ersetzt_durch.fundstelle` | Link zur Quelle, die die Nachfolgeregel nennt |
| `ersetzt_durch.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| `ersetzt_durch.bemerkung` | Wo steht, dass die neuere Regel diese Regel ablöst |

Bei mehreren Vorgängern oder Nachfolgern bekommt jede Verknüpfung ihren eigenen Beleg. Anfragen sind nicht Teil des vorgeschlagenen Regel-Datensatzes.

<details>
<summary>Aktives Speicherformat und Feldliste für GitHub</summary>

Vereinbarungen und Weisungen verwenden `r…`-IDs. `dokument.md` ist maßgeblich; die Action erzeugt `dokument.json` und leitet `art` aus `regeltyp` ab. Neue Satzungen, CoCs, Leitbilder, Haus- und Schulordnungen gehören in dieselbe Ablage. Eine bereitstellende Stelle ist nicht automatisch das Ziel der Regel.

### Belegpflicht je Datenfeld

Jeder neue oder geänderte **inhaltliche Wert** braucht eine öffentliche Quelle, das tatsächliche Abrufdatum und eine kurze Bemerkung. Belege werden ausschließlich in `feldbelege` eingetragen. Dieselbe Quelle kann mehrere Werte belegen, wenn sie alle Aussagen stützt. Links zum Original, zu einer Anlage, einer Anfrage oder einem verknüpften Profil sind weiterhin eigene Datenwerte: Sie führen zur Ressource und sind nicht als zweiter Beleg gedacht. Die eigenen Projekt-IDs und automatisch erzeugte Werte wie `art` brauchen keinen eigenen Beleg. Eine ID, die auf einen anderen Datensatz verweist, ist dagegen zu belegen.

Unbekannte Werte nicht erfinden. Leere Listen, leere Objekte und `null` behaupten nichts; `false` oder `0` sind Werte. Daten als `JJJJ-MM-TT` schreiben. Punkte in Feldpfaden stehen für verschachtelte Felder, `*` für den jeweiligen Schlüssel in einer Namensliste; in `feldbelege.felder` immer den konkreten Pfad verwenden. Unveränderte Altdaten nicht ohne Prüfung nachbelegen.

Die Tabellen unter **Feldpfade** sind zugleich die Erlaubnisliste für die GitHub Action. Sie liest dafür den geschützten Basisbranch; ein Daten-PR kann neue Felder nicht selbst freigeben. Die Redaktion prüft den Inhalt der Quellen.

### Werte für den Regeltyp

| `art` | Zulässige Werte für `regeltyp` (wenn belegt) |
| --- | --- |
| `vereinbarung` | `dienstvereinbarung`, `rahmendienstvereinbarung`, `einzelrahmendienstvereinbarung`, `betriebsvereinbarung`, `gesamtbetriebsvereinbarung`, `konzernbetriebsvereinbarung`, `integrationsvereinbarung`, `inklusionsvereinbarung`, `hamburger_regelung_paragraf_93`, `satzung`, `verhaltenskodex`, `leitbild` |
| `weisung` | `dienstanweisung`, `geschaeftsanweisung`, `dienstvorschrift`, `organisationsverfuegung`, `richtlinie`, `erlass`, `leitlinie`, `verwaltungsvorschrift`, `hausordnung`, `schulordnung` |

### Wie „Gilt für“ funktioniert

1. **In der Regel:** Unter `gilt_fuer` stehen die unmittelbar belegten Stellen. `gilt_nicht_fuer` nennt Stellen, die diese einzelne Regel ausdrücklich ausnimmt.
2. **Bei der Stelle:** Unter `geltung_auch_fuer` steht pro Regeltyp, für welche weiteren Stellen die Regeln nachweislich gelten. Die Fundstelle muss die Weitergeltung belegen. Dass eine Behörde zum Geschäftsbereich gehört, genügt nicht.
3. **Auf der Website:** Zur direkten Liste kommen die belegten weiteren Stellen hinzu. Es wird nur eine Ebene ausgewertet. Anschließend werden die Ausnahmen abgezogen und doppelte Treffer zusammengeführt. Abgeleitete Treffer zeigen „Gilt über …“ und die Fundstelle.

**Beispiel mit fiktiven IDs:** Das Innenministerium (`bs100`) hat für Rahmendienstvereinbarungen das BSI (`bs200`) und eine weitere Behörde (`bs300`) hinterlegt. In der Videoüberwachungs-DV steht `gilt_fuer: [bs100]` und `gilt_nicht_fuer: [bs200]`. Sie erscheint beim Innenministerium und bei `bs300`, nicht beim BSI. Die Zuordnung beim Ministerium bleibt unverändert. Ist beim BSI nur ein Personenkreis ausgenommen, bleibt die Regel sichtbar und zeigt die konkrete Einschränkung.

<a id="betriebsregeln-ablage-und-regeltyp"></a>

### Feldpfade: Betriebsregel

#### Titel, ID und Regeltyp

| Feld | Inhalt |
| --- | --- |
| `dokument_id` | Repositoryweit eindeutige `r…`-ID, passend zum Ordnernamen. Interne Kennung; braucht keine externe Fundstelle. |
| `titel` | Wortlaut des Titels; am Dokumentkopf oder an der konkreten Namensliste prüfen. |
| `sprache` | Sprachcode; aus der Sprache des Dokuments, nicht aus der Website-Sprache bestimmen. |
| `art` | Ablagekategorie. Die Action erzeugt sie aus `regeltyp`; nicht von Hand setzen. |
| `regeltyp` | Pflicht bei neuen Betriebsregeln; nur Werte aus [Werte für den Regeltyp](#werte-für-den-regeltyp). Konkrete Dokumentart; Selbstbezeichnung im Original oder amtliche Auskunft prüfen. |

<a id="quelle-und-bereitstellung"></a>

#### Bereitstellung

| Feld | Inhalt |
| --- | --- |
| `bereitgestellt_von` | Optionale `bs…`-ID der bereitstellenden Stelle. Keine Geltung daraus ableiten. |

<a id="geltungsbereich-und-fassungsstand"></a>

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
| `sonstiges` | Sonstige öffentlich belegte Reaktion |

</details>
