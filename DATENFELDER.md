# Datenfelder

[Regeln](#regeln) · [Stellen](#stellen)  
[Importanleitung](IMPORT.md) · [Prüfanleitung](PRUEFEN.md)

Diese Seite beschreibt alle Eingabefelder des **neuen Markdown-Formats**. Der GitHub-Check prüft dieses Format anhand von [PRUEFSCHEMA-V2.json](PRUEFSCHEMA-V2.json). Der aktive Bestand verwendet ausschließlich dieses Format. Altregeln liegen im [separaten Archiv](https://github.com/betriebsregeln/Database-Archive/tree/main/regeln.alt); Vorschläge zur Wiederaufnahme werden direkt im aktuellen Format ausgearbeitet.

Optionale, unbekannte Angaben weglassen und nicht mit `null` auffüllen. Ein neuer Beleg besteht aus der öffentlich zugänglichen Fundstelle, dem tatsächlichen Abrufdatum (`JJJJ-MM-TT`) und einer Bemerkung dazu, was die Quelle zeigt. Bei einem bereits im Altdatensatz vorhandenen Beleg darf ein unbekanntes Abrufdatum fehlen. Der Check prüft das Format, nicht die Aussage der Quelle.

Neue oder geänderte Links in Stellen und Regeln ohne Tracking-Parameter eintragen (z. B. `utm_source`, `gclid` oder `fbclid`). Nötige Parameter wie `?page=1` bleiben erhalten. Unveränderte Links im Bestand müssen nicht nachträglich bereinigt werden.

Einzelwerte bleiben einfache YAML-Felder: Der Titel steht unter `titel`, sein Beleg in drei eigenen Schlüsseln daneben: `titel.fundstelle`, `titel.abrufdatum` und `titel.bemerkung`. Bei Listen gehören Wert und Beleg eingerückt in denselben Eintrag.

## Regeln

`dokument_id`, `titel` und `regeltyp` sind Pflicht. `art` wird für die JSON-Datei aus dem Regeltyp abgeleitet und nicht ins Markdown eingetragen.

Pfeile zeigen, welche Angaben zusammengehören. Bei **Liste** wird der eingerückte Block einmal pro Eintrag wiederholt. Die Pfeile selbst gehören nicht ins YAML.

| Datenfeld | Was kommt rein? |
| --- | --- |
| **`titel`** | Wortlaut des Titels |
| ↳ `fundstelle` | Link zum Original oder zur Namensliste |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo der Titel steht, z. B. „Seite 1, Überschrift“ |
| **`regeltyp`** | Dokumenttyp, z. B. `rahmendienstvereinbarung`. Siehe [zulässige Regeltypen](#zulässige-regeltypen). |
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
| **`gilt_fuer`** | **Liste:** Ein Eintrag pro direkt genannter Stelle. |
| ↳ `stellen_id` | Interne `bs…`-ID der Stelle, nicht ihre FragDenStaat-ID. |
| ↳ `fundstelle` | Link zum Beleg, dass die Regel für die direkt genannte Stelle gilt, z. B. zum Geltungsabschnitt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Warum die Stelle erfasst ist |
| **`gilt_nicht_fuer`** | **Optionale Liste:** Ein Eintrag pro `bs…`-ID, die die Regel ausdrücklich ausnimmt. |
| ↳ `stellen_id` | Interne `bs…`-ID einer Stelle, die über eine Auswahl oder über „Gilt auch für“ hinzukäme. Eine direkt unter `gilt_fuer` genannte Stelle kann hier nicht noch einmal stehen. |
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
| **Volltext** | Transkribierter Wortlaut im Markdown-Text unter dem YAML-Kopf. Es gibt keinen YAML-Schlüssel `volltext`; die folgenden Angaben stehen als Schlüssel mit Punkt im YAML-Kopf. |
| ↳ `volltext.fundstelle` | Link zum Original der erfassten Fassung, auch wenn noch keine Transkription vorliegt |
| ↳ `volltext.abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `volltext.bemerkung` | Was transkribiert oder nur verlinkt ist |
| ↳ `volltext.link_zum_dokument_im_repo` | Optional: Dateiname der vorhandenen PDF-Kopie in `dokumente/`, z. B. `original.pdf` |
| ↳ `volltext.transkriptionsstatus` | `nicht_transkribiert`, `teilweise` oder `vollstaendig`. Gilt nur für das Hauptdokument. |
| **`anlagen`** | **Liste:** Ein eigener Eintrag pro Anlage, in der Reihenfolge des Originals. |
| ↳ `bezeichnung` | Bezeichnung laut Original, z. B. „Anlage 1: Antragsformular“ |
| ↳ `fundstelle` | Link zum Original dieser Anlage |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Z. B. „Vordruck, nur verlinkt“ oder „Im Hauptdokument genannt, liegt nicht vor“ |
| ↳ `link_zum_dokument_im_repo` | Optional: Dateiname der vorhandenen PDF-Kopie dieser Anlage in `dokumente/`, z. B. `anlage-1.pdf` |
| ↳ `transkriptionsstatus` | Derselbe Status wie beim Volltext, aber nur für diese Anlage |
| **`verwandte_themen`** | **Liste:** Redaktionelle Schlagwörter, z. B. „Homeoffice“ oder „Datenschutz“. **Kein Beleg nötig.** |
| **`ersetzt`** | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer abgelösten Regel. |
| ↳ `dokument_id` | `r…`-ID der vorhandenen Vorgängerregel. |
| ↳ `fundstelle` | Link zur Quelle, die die Ablösung nennt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo die Ablösung steht |
| **`ersetzt_durch`** | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer Nachfolgeregel. |
| ↳ `dokument_id` | `r…`-ID der vorhandenen Nachfolgeregel. |
| ↳ `fundstelle` | Link zur Quelle, die die Nachfolgeregel nennt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Wo steht, dass die neuere Regel diese Regel ablöst |
| **`ergaenzt`** | **Optinale Liste:** Ein Eintrag pro Hauptregel, die dieses Dokument ergänzt. Wenn Regeltyp `Ergaenzung` ist mindestens ein Eintrag Pflicht; bei anderen Regeltypen ist das Feld nicht möglich |
| ↳ `dokument_id` | `r…`-ID einer vorhandenen anderen Regel. Jede Zielregel nur einmal angeben. |
| ↳ `fundstelle` | Link zur Quelle, die die Ergänzung dieser konkreten Hauptregel belegt |
| ↳ `abrufdatum` | Datum des Abrufs (`JJJJ-MM-TT`) |
| ↳ `bemerkung` | Welche Stelle der Hauptregel ergänzt wird oder wo der Bezug steht |


Eine Ergänzungliegt einmal als selbstständige Regel unter `Vereinbarungen/`, auch wenn sie mehrere Hauptregeln ergänzt. Gültigkeit, Volltext und Anlagen gehören zur Ergänzung selbst. Die Ansicht kann bei jeder Hauptregel unter „Ergänzungsvereinbarungen“ auf denselben Datensatz zurückverweisen; der Rückverweis wird nicht im Markdown der Hauptregel gepflegt. Gültigkeit und Geltungsbereich werden zwischen den Regeln nicht automatisch übertragen.

### Zulässige Regeltypen

| Abgeleitete Art | Werte für `regeltyp` |
| --- | --- |
| `vereinbarung` | `dienstvereinbarung`, `rahmendienstvereinbarung`, `einzelrahmendienstvereinbarung`, `ergaenzung`, `betriebsvereinbarung`, `gesamtbetriebsvereinbarung`, `konzernbetriebsvereinbarung`, `integrationsvereinbarung`, `inklusionsvereinbarung`, `hamburger_regelung_paragraf_93`, `schleswig_holstein_regelung_paragraf_59`, `satzung`, `verhaltenskodex`, `leitbild`, `tarifvertrag` |
| `weisung` | `dienstanweisung`, `geschaeftsanweisung`, `fachliche_weisung`, `dienstvorschrift`, `organisationsverfuegung`, `richtlinie`, `erlass`, `leitlinie`, `verwaltungsvorschrift`, `hausanordnung`, `hausordnung`, `schulordnung`, `belehrungsinhalte` |

`fachliche_weisung` steht für Dokumente, die sich ausdrücklich so bezeichnen, etwa in den [Weisungssammlungen der Bundesagentur für Arbeit](https://www.arbeitsagentur.de/ueber-uns/veroeffentlichungen/gesetze-und-weisungen). Die Fundstelle muss den Typ der konkreten Fassung belegen. Die Ablage ist `Weisungen/`. Nicht aus dem Herausgeber oder der Überschrift einer Webseite allein ableiten.

`hausanordnung` steht für eine von der herausgebenden Stelle als Hausanordnung bezeichnete interne Weisung. Sie ist keine `hausordnung` und nicht gleichbedeutend mit einer Hausmitteilung. Eine belegte Verwendung der Bezeichnung beim Ministerium gilt nicht automatisch für nachgeordnete Stellen; `fragdenstaat.parent` ist nur eine organisatorische Zuordnung. Einzelne Anordnungen liegen unter `Weisungen/`.

`belehrungsinhalte` bezeichnet veröffentlichte Inhalte einer Belehrung, zum Beispiel Verhaltens- und Sicherheitsregeln für Schülerinnen und Schüler. Eine allgemeine Informationsseite oder ein bloßer Hinweis auf eine Belehrung genügt dafür nicht. Die Belehrungsinhalte werden getrennt von Schul- und Hausordnungen unter `Weisungen/` erfasst.

**§ 59 MBG Schleswig-Holstein** (`schleswig_holstein_regelung_paragraf_59`) bezeichnet Vereinbarungen nach § 59 des Mitbestimmungsgesetzes Schleswig-Holstein. Sie liegen unter `Vereinbarungen/`. Das konkrete Dokument oder seine amtliche Veröffentlichung muss die Rechtsgrundlage belegen. Eine örtliche Dienstvereinbarung, die eine solche Vereinbarung nur umsetzt, behält ihren eigenen Typ. Geltungsbereich und heutige Geltung werden nicht aus dem Regeltyp abgeleitet. [Amtliches Beispiel](https://verkuendungsportal.schleswig-holstein.de/home/amtsblatt/ab_veroeffentlichungen/2025/09_September/2025-335).

### Hinweise zur Anwendung

- **Geltung:** Die Website soll die belegten weiteren Stellen beim Regeltyp ergänzen und danach die Ausnahmen dieser Regel abziehen. Bloße Unterstellung oder ein passendes Tarifgebiet belegen nicht, dass die Regel für eine Stelle gilt.
- **Auswahl nach Stellenart und Zuständigkeit:** Innerhalb eines Eintrags müssen beide Bezeichnungen vollständig übereinstimmen, unabhängig von Groß- und Kleinschreibung. Mehrere Einträge werden zusammengeführt. Fehlt bei der Stelle eine der beiden Angaben oder der Beleg für die Stellenart, zählt sie nicht. `gilt_nicht_fuer` zieht belegte Ausnahmen von der Auswahl ab. Eine Zuständigkeit allein oder eine gemeinsame übergeordnete Stelle beweist weder Stellenart noch Geltung. Regeln mit weiteren Voraussetzungen erst dann nach Auswahl zuordnen, wenn die Auswahl und ihre Ausnahmen diese Voraussetzungen abbilden.
- **Original und Kopie:** FragDenStaat-Links führen zur öffentlichen Dokumentvorschau (`/dokumente/…`) oder zur Anhangsvorschau im Anfrageverlauf (`/anfrage/…/anhang/…`). Direkte URLs der Medien-Domain `media.frag-den-staat.de` und der Pfad `fragdenstaat.de/files/…` sind in den Textdaten verboten, auch bei Titelbelegen, im Regeltext und in `vorschlaege.json`. Zum Prüfen des Originals darf das auf der Vorschauseite eingebettete PDF geöffnet werden; gespeichert wird die Vorschau-Adresse. Für eine vorhandene PDF-Kopie in `dokumente/` reicht im Feld `link_zum_dokument_im_repo` der Dateiname. Bilder liegen in `bilder/` und werden nur im Markdown-Transkript eingebunden.
- **Fehlende Anlage:** Fundstelle und Abrufdatum der Anlage bleiben leer. In der Bemerkung kann die Stelle im Hauptdokument stehen, an der die Anlage genannt wird. Anfragen gehören nicht in den Regel-Datensatz.

## Stellen

`stellen_id` und der belegte Anzeigename `name` sind Pflicht. `name.fundstelle`, `name.abrufdatum` und `name.bemerkung` stehen daneben als eigene YAML-Schlüssel. Als Namensbeleg reicht die Quelle, aus der der Anzeigename tatsächlich stammt, etwa das FragDenStaat-Profil oder der Wikidata-Eintrag. Der FragDenStaat-Name steht zusätzlich unter `fragdenstaat.name`. Ein separates Feld `wikidata.name` ist im aktuellen Format noch nicht vorgesehen.

Die Angaben unter `fragdenstaat` und `wikidata` werden eingerückt. Sie geben den Stand der jeweiligen Quelle wieder. `letzter_abgleich` ist unser Abrufdatum, nicht das Datum der letzten Änderung an der Quelle.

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
| ↳ **`jurisdiction`** | Zuständigkeit laut FragDenStaat, entweder als Text oder als Objekt mit den folgenden Feldern. |
| │ ↳ `id` | Numerische ID der Zuständigkeit, nicht die ID der Behörde. |
| │ ↳ `name` | Name der Zuständigkeit, z. B. „Bund“. |
| ↳ `laws` | **Liste** öffentlicher URLs zu den bei FragDenStaat zugeordneten Informationszugangsregeln. |
| ↳ `parent` | API-Link zur übergeordneten Stelle, falls hinterlegt |
| ↳ `wikidata_item` | Q-ID des verknüpften Wikidata-Eintrags laut FragDenStaat, falls hinterlegt. |
| ↳ `letzter_abgleich` | Datum unseres letzten erfolgreichen Abgleichs |
| **`ist_eine`** | **Optionale Liste:** eine Zeile pro belegter Stellenart, unabhängig von möglicherweise zusätzlichen Wikidata-P31-Angaben. |
| ↳ `bezeichnung` | Exakte Schreibweise aus der Liste [Zulässige Stellentypen](#zulässige-stellentypen). |
| ↳ `fundstelle` | Öffentliche Quelle, die die Zuordnung dieser Stelle belegt. |
| ↳ `abrufdatum` | Abrufdatum des Belegs (`JJJJ-MM-TT`). |
| ↳ `bemerkung` | Wo und wie die Stellenart belegt ist. |
| ↳ **`zugeordnet_zu`** | Optionale **Liste:** organisatorische Zuordnungen in dieser Funktion. Pro Eintrag genau ein Ziel: eine konkrete Stelle oder eine FragDenStaat-Zuständigkeit. Keine Aussage über die Geltung von Regeln. |
| │ ↳ `stellen_id` | Interne `bs…`-ID der zugeordneten Stelle, nicht die FragDenStaat-ID. Alternative zur Zuständigkeit. |
| │ ↳ `fragdenstaat.jurisdiction` | Name der organisatorisch zugeordneten Zuständigkeit wie bei FragDenStaat, z. B. „Schleswig-Holstein“ für ein Landesministerium. Alternative zur Stellen-ID. Keine automatische Zuordnung zu den einzelnen Stellen im Land. |
| │ ↳ `fundstelle` | Beleg ausdrücklich für die organisatorische Zuordnung. Kann dieselbe Quelle sein wie für die Stellenart. |
| │ ↳ `abrufdatum` | Abrufdatum des Zuordnungsbelegs (`JJJJ-MM-TT`). |
| │ ↳ `bemerkung` | Beschreibt die belegte Beziehung, z. B. „Dem Innenministerium nachgeordnet“. |
| **`wikidata`** | Angaben aus Wikidata |
| ↳ `id` | Wikidata-Q-ID |
| ↳ `P31` | **Liste** von Q-IDs: Stellenarten, z. B. Schule, Unternehmen oder Gewerkschaft. |
| ↳ `P1454` | **Liste** von Q-IDs: Rechtsformen, z. B. GmbH oder eingetragener Verein. |
| ↳ `P749` | **Liste** von Q-IDs: Übergeordnete Organisationen. |
| ↳ `P127` | **Liste** von Q-IDs: Eigentümer. |
| ↳ `P797` | **Liste** von Q-IDs: Aufsichtsbehörden. |
| ↳ `P159` | **Liste** von Q-IDs: Sitze der Stelle. |
| ↳ `P6744` | **Liste** numerischer FragDenStaat-IDs laut Wikidata, zum Rückabgleich. |
| ↳ `letzter_abgleich` | Datum unseres letzten erfolgreichen Abgleichs |
| **`hat_regeltypen`** | **Optionale Liste:** ein Eintrag pro belegtem Regeltyp. |
| ↳ `regeltyp` | Einer der [zulässigen Regeltypen](#zulässige-regeltypen). |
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
| │  ↳ `antwort` | Link zur konkreten Antwort. Pflicht, wenn eine `reaktion` eingetragen wird. |
| ↳ **`gilt_auch_fuer`** | Optionale **Liste:** je Eintrag eine weitere Stelle oder eine belegte Auswahl. Die Namensliste selbst wird nicht übertragen. |
| │ ↳ `stellen_id` | Genau eine weitere `bs…`-ID pro Eintrag |
| │ ↳ **`auswahl`** | Alternativ zur ID: ein oder mehrere Kriterien. Alle Kriterien eines Eintrags müssen erfüllt sein (UND); mehrere Einträge werden zusammengefasst. |
| │  ↳ `ist_eine` | Belegte Stellenart aus `ist_eine[].bezeichnung`, für neue Auswahlen in der Schreibweise aus [Zulässige Stellentypen](#zulässige-stellentypen). |
| │  ↳ `fragdenstaat.jurisdiction` | Exakte FragDenStaat-Zuständigkeit (Name). Keine anderen FragDenStaat- oder Wikidata-Felder. |
| │  ↳ `tarifbereiche.tarifbereich` | Exakter belegter Tarifbereich. |
| │  ↳ `hat_regeltypen.regeltyp` | Einer der direkt belegten Regeltypen. [Zulässige Regeltypen](#zulässige-regeltypen). |
| │ ↳ `fundstelle` | Beleg, dass dieser Regeltyp auch für diese Stelle gilt |
| │ ↳ `abrufdatum` | Datum des Abrufs dieses Belegs |
| │ ↳ `bemerkung` | Warum dies erfasst ist |
| **`hat_regeltypen_nicht`** | **Optionale Liste:** ein Eintrag pro nachweislich nicht geltendem Regeltyp. Derselbe Typ darf nicht zugleich in der Positivliste stehen. |
| ↳ `regeltyp` | Einer der [zulässigen Regeltypen](#zulässige-regeltypen), der für diese Stelle nachweislich nicht gilt. |
| ↳ `fundstelle` | Link zur konkreten Antwort oder Regelung, die die Nichtgeltung belegt. |
| ↳ `abrufdatum` | Abrufdatum des Belegs (`JJJJ-MM-TT`). |
| ↳ `bemerkung` | Was der Beleg genau ausschließt. „Keine eigenen Vereinbarungen“ bedeutet nicht, dass auch keine übergeordneten Vereinbarungen gelten. |
| **`tarifbereiche`** | Optionale **Liste:** ein Eintrag pro belegter Zuordnung. Kein zusätzliches Branchen- oder Tarifgebietsfeld bei der Stelle. |
| ↳ `tarifbereich` | Z. B. „Metall- und Elektroindustrie in Bayern“ |
| ↳ `fundstelle` | Beleg für die Zuordnung der Stelle zu diesem Tarifbereich |
| ↳ `abrufdatum` | Datum des Abrufs |
| ↳ `bemerkung` | Warum die Zuordnung passt, ggf. für welchen Standort |
        bemerkung: Beispiel für Weitergeltung bei beiden Kriterien.
```

**Status je Stelle und Regeltyp:** In `hat_regeltypen` bedeutet **gilt**, in `hat_regeltypen_nicht` bedeutet **gilt nicht**. Steht ein Typ in keiner Liste, ist er **unbekannt** (noch zu prüfen). Dieser Status wird berechnet, nicht gespeichert. „Unbekannt“ ist kein Beleg für Geltung. Der Stand der Namensliste und die Weitergeltung einzelner Regeln werden getrennt erfasst.

Bei Stellen ist nur `hat_regeltypen` die Positivliste. Für die Auswahl nach einem direkt belegten positiven Regeltyp gilt der Pfad `hat_regeltypen.regeltyp`. Der Schlüssel `regeltyp` benennt den konkreten Typ innerhalb eines Listeneintrags.

### Zulässige Stellentypen

Diese Liste gilt für die redaktionell belegte Stellenart (`ist_eine[].bezeichnung`) und für neue gleichnamige Filterkriterien unter `hat_regeltypen[].gilt_auch_fuer[].auswahl`. Sie ist kein vollständiger Katalog aller deutschen Einrichtungen und beschränkt weder Wikidata-Klassen (`wikidata.P31`) noch Rechtsformen (`wikidata.P1454`).

| Stellentyp (exakte Schreibweise) | Gruppe | Wann verwenden? |
| --- | --- | --- |
| `Oberste Landesbehörde` | Allgemeine Verwaltungsebene | Oberste Behörde eines Landes, z. B. ein Landesministerium. |
| `Landesoberbehörde` | Allgemeine Verwaltungsebene | Landesbehörde, deren Stellung als Landesoberbehörde belegt ist. |
| `Untere Landesbehörde` | Allgemeine Verwaltungsebene | Untere Verwaltungsebene des Landes laut Quelle. |
| `Landesbehörde` | Allgemeine Verwaltungsebene | Oberbegriff, wenn keine genauere Verwaltungsebene belegt ist. |
| `Amt` | Organisation | Amt ohne belegte genauere Stellenart. |
| `Zugeordnetes Amt` | Organisation | Im amtlichen Organisationsplan ausdrücklich als zugeordnetes Amt ausgewiesen. |
| `Gemeinsame Behörde` | Organisation | Von mehreren Trägern oder Ländern gemeinsam betriebene Behörde. |
| `Amtsgericht` | Fachliche Stellenart | Gericht der ordentlichen Gerichtsbarkeit auf Amtsgerichtsebene. |
| `Institut` | Fachliche Stellenart | Einrichtung, die eine amtliche Quelle ausdrücklich als Institut einordnet. |
| `Justizvollzugsanstalt` | Fachliche Stellenart | Amtlich als Justizvollzugsanstalt geführte Einrichtung. |
| `Landesarchiv` | Fachliche Stellenart | Archiv eines Landes. |
| `Landeskriminalamt` | Fachliche Stellenart | Amtlich als Landeskriminalamt geführte Polizeibehörde. |
| `Landespolizeiamt` | Fachliche Stellenart | Amtlich als Landespolizeiamt geführte Polizeibehörde. |
| `Polizeidirektion` | Fachliche Stellenart | Amtlich als Polizeidirektion geführte Stelle. |
| `Schulamt` | Fachliche Stellenart | Amtlich als Schulamt geführte Stelle. |
| `AöR` | Öffentlich-rechtliche Rechtsform | Anstalt des öffentlichen Rechts; z. B. durch Errichtungsgesetz, Satzung oder amtliche Selbstauskunft belegt. |
| `Landesbetrieb` | Öffentliche Organisationsform | Vom Land ausdrücklich als Landesbetrieb geführt; der Typ sagt für sich genommen nichts über eigene Rechtspersönlichkeit aus. |
| `Einzelunternehmen` | Unternehmensform | Unternehmen einer natürlichen Person, wenn die Unternehmensform ausdrücklich belegt ist. |
| `e.K.` | Registerzusatz | Eingetragener Kaufmann oder eingetragene Kauffrau; auch belegte Zusätze e.Kfm. und e.Kfr. hierunter erfassen. |
| `GbR` | Personengesellschaft | Gesellschaft bürgerlichen Rechts; nicht ohne Nachweis als eingetragen erfassen. |
| `eGbR` | Personengesellschaft | Im Gesellschaftsregister eingetragene Gesellschaft bürgerlichen Rechts. |
| `OHG` | Personengesellschaft | Offene Handelsgesellschaft; einen belegten Namenszusatz oHG einheitlich als OHG erfassen. |
| `KG` | Personengesellschaft | Kommanditgesellschaft, wenn keine genauere zugelassene Variante belegt ist. |
| `GmbH & Co. KG` | Personengesellschaft | KG mit einer GmbH als persönlich haftender Gesellschafterin; nicht als GmbH der Stelle erfassen. |
| `UG (haftungsbeschränkt) & Co. KG` | Personengesellschaft | KG mit einer UG (haftungsbeschränkt) als persönlich haftender Gesellschafterin. |
| `AG & Co. KG` | Personengesellschaft | KG mit einer AG als persönlich haftender Gesellschafterin. |
| `Stiftung & Co. KG` | Personengesellschaft | KG mit einer Stiftung als persönlich haftender Gesellschafterin. |
| `PartG` | Personengesellschaft | Partnerschaftsgesellschaft für Angehörige freier Berufe. |
| `PartG mbB` | Personengesellschaft | Partnerschaftsgesellschaft mit beschränkter Berufshaftung. |
| `GmbH` | Kapitalgesellschaft | Gesellschaft mit beschränkter Haftung; genauer belegte, zugelassene Varianten gesondert erfassen. |
| `gGmbH` | Kapitalgesellschaft | GmbH mit belegter gemeinnütziger Bezeichnung; die Angabe ersetzt keinen Nachweis des aktuellen Steuerstatus. |
| `UG (haftungsbeschränkt)` | Kapitalgesellschaft | Unternehmergesellschaft (haftungsbeschränkt) nach § 5a GmbHG. |
| `gUG (haftungsbeschränkt)` | Kapitalgesellschaft | UG (haftungsbeschränkt) mit belegter gemeinnütziger Bezeichnung; die Angabe ersetzt keinen Nachweis des aktuellen Steuerstatus. |
| `AG` | Kapitalgesellschaft | Aktiengesellschaft nach deutschem Aktienrecht. |
| `gAG` | Kapitalgesellschaft | AG mit belegter gemeinnütziger Bezeichnung; die Angabe ersetzt keinen Nachweis des aktuellen Steuerstatus. |
| `KGaA` | Kapitalgesellschaft | Kommanditgesellschaft auf Aktien. |
| `GmbH & Co. KGaA` | Kapitalgesellschaft | KGaA mit einer GmbH als persönlich haftender Gesellschafterin. |
| `eG` | Genossenschaft | Im Genossenschaftsregister eingetragene Genossenschaft. |
| `VVaG` | Versicherungsverein | Versicherungsverein auf Gegenseitigkeit, wenn diese Rechtsform belegt ist. |

Die Liste unterscheidet fachliche Stellenarten, öffentliche Organisationsformen sowie Rechtsformen und gebräuchliche Varianten. Für Rechtsformen eignen sich insbesondere ein öffentlich zugänglicher Registereintrag oder ein offizielles Impressum, das die Form ausdrücklich nennt. Öffentliche Trägerschaft allein macht eine GmbH nicht zum Amt oder zur AöR. Die Zuordnung zu einem Oberbegriff oder zu einer Regel wird aus der Rechtsform nicht automatisch abgeleitet. Die Liste ist bewusst offen für weitere belegbare Sonder- und Mischformen.

Der GitHub-Check verwendet die Liste `stellentypen` in [PRUEFSCHEMA-V2.json](PRUEFSCHEMA-V2.json) vom Basisbranch. Diese Tabelle und die technische Liste bei Erweiterungen im selben PR anpassen. Bis der Schema-PR gemergt ist, steht der neue Typ nicht zur Verfügung. Schon vorhandene, unveränderte Altbezeichnungen dürfen bestehen bleiben; neue oder umbenannte Werte müssen in der Liste stehen.
