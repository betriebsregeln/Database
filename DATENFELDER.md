# Datenfelder

[Regeln](#regeln) · [Stellen](#stellen)
[Importanleitung](IMPORT.md) · [Prüfanleitung](PRUEFEN.md)

Diese Seite beschreibt das Markdown-Format für Betriebsregeln.

Widersprüchliche Belege müssen redaktionell geprüft werden.
Die Anzahl der Belege entscheidet nicht über die Richtigkeit einer Aussage.

Der aktuelle Datenbestand bildet den zuletzt redaktionell bestätigten Sachstand ab. Historische Änderungen sind über die Versionsgeschichte des Git-Repositories nachvollziehbar. Das Commit-Datum dokumentiert die Änderung am Datensatz. Wann die Änderung in der Realität wirksam wurde, ergibt sich nur aus den Quellen.

Der GitHub-Check prüft das Format, nicht anhand der Datenfelder.md sondern anhand der pruefschema-v.json

Neue oder geänderte Links in Stellen und Regeln ohne Tracking-Parameter eintragen (z. B. `utm_source`, `gclid` oder `fbclid`). Nötige Parameter wie `?page=1` bleiben erhalten. Unveränderte Links im Bestand müssen nicht nachträglich bereinigt werden.

## Regeln

`dokument_id`, `titel` und `regeltyp` sind Pflicht. `art` wird für die JSON-Datei aus dem Regeltyp abgeleitet und nicht ins Markdown eingetragen. Die zusätzlichen Anforderungen an `gilt_fuer` stehen unter [Geplante Geltungsregeln](#geplante-geltungsregeln).

Pfeile zeigen, welche Angaben zusammengehören. Bei **Liste** wird der eingerückte Block einmal pro Eintrag wiederholt. Die Pfeile selbst gehören nicht ins YAML.

## Regeln

`dokument_id`, `titel` und `regeltyp` sind Pflicht. `art` wird für die JSON-Datei aus dem Regeltyp abgeleitet und nicht ins Markdown eingetragen. Die zusätzlichen Anforderungen an `gilt_fuer` stehen unter [Geplante Geltungsregeln](#geplante-geltungsregeln).

Pfeile zeigen, welche Angaben zusammengehören. Bei **Liste** wird der eingerückte Block einmal pro Eintrag wiederholt. Die Pfeile selbst gehören nicht ins YAML.

| Datenfeld                              | Was kommt rein? |
| -------------------------------------- | --- |
| **`titel`**                            | Wortlaut des Titels |
| ↳ `titel.belege`                       | Titel im Original oder in der Namensliste, mit Seite oder Eintragsnummer. |
|  ↳ `fundstelle`                        | Link zum Original oder zur Namensliste |
|  ↳ `abrufdatum`                        | Datum des Abrufs (`JJJJ-MM-TT`) |
|  ↳ `bemerkung`                         | Wo der Titel steht, z. B. „Seite 1, Überschrift“ |
|  ↳ `Belegart`                          | Ist es z.B. eine Korrektur, Ergänzung oder Bestätigung |
| **`regeltyp`**                         | Dokumenttyp, z. B. `rahmendienstvereinbarung`. |
| Muss                                   | Ein [zulässiger Regeltyp](#zulässige-regeltypen) sein. |
| ↳ `regeltyp.belege`                    | [Belegliste](#belege) · Woran der Typ der konkreten Fassung erkennbar ist. |
| **`sprache`**                          | Sprache des Dokuments, z. B. `de` |
| ↳ `sprache.belege`                     | [Belegliste](#belege) · Sprache des Haupttextes. |
| **`bereitgestellt_von`**               | `bs…`-ID der bereitstellenden Stelle. Das sagt nicht, für wen die Regel gilt. |
| ↳ `bereitgestellt_von.belege`          | [Belegliste](#belege) · Veröffentlichung oder Nachricht der bereitstellenden Stelle. |
| `dokument_id`                          | Eindeutige interne `r…`-ID, passend zum Ordnernamen. **Kein Beleg nötig.** |
| **`gilt_fuer`**                        | **Liste:** Ein Eintrag pro direkt genannter Stelle. Siehe [geplante Geltungsregeln](#geplante-geltungsregeln). |
| ↳ `stellen_id`                         | Interne `bs…`-ID der Stelle, nicht ihre FragDenStaat-ID. |
| ↳ `belege`                             | [Belegliste](#belege) · Geltung der konkreten Regel für diese Stelle, etwa im Geltungsabschnitt. |
| **`gilt_nicht_fuer`**                  | **Optionale Liste:** Ein Eintrag pro `bs…`-ID, die die Regel ausdrücklich ausnimmt. |
| ↳ `stellen_id`                         | Interne `bs…`-ID einer Stelle, die über eine Auswahl oder über „Gilt auch für“ hinzukäme. Eine direkt unter `gilt_fuer` genannte Stelle kann hier nicht noch einmal stehen. |
| ↳ `belege`                             | [Belegliste](#belege) · Ausnahme für die jeweilige Stelle. |
| **`tarifgebiet`**                      | **Liste:** Ein Eintrag pro räumlichem Tarifgebiet laut Vertrag. |
| ↳ `gebiet`                             | Räumliches Tarifgebiet laut Quelle. |
| ↳ `belege`                             | [Belegliste](#belege) · Tarifklausel und räumliche Einschränkungen. |
| **`unterzeichnet_am`**                 | Datum der Unterzeichnung (`JJJJ-MM-TT`) |
| ↳ `unterzeichnet_am.belege`            | [Belegliste](#belege) · Datum der Unterzeichnung, etwa bei den Unterschriften. |
| **`inkrafttreten`**                    | Beginn der Geltung (`JJJJ-MM-TT`), nicht automatisch das Unterzeichnungsdatum |
| ↳ `inkrafttreten.belege`               | [Belegliste](#belege) · Bestimmung zum Beginn der Geltung. |
| **`gueltig_bis`**                      | Belegtes Ende der Geltung (`JJJJ-MM-TT`). Ein Kündigungstermin allein reicht nicht. |
| ↳ `gueltig_bis.belege`                 | [Belegliste](#belege) · Befristung, Aufhebung oder sonstiger Nachweis für das Ende. |
| **`heutige_geltung`**                  | Gilt noch oder gilt nicht mehr. Ohne Beleg bleibt das Feld leer; die Anzeige lautet „Nicht geprüft“. |
| ↳ `heutige_geltung.belege`             | [Belegliste](#belege) · Aktueller Status genau dieser Fassung. |
| **Volltext**                           | Transkribierter Wortlaut im Markdown-Text unter dem YAML-Kopf. Es gibt keinen YAML-Schlüssel `volltext`; die folgenden Angaben stehen als Schlüssel mit Punkt im YAML-Kopf. |
| ↳ `volltext.belege`                    | [Belegliste](#belege) · Original dieser Fassung. In der Bemerkung angeben, welche Teile transkribiert oder nur verlinkt sind. |
| ↳ `volltext.link_zum_dokument_im_repo` | Optional: Dateiname der vorhandenen PDF-Kopie in `dokumente/`, z. B. `original.pdf` |
| ↳ `volltext.transkriptionsstatus`      | `nicht_transkribiert`, `teilweise` oder `vollstaendig`. Gilt nur für das Hauptdokument. |
| **`anlagen`**                          | **Liste:** Ein eigener Eintrag pro Anlage, in der Reihenfolge des Originals. |
| ↳ `bezeichnung`                        | Bezeichnung laut Original, z. B. „Anlage 1: Antragsformular“ |
| ↳ `belege`                             | [Belegliste](#belege) · Original dieser Anlage oder die ausdrückliche Nennung im Hauptdokument, falls sie fehlt. |
| ↳ `link_zum_dokument_im_repo`          | Optional: Dateiname der vorhandenen PDF-Kopie dieser Anlage in `dokumente/`, z. B. `anlage-1.pdf` |
| ↳ `transkriptionsstatus`               | Derselbe Status wie beim Volltext, aber nur für diese Anlage |
| **`verwandte_themen`**                 | **Liste:** Redaktionelle Schlagwörter, z. B. „Homeoffice“ oder „Datenschutz“. **Kein Beleg nötig.** |
| **`ersetzt`**                          | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer abgelösten Regel. |
| ↳ `dokument_id`                        | `r…`-ID der vorhandenen Vorgängerregel. |
| ↳ `belege`                             | [Belegliste](#belege) · Ablösung der genannten Vorgängerregel. |
| **`ersetzt_durch`**                    | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer Nachfolgeregel. |
| ↳ `dokument_id`                        | `r…`-ID der vorhandenen Nachfolgeregel. |
| ↳ `belege`                             | [Belegliste](#belege) · Nachfolgeregel und Bezug zur abgelösten Regel. |
| **`ergaenzt`**                         | Bei `regeltyp: ergaenzung` ist mindestens eine Hauptregel Pflicht. Bei anderen Regeltypen entfällt das Feld. |
| ↳ `dokument_id`                        | `r…`-ID einer vorhandenen anderen Regel. Jede Zielregel nur einmal angeben. |
| ↳ `belege`                             | [Belegliste](#belege) · Ergänzung genau dieser Hauptregel und betroffene Passage. |

Eine Ergänzung liegt einmal als selbstständige Regel unter `Vereinbarungen/`, auch wenn sie mehrere Hauptregeln ergänzt. Gültigkeit, Volltext und Anlagen gehören zur Ergänzung selbst. Die Ansicht kann bei jeder Hauptregel unter „Ergänzungsvereinbarungen“ auf denselben Datensatz zurückverweisen; der Rückverweis wird nicht im Markdown der Hauptregel gepflegt. Gültigkeit und Geltungsbereich werden zwischen den Regeln nicht automatisch übertragen.

### Zulässige Regeltypen

| Abgeleitete Art | Werte für `regeltyp` |
| --------------- | --- |
| `vereinbarung`  | `dienstvereinbarung`, `rahmendienstvereinbarung`, `einzelrahmendienstvereinbarung`, `ergaenzung`, `betriebsvereinbarung`, `gesamtbetriebsvereinbarung`, `konzernbetriebsvereinbarung`, `integrationsvereinbarung`, `inklusionsvereinbarung`, `hamburger_regelung_paragraf_93`, `schleswig_holstein_regelung_paragraf_59`, `satzung`, `verhaltenskodex`, `leitbild`, `tarifvertrag` |
| `weisung`       | `dienstanweisung`, `geschaeftsanweisung`, `fachliche_weisung`, `dienstvorschrift`, `organisationsverfuegung`, `richtlinie`, `erlass`, `leitlinie`, `verwaltungsvorschrift`, `hausanordnung`, `hausordnung`, `schulordnung`, `belehrungsinhalte` |

`fachliche_weisung` steht für Dokumente, die sich ausdrücklich so bezeichnen, etwa in den [Weisungssammlungen der Bundesagentur für Arbeit](https://www.arbeitsagentur.de/ueber-uns/veroeffentlichungen/gesetze-und-weisungen). Die Fundstelle muss den Typ der konkreten Fassung belegen. Die Ablage ist `Weisungen/`. Nicht aus dem Herausgeber oder der Überschrift einer Webseite allein ableiten.

`hausanordnung` steht für eine von der herausgebenden Stelle als Hausanordnung bezeichnete interne Weisung. Sie ist keine `hausordnung` und nicht gleichbedeutend mit einer Hausmitteilung. Eine belegte Verwendung der Bezeichnung beim Ministerium gilt nicht automatisch für nachgeordnete Stellen; `fragdenstaat.parent` ist nur eine organisatorische Zuordnung. Einzelne Anordnungen liegen unter `Weisungen/`.

`belehrungsinhalte` bezeichnet veröffentlichte Inhalte einer Belehrung, zum Beispiel Verhaltens- und Sicherheitsregeln für Schülerinnen und Schüler. Eine allgemeine Informationsseite oder ein bloßer Hinweis auf eine Belehrung genügt dafür nicht. Die Belehrungsinhalte werden getrennt von Schul- und Hausordnungen unter `Weisungen/` erfasst.

**§ 59 MBG Schleswig-Holstein** (`schleswig_holstein_regelung_paragraf_59`) bezeichnet Vereinbarungen nach § 59 des Mitbestimmungsgesetzes Schleswig-Holstein. Sie liegen unter `Vereinbarungen/`. Das konkrete Dokument oder seine amtliche Veröffentlichung muss die Rechtsgrundlage belegen. Eine örtliche Dienstvereinbarung, die eine solche Vereinbarung nur umsetzt, behält ihren eigenen Typ. Geltungsbereich und heutige Geltung werden nicht aus dem Regeltyp abgeleitet. [Amtliches Beispiel](https://verkuendungsportal.schleswig-holstein.de/home/amtsblatt/ab_veroeffentlichungen/2025/09_September/2025-335).

### Geplante Geltungsregeln

Die folgenden Regeln sind ein Vorschlag für die Redaktion. Dieser Stand der Dokumentation ändert weder den GitHub-Check noch die Anzeige auf der Website. `regeltyp` bleibt in allen Fällen Pflicht; `heutige_geltung` wird separat belegt.

| Fall                                                                           | Geplanter Umgang mit `gilt_fuer` |
| ------------------------------------------------------------------------------ | --- |
| Neu aufgenommene Regel ohne die folgenden Ausnahmen                            | Mindestens eine direkt belegte Stelle. |
| `tarifvertrag`                                                                 | `gilt_fuer` ist nicht Pflicht. Zusätzlich zum Tarifgebiet dürfen ausdrücklich belegte Stellen unter `gilt_fuer` stehen. Das Tarifgebiet allein erzeugt keine Stellenliste. Fehlen beide Angaben, ist die Zuordnung offen. |
| `hamburger_regelung_paragraf_93` und `schleswig_holstein_regelung_paragraf_59` | `gilt_fuer` soll bei diesen Typen nicht Pflicht sein. Ein automatischer Grundbereich ist erst möglich, wenn die Kriterien und Ausnahmen je Typ belegt und technisch umgesetzt sind. Bis dahin nur belegte Stellen zuordnen. |

**Hamburg (§ 93 HmbPersVG):** Prüfen, welche Behörden und nachgeordneten Stellen tatsächlich in den Grundbereich fallen. Eine Hamburger Zuständigkeit, eine organisatorische Zuordnung oder der Oberbegriff „Behörde“ reichen dafür allein nicht. Ob `bs2145` allgemein ausgeschlossen ist oder nur bei einzelnen Vereinbarungen, bleibt offen.

**Schleswig-Holstein (§ 59 MBG):** Kriterien und Ausnahmen für einen Grundbereich sind noch offen. Aus dem Regeltyp allein folgt keine automatische Zuordnung.

Wenn später ein Grundbereich umgesetzt wird, stehen **allgemeine Ausnahmen** bei dessen Definition. **Ausnahmen einzelner Dokumente** stehen mit Beleg in `gilt_nicht_fuer`. Eine Stelle zugleich direkt in `gilt_fuer` zu nennen und auszuschließen, ist ein Widerspruch.
### Hinweise zur Anwendung

- **Geltung:** Die Website soll die belegten weiteren Stellen beim Regeltyp ergänzen und danach die Ausnahmen dieser Regel abziehen. Bloße Unterstellung oder ein passendes Tarifgebiet belegen nicht, dass die Regel für eine Stelle gilt.
- **Auswahl in `gilt_auch_fuer`:** Alle gesetzten Kriterien eines Eintrags müssen vollständig zutreffen, ohne Beachtung der Groß- und Kleinschreibung. Nicht gesetzte Kriterien sind keine Pflicht. Mehrere Einträge werden zusammengeführt. `fragdenstaat.jurisdiction` meint die eigene FragDenStaat-Zuständigkeit der Zielstelle, nicht ihre organisatorische Zuordnung unter `zugeordnet_zu`. Die Auswahl braucht einen Beleg für die Weitergeltung; ein passender Filter allein reicht nicht.
- **Original und Kopie:** FragDenStaat-Links führen zur öffentlichen Dokumentvorschau (`/dokumente/…`) oder zur Anhangsvorschau im Anfrageverlauf (`/anfrage/…/anhang/…`). Direkte URLs der Medien-Domain `media.frag-den-staat.de` und der Pfad `fragdenstaat.de/files/…` sind in den Textdaten verboten, auch bei Titelbelegen, im Regeltext und in `vorschlaege.json`. Zum Prüfen des Originals darf das auf der Vorschauseite eingebettete PDF geöffnet werden; gespeichert wird die Vorschau-Adresse. Für eine vorhandene PDF-Kopie in `dokumente/` reicht im Feld `link_zum_dokument_im_repo` der Dateiname. Bilder liegen in `bilder/` und werden nur im Markdown-Transkript eingebunden.
- **Fehlende Anlage** – Die Fundstelle im Hauptdokument belegt nur, dass die Anlage genannt wird. In `belege` die genaue Passage und den Hinweis „Anlage liegt nicht vor“ festhalten. Keine URL für ein ungesehenes Original ergänzen. Anfragen gehören nicht in den Regel-Datensatz.

## Stellen

`stellen_id` und der belegte Anzeigename `name` sind Pflicht. Die Nachweise für den Anzeigenamen stehen in `name.belege`. Als Namensbeleg reicht die Quelle, aus der der Anzeigename tatsächlich stammt, etwa das FragDenStaat-Profil oder der Wikidata-Eintrag. Der FragDenStaat-Name steht zusätzlich unter `fragdenstaat.name`. Ein separates Feld `wikidata.name` ist im aktuellen Format noch nicht vorgesehen.

Die Angaben unter `fragdenstaat` und `wikidata` werden eingerückt. Sie geben den Stand der jeweiligen Quelle wieder. `letzter_abgleich` ist unser Abrufdatum, nicht das Datum der letzten Änderung an der Quelle.

| Datenfeld                        | Was kommt rein? |
| -------------------------------- | --- |
| `stellen_id`                     | Unsere eindeutige `bs…`-ID. Kein Beleg nötig. |
| **`name`**                       | Name, den Betriebsregeln anzeigt |
| ↳ `name.belege`                  | [Belegliste](#belege) · Quelle und Schreibweise des Anzeigenamens. |
| **`fragdenstaat`**               | Angaben aus der FragDenStaat-Behördenliste |
| ↳ `id`                           | Numerische Behörden-ID. Den FragDenStaat-Profillink erzeugen wir daraus. |
| ↳ `name`                         | Name laut FragDenStaat |
| ↳ `address`                      | Anschrift als Text |
| ↳ `url`                          | Website der Stelle selbst |
| ↳ `email`                        | Öffentliches Funktionspostfach, falls hinterlegt |
| ↳ **`jurisdiction`**             | Zuständigkeit laut FragDenStaat, entweder als Text oder als Objekt mit den folgenden Feldern. |
| │ ↳ `id`                         | Numerische ID der Zuständigkeit, nicht die ID der Behörde. |
| │ ↳ `name`                       | Name der Zuständigkeit, z. B. „Bund“. |
| ↳ `laws`                         | **Liste** öffentlicher URLs zu den bei FragDenStaat zugeordneten Informationszugangsregeln. |
| ↳ `parent`                       | API-Link zur übergeordneten Stelle, falls hinterlegt |
| ↳ `wikidata_item`                | Q-ID des verknüpften Wikidata-Eintrags laut FragDenStaat, falls hinterlegt. |
| ↳ `letzter_abgleich`             | Datum unseres letzten erfolgreichen Abgleichs |
| **`ist_eine`**                   | **Optionale Liste:** eine Zeile pro belegter Stellenart. |
| ↳ `bezeichnung`                  | Exakte Schreibweise aus der Liste [Zulässige Stellentypen](#zulässige-stellentypen). |
| ↳ `belege`                       | [Belegliste](#belege) · Bezeichnung der Stellenart in der Quelle. |
| ↳ **`zugeordnet_zu`**            | Optionale **Liste:** belegte Beziehungen der Stelle in dieser Funktion. Pro Eintrag genau ein Ziel: `stellen_id` oder `fragdenstaat.jurisdiction`. |
| │ ↳ `stellen_id`                 | Interne `bs…`-ID der Zielstelle, nicht die FragDenStaat-ID. Alternative zur Zuständigkeit. |
| │ ↳ `fragdenstaat.jurisdiction`  | Name der Ziel-Zuständigkeit wie bei FragDenStaat, z. B. „Schleswig-Holstein“ für ein Landesministerium. Alternative zur Stellen-ID. Keine automatische Zuordnung zu den einzelnen Stellen im Land. |
| │ ↳ `beziehungsart`              | Bei neuen oder geänderten Zuordnungen ist genau eine [Beziehungsart](#beziehungsarten) Pflicht. |
| │ ↳ `kapitalanteil`              | Optionaler Kapitalanteil der Stelle am Ziel in Prozent. Nur bei `beziehungsart: beteiligung`. |
| │ ↳ `stimmrechtsanteil`          | Optionaler Stimmrechtsanteil der Stelle am Ziel in Prozent. Nur bei `beziehungsart: beteiligung`. |
| │ ↳ `belege`                     | [Belegliste](#belege) · Art und Richtung dieser Beziehung. Jede angegebene Quote muss durch mindestens eine Quelle der Liste belegt sein. |
| **`wikidata`**                   | Angaben aus Wikidata |
| ↳ `id`                           | Wikidata-Q-ID |
| ↳ `P31`                          | **Liste** von Q-IDs: Stellenarten, z. B. Schule, Unternehmen oder Gewerkschaft. |
| ↳ `P1454`                        | **Liste** von Q-IDs: Rechtsformen, z. B. GmbH oder eingetragener Verein. |
| ↳ `P749`                         | **Liste** von Q-IDs: Übergeordnete Organisationen. |
| ↳ `P127`                         | **Liste** von Q-IDs: Eigentümer. |
| ↳ `P797`                         | **Liste** von Q-IDs: Aufsichtsbehörden. |
| ↳ `P159`                         | **Liste** von Q-IDs: Sitze der Stelle. |
| ↳ `P6744`                        | **Liste** numerischer FragDenStaat-IDs laut Wikidata, zum Rückabgleich. |
| ↳ `letzter_abgleich`             | Datum unseres letzten erfolgreichen Abgleichs |
| **`hat_regeltypen`**             | **Optionale Liste:** ein Eintrag pro belegtem Regeltyp. |
| ↳ `regeltyp`                     | Einer der [zulässigen Regeltypen](#zulässige-regeltypen). |
| ↳ `belege`                       | [Belegliste](#belege) · Geltung des Regeltyps bei der Stelle. |
| ↳ **`namensliste`**              | Block direkt unter diesem Regeltyp |
| │ ↳ `status`                     | `vollstaendig`, `teilweise` oder `unbekannt`. Gemeint sind Titel, nicht Volltexte. |
| │ ↳ `belege`                     | [Belegliste](#belege) · Liste oder Antwort, die den Titelstand bestätigt. Bei `unbekannt` ohne Nachweis weglassen. |
| │ ↳ `eingegangen_am`             | Wann die Liste angekommen ist, falls bekannt |
| │ ↳ **`anfragen`**               | Optionale **Liste:** ein Eintrag pro Anfrage zu dieser Namensliste |
| │  ↳ `url`                       | Link zur Anfrage |
| │  ↳ `reaktion`                  | Z. B. Liste geliefert, Eingrenzung erbeten, Kosten angekündigt, abgelehnt. Sichtbar in Redaktion und GitHub-Markdown, nicht auf der öffentlichen Website. |
| │  ↳ `antwort`                   | Link zur konkreten Antwort. Pflicht, wenn eine `reaktion` eingetragen wird. |
| ↳ **`gilt_auch_fuer`**           | Optionale **Liste:** je Eintrag eine weitere Stelle oder eine belegte Auswahl. Die Namensliste selbst wird nicht übertragen. |
| │ ↳ `stellen_id`                 | Genau eine weitere `bs…`-ID als Alternative zu `auswahl`. |
| │ ↳ **`auswahl`**                | Alternativ zu `stellen_id` mindestens ein Kriterium. Alle Kriterien desselben Eintrags müssen erfüllt sein (UND). |
| │  ↳ `ist_eine`                  | Belegte Stellenart aus `ist_eine[].bezeichnung`, für neue Auswahlen in der Schreibweise aus [Zulässige Stellentypen](#zulässige-stellentypen). |
| │  ↳ `fragdenstaat.jurisdiction` | Exakte FragDenStaat-Zuständigkeit (Name). Keine anderen FragDenStaat- oder Wikidata-Felder. |
| │  ↳ `hat_regeltypen.regeltyp`   | Einer der direkt belegten Regeltypen. [Zulässige Regeltypen](#zulässige-regeltypen). |
| │ ↳ `belege`                     | [Belegliste](#belege) · Weitergeltung für diese konkrete Stelle oder die gesamte Auswahl. |
| **`hat_regeltypen_nicht`**       | **Optionale Liste:** ein Eintrag pro nachweislich nicht geltendem Regeltyp. Derselbe Typ darf nicht zugleich in der Positivliste stehen. |
| ↳ `regeltyp`                     | Einer der [zulässigen Regeltypen](#zulässige-regeltypen), der für diese Stelle nachweislich nicht gilt. |
| ↳ `belege`                       | [Belegliste](#belege) · Antwort oder Regelung, die diesen Typ ausdrücklich ausschließt. |
| **`tarifbereiche`**              | Optionale **Liste:** ein Eintrag pro belegter Zuordnung. Kein zusätzliches Branchen- oder Tarifgebietsfeld bei der Stelle. |
| ↳ `tarifbereich`                 | Z. B. „Metall- und Elektroindustrie in Bayern“ |
| ↳ `belege`                       | [Belegliste](#belege) · Zuordnung zum Tarifbereich, gegebenenfalls für einen einzelnen Standort. |

**Status je Stelle und Regeltyp:** In `hat_regeltypen` bedeutet **gilt**, in `hat_regeltypen_nicht` bedeutet **gilt nicht**. Steht ein Typ in keiner Liste, ist er **unbekannt** (noch zu prüfen). Dieser Status wird berechnet, nicht gespeichert. „Unbekannt“ ist kein Beleg für Geltung. Der Stand der Namensliste und die Weitergeltung einzelner Regeln werden getrennt erfasst.

Bei Stellen ist nur `hat_regeltypen` die Positivliste. Für die Auswahl nach einem direkt belegten positiven Regeltyp gilt der Pfad `hat_regeltypen.regeltyp`. Der Schlüssel `regeltyp` benennt den konkreten Typ innerhalb eines Listeneintrags.

### Beziehungsarten

Die **Stelle** ist der Datensatz, in dem die Beziehung steht. Das **Ziel** ist die referenzierte Stelle oder Zuständigkeit. Für dasselbe Ziel sind mehrere Einträge möglich, wenn unterschiedliche Beziehungsarten jeweils belegt sind. Die umgekehrte Ansicht wird aus derselben Beziehung erzeugt, nicht als zweiter Datensatz gepflegt.

| Beziehungsart        | Bedeutung |
| -------------------- | --- |
| `zugehoerigkeit`     | Die Stelle gehört zur angegebenen FragDenStaat-Zuständigkeit. |
| `geschaeftsbereich`  | Die Stelle liegt im Geschäftsbereich der Zielstelle. Die unmittelbare Nachordnung bleibt offen. |
| `nachordnung`        | Die Stelle ist dem Ziel organisatorisch nachgeordnet. |
| `rechtsaufsicht`     | Die Stelle übt die Rechtsaufsicht über das Ziel aus. |
| `fachaufsicht`       | Die Stelle übt die Fachaufsicht über das Ziel aus. |
| `dienstaufsicht`     | Die Stelle übt die Dienstaufsicht über das Ziel aus. |
| `organaufsicht`      | Die Stelle übt die Organaufsicht über das Ziel aus. |
| `fachzustaendigkeit` | Die Stelle ist für das Ziel fachlich zuständig. Das allein belegt keine Aufsicht. |
| `weisungsbefugnis`   | Die Stelle darf dem Ziel im belegten Umfang Weisungen erteilen. |
| `beteiligung`        | Die Stelle ist unmittelbar am Ziel beteiligt. |

Jede neue oder geänderte Zuordnung enthält genau eine `beziehungsart`. Für `zugehoerigkeit` ist das Ziel `fragdenstaat.jurisdiction`, für die anderen Beziehungen `stellen_id`. Weitere Quellen für dieselbe Beziehung kommen in deren `belege`. Unveränderte Altzuordnungen ohne Typ werden bei der Umstellung nicht automatisch typisiert. Die Beziehungsart wird erst nachgetragen, wenn sie belegt ist.

`kapitalanteil` und `stimmrechtsanteil` sind nur bei `beziehungsart: beteiligung` zulässig und unabhängig voneinander optional. Die Werte sind Prozentzahlen von 0 bis 100 einschließlich, ohne Prozentzeichen; Dezimalwerte wie `12.5` sind zulässig. `0` bedeutet nachweislich kein entsprechender Anteil. Fehlt der Wert, ist er nicht belegt. Aus einem Anteil wird der andere nicht abgeleitet. In `bemerkung` des jeweiligen Belegs angeben, welche Quote er bestätigt und für welchen Stichtag, sofern bekannt.

**Ableitung:** Eine Rückansicht wie „Rechtsaufsicht durch …“ oder „Beteiligt an dieser Stelle: …“ darf aus dem gespeicherten Eintrag erzeugt werden. Daraus folgen keine weiteren organisatorischen Zuordnungen und kein Geltungsbereich von Regeln.

### Zulässige Stellentypen

Die Tabelle beschreibt den geplanten Katalog für `ist_eine[].bezeichnung` und `hat_regeltypen[].gilt_auch_fuer[].auswahl.ist_eine`. Für den aktiven Bestand zählt die Liste `stellentypen` im [Prüfschema des Basisbranches](PRUEFSCHEMA-V2.json). Sie beschränkt weder `wikidata.P31` noch `wikidata.P1454`.

| Stellentyp (exakte Schreibweise)   | Gruppe                           | Oberbegriff         |
| ---------------------------------- | -------------------------------- | ------------------- |
| `Oberste Landesbehörde`            | Allgemeine Verwaltungsebene      | `Behörde`           |
| `Landesoberbehörde`                | Allgemeine Verwaltungsebene      | `Behörde`           |
| `Untere Landesbehörde`             | Allgemeine Verwaltungsebene      | `Behörde`           |
| `Landesbehörde`                    | Allgemeine Verwaltungsebene      | `Behörde`           |
| `Amt`                              | Organisation                     | `Behörde`           |
| `Zugeordnetes Amt`                 | Organisation                     | `Behörde`           |
| `Gemeinsame Behörde`               | Organisation                     | `Behörde`           |
| `Amtsgericht`                      | Fachliche Stellenart             | `Behörde`           |
| `Institut`                         | Fachliche Stellenart             |                     |
| `Justizvollzugsanstalt`            | Fachliche Stellenart             | `Behörde`           |
| `Landesarchiv`                     | Fachliche Stellenart             | `Behörde`           |
| `Landeskriminalamt`                | Fachliche Stellenart             | `Behörde`           |
| `Landespolizeiamt`                 | Fachliche Stellenart             | `Behörde`           |
| `Polizeidirektion`                 | Fachliche Stellenart             | `Behörde`           |
| `Schulamt`                         | Fachliche Stellenart             | `Behörde`           |
| `AöR`                              | Öffentlich-rechtliche Rechtsform |                     |
| `Landesbetrieb`                    | Öffentliche Organisationsform    | `Staatliche Stelle` |
| `Einzelunternehmen`                | Unternehmensform                 | `Unternehmen`       |
| `e.K.`                             | Registerzusatz                   | `Unternehmen`       |
| `GbR`                              | Personengesellschaft             | `Unternehmen`       |
| `eGbR`                             | Personengesellschaft             | `Unternehmen`       |
| `OHG`                              | Personengesellschaft             | `Unternehmen`       |
| `KG`                               | Personengesellschaft             | `Unternehmen`       |
| `GmbH & Co. KG`                    | Personengesellschaft             | `Unternehmen`       |
| `UG (haftungsbeschränkt) & Co. KG` | Personengesellschaft             | `Unternehmen`       |
| `AG & Co. KG`                      | Personengesellschaft             | `Unternehmen`       |
| `Stiftung & Co. KG`                | Personengesellschaft             |                     |
| `PartG`                            | Personengesellschaft             |                     |
| `PartG mbB`                        | Personengesellschaft             |                     |
| `GmbH`                             | Kapitalgesellschaft              | `Unternehmen`       |
| `gGmbH`                            | Kapitalgesellschaft              | `Unternehmen`       |
| `UG (haftungsbeschränkt)`          | Kapitalgesellschaft              | `Unternehmen`       |
| `gUG (haftungsbeschränkt)`         | Kapitalgesellschaft              | `Unternehmen`       |
| `AG`                               | Kapitalgesellschaft              | `Unternehmen`       |
| `gAG`                              | Kapitalgesellschaft              | `Unternehmen`       |
| `KGaA`                             | Kapitalgesellschaft              | `Unternehmen`       |
| `GmbH & Co. KGaA`                  | Kapitalgesellschaft              | `Unternehmen`       |
| `eG`                               | Genossenschaft                   | `Unternehmen`       |
| `VVaG`                             | Versicherungsverein              |                     |
| `Staatliche Stelle`                | Überbegriff                      |                     |
| `Behörde`                          | Überbegriff                      | `Staatliche Stelle` |
| `Verein`                           |                                  |                     |

Die Spalte „Oberbegriff“ dient der Orientierung und Suche. Ein leeres Feld lässt die Einordnung offen. Aus einem Oberbegriff folgt keine automatische Erweiterung des Geltungsbereichs.

Neue Typen sind erst nach ihrer Aufnahme ins Prüfschema für neue Einträge verfügbar. Unveränderte Altbezeichnungen dürfen bestehen bleiben.
