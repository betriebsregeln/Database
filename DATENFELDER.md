<img width="1208" height="752" alt="image" src="https://github.com/user-attachments/assets/0319541e-414b-4e5c-81d7-c580d84be358" />

# Datenfelder

[Zulässige Quellen](#zulässige-quellen) · [Zulässige Belegarten](#zulässige-belegarten) · [Regeln](#regeln) · [Stellen](#stellen)
[Importanleitung](IMPORT.md) · [Prüfanleitung](PRUEFEN.md)

Diese Seite beschreibt das Markdown-Format für Betriebsregeln.

Widersprüchliche Belege müssen redaktionell geprüft werden.
Die Anzahl der Belege entscheidet nicht über die Richtigkeit einer Aussage.

Der aktuelle Datenbestand bildet den zuletzt redaktionell bestätigten Sachstand ab. Historische Änderungen sind über die Versionsgeschichte des Git-Repositories nachvollziehbar. Das Commit-Datum dokumentiert die Änderung am Datensatz. Wann die Änderung in der Realität wirksam wurde, ergibt sich nur aus den Quellen.

Der GitHub-Check prüft das Format anhand von [PRUEFSCHEMA-V2.json](PRUEFSCHEMA-V2.json). Die hier beschriebenen Beleglisten und Belegarten sind ein Entwurf.

## Zulässige Quellen

Für jede `fundstelle` ist eine öffentlich zugängliche URL erforderlich. Verlinke möglichst direkt auf die Passage, das Dokument oder die konkrete Antwort. In `bemerkung` steht, welche Aussage die Quelle belegt und wo sie zu finden ist. Mehrere Quellen zur selben Aussage erhalten jeweils einen eigenen Eintrag in der Belegliste.

| Quelle                                    | Wofür eignet sie sich? |
| ----------------------------------------- | --- |
| Originaldokument oder Veröffentlichung    | Titel, Regeltyp, Wortlaut, Geltungsbereich und Daten, soweit dort genannt. |
| Namensliste oder schriftliche Auskunft    | Genannte Titel, bestätigte Geltung, Ausnahmen und Umfang der Liste. Eine Titelliste allein belegt keinen Volltext. |
| Organisationsplan, Satzung oder Register  | Stellenart, Zuordnung und Richtung einer Beziehung. Bei Beteiligungen muss die jeweilige Quote ausdrücklich belegt sein. |
| Offizielle Website oder Impressum         | Name, Rechtsform und ausdrücklich beschriebene Aufgaben oder Zuständigkeiten. |
| FragDenStaat-Profil oder Wikidata-Eintrag | Dort verzeichnete Angaben, etwa der Anzeigename oder eine externe ID. Daraus allein folgt keine Regelgeltung. |

Auch andere öffentlich zugängliche Quellen sind zulässig, wenn sie die konkrete Aussage nachvollziehbar belegen. Bei einer Anfrage belegt der Fragetext nur, was angefragt wurde. Für den Inhalt der Antwort die Nachricht oder den Anhang verlinken.

Neue oder geänderte Links in Stellen und Regeln ohne Tracking-Parameter eintragen (z. B. `utm_source`, `gclid` oder `fbclid`). Nötige Parameter wie `?page=1` bleiben erhalten. Unveränderte Links im Bestand müssen nicht nachträglich bereinigt werden.

Bei Dokumenten auf FragDenStaat führt der Link zur öffentlichen Dokumentvorschau (`/dokumente/…`) oder zur Anhangsvorschau im Anfrageverlauf (`/anfrage/…/anhang/…`). Direkte URLs der Medien-Domain `media.frag-den-staat.de` und der Pfad `fragdenstaat.de/files/…` sind in den Textdaten verboten, auch bei Titelbelegen, im Regeltext und in `vorschlaege.json`. Zum Prüfen des Originals darf das auf der Vorschauseite eingebettete PDF geöffnet werden. Gespeichert wird die Vorschau-Adresse.

## Zulässige Belegarten

`Belegart` beschreibt die Funktion des einzelnen Belegs für die jeweilige Aussage. Verwende genau eine der folgenden Schreibweisen, wenn du eine Belegart angibst.

| Wert          | Wann verwenden?                                                           | Beispiel |
| ------------- | ------------------------------------------------------------------------- | --- |
| `Bestätigung` | Die Quelle stützt den erfassten Wert. Das gilt auch für den ersten Beleg. | Eine Namensliste nennt den erfassten Titel. |
| `Ergänzung`   | Die Quelle liefert ein zusätzliches Detail zur selben Aussage.            | Das Original präzisiert den in der Namensliste abgekürzten Titel. |
| `Korrektur`   | Die Quelle belegt, dass eine bisherige Angabe berichtigt werden muss.     | Die Stelle korrigiert ein zuvor falsch angegebenes Datum. |

Bei einer Korrektur in `bemerkung` nennen, was berichtigt wurde. Den bestätigten Wert im Datenfeld aktualisieren und frühere Fassungen über Git nachvollziehen. Bei ungeklärten Widersprüchen entscheidet die Redaktion. Die Belegart `Ergänzung` ist unabhängig vom Regeltyp `ergaenzung`.

## Regeln

Pfeile zeigen, welche Angaben zusammengehören. Bei **Liste** wird der eingerückte Block einmal pro Eintrag wiederholt. Die Pfeile selbst gehören nicht ins YAML.

| Datenfeld                              | Was kommt rein?                                                               | Bedingungen |
| -------------------------------------- | ----------------------------------------------------------------------------- | --- |
| **`titel`**                            | Wortlaut des Titels                                                           | Pflicht. |
| ↳ `titel.belege`                       | **Liste** · Titel im Original oder in der Namensliste                         | Mindestens ein Beleg. |
| │ ↳ `fundstelle`                       | Link zum Original oder zur Namensliste                                        | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wo der Titel steht, z. B. „Seite 1, Überschrift“                              |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`regeltyp`**                         | Dokumenttyp, z. B. `rahmendienstvereinbarung`.                                | Pflicht. Nur [zulässige Regeltypen](#zulässige-regeltypen). |
| ↳ `regeltyp.belege`                    | **Liste** · Einordnung der konkreten Fassung                                  | Mindestens ein Beleg. |
| │ ↳ `fundstelle`                       | Link zum Dokument oder zur amtlichen Einordnung                               | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Woran der Typ erkennbar ist, z. B. „Präambel, Absatz 2“                       |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`sprache`**                          | Sprache des Dokuments, z. B. `de`                                             |  |
| ↳ `sprache.belege`                     | **Liste** · Sprache des Haupttextes                                           | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur geprüften Fassung                                                    | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | In welcher Sprache der Haupttext verfasst ist                                 |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`bereitgestellt_von`**               | `bs…`-ID der bereitstellenden Stelle. Das sagt nicht, für wen die Regel gilt. |  |
| ↳ `bereitgestellt_von.belege`          | **Liste** · Bereitstellung durch die genannte Stelle                          | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Veröffentlichung oder zur Nachricht mit dem Dokument                 | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wer das Dokument auf welchem Weg bereitgestellt hat                           |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| `dokument_id`                          | Eindeutige interne `r…`-ID                                                    | Pflicht. Muss zum Ordnernamen passen. Kein Beleg nötig. |
| **`gilt_fuer`**                        | Liste der direkt genannten Stellen                                            | Je Stelle ein Eintrag. Siehe [geplante Geltungsregeln](#geplante-geltungsregeln). |
| ↳ `stellen_id`                         | Interne `bs…`-ID der Stelle, nicht ihre FragDenStaat-ID.                      |  |
| ↳ `belege`                             | **Liste** · Geltung für diese Stelle                                          | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zum Geltungsabschnitt oder zur bestätigenden Antwort                     | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wo die Stelle genannt wird und warum die Regel für sie gilt                   |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`gilt_nicht_fuer`**                  | Liste der ausdrücklich ausgenommenen Stellen                                  | Optional. Je Stelle ein Eintrag. |
| ↳ `stellen_id`                         | `bs…`-ID einer über Auswahl oder `gilt_auch_fuer` erfassten Stelle            | Darf nicht zugleich direkt in `gilt_fuer` stehen. |
| ↳ `belege`                             | **Liste** · Ausnahme für diese Stelle                                         | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Ausnahmeklausel oder zur ausdrücklichen Bestätigung                  | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche Stelle die Quelle in welchem Umfang ausnimmt                           |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`tarifgebiet`**                      | **Liste:** Ein Eintrag pro räumlichem Tarifgebiet laut Vertrag.               |  |
| ↳ `gebiet`                             | Räumliches Tarifgebiet laut Quelle.                                           |  |
| ↳ `belege`                             | **Liste** · Räumlicher Geltungsbereich                                        | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zum Tarifvertrag oder zur Gebietsklausel                                 | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wo das Gebiet und mögliche räumliche Einschränkungen stehen                   |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`unterzeichnet_am`**                 | Datum der Unterzeichnung (`JJJJ-MM-TT`)                                       |  |
| ↳ `unterzeichnet_am.belege`            | **Liste** · Datum der Unterzeichnung                                          | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur unterzeichneten Fassung                                              | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wo das Datum steht, z. B. „Letzte Seite, über den Unterschriften“             |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`inkrafttreten`**                    | Beginn der Geltung (`JJJJ-MM-TT`)                                             | Nicht automatisch mit der Unterzeichnung gleichsetzen. |
| ↳ `inkrafttreten.belege`               | **Liste** · Beginn der Geltung                                                | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Bestimmung über das Inkrafttreten                                    | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche Passage den Beginn festlegt und wie sich das Datum ergibt              |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`gueltig_bis`**                      | Belegtes Ende der Geltung (`JJJJ-MM-TT`)                                      | Ein Kündigungstermin allein reicht nicht. |
| ↳ `gueltig_bis.belege`                 | **Liste** · Ende der Geltung                                                  | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Befristung, Aufhebung oder sonstigen Bestätigung                     | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Woraus sich das tatsächliche Ende dieser Fassung ergibt                       |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`heutige_geltung`**                  | Gilt noch oder gilt nicht mehr                                                | Ohne Beleg weglassen. Anzeige „Nicht geprüft“. |
| ↳ `heutige_geltung.belege`             | **Liste** · Aktueller Status dieser Fassung                                   | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Statusbestätigung, Aufhebung oder Nachfolgeregelung                  | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche Fassung die Quelle zu welchem Stand bestätigt                          |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **Volltext**                           | Transkribierter Wortlaut unter dem YAML-Kopf                                  | Kein YAML-Schlüssel `volltext`. Die Angaben darunter sind Schlüssel mit Punkt. |
| ↳ `volltext.belege`                    | **Liste** · Original der erfassten Fassung                                    | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zum Original des Hauptdokuments                                          | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche Teile transkribiert oder nur verlinkt sind                             |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| ↳ `volltext.link_zum_dokument_im_repo` | Dateiname der PDF-Kopie in `dokumente/`, z. B. `original.pdf`                 | Optional. Nur für vorhandene Dateien. |
| ↳ `volltext.transkriptionsstatus`      | `nicht_transkribiert`, `teilweise` oder `vollstaendig`                        | Nur für das Hauptdokument. |
| **`anlagen`**                          | Liste der Anlagen                                                             | Ein Eintrag pro Anlage in der Reihenfolge des Originals. |
| ↳ `bezeichnung`                        | Bezeichnung laut Original, z. B. „Anlage 1: Antragsformular“                  |  |
| ↳ `belege`                             | **Liste** · Anlage oder deren Erwähnung im Hauptdokument                      | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Anlage oder, wenn sie fehlt, zum Hauptdokument                       | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wo die Anlage steht oder erwähnt wird und ob sie vorliegt                     |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| ↳ `link_zum_dokument_im_repo`          | Dateiname der PDF-Kopie in `dokumente/`, z. B. `anlage-1.pdf`                 | Optional. Nur für vorhandene Dateien. |
| ↳ `transkriptionsstatus`               | Derselbe Status wie beim Volltext, aber nur für diese Anlage                  |  |
| **`verwandte_themen`**                 | Liste redaktioneller Schlagwörter, z. B. „Homeoffice“ oder „Datenschutz“      | Kein Beleg nötig. |
| **`ersetzt`**                          | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer abgelösten Regel.          |  |
| ↳ `dokument_id`                        | `r…`-ID der vorhandenen Vorgängerregel.                                       |  |
| ↳ `belege`                             | **Liste** · Ablösung der Vorgängerregel                                       | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Ablösungsklausel oder zur bestätigenden Mitteilung                   | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche frühere Regel die aktuelle Fassung ablöst und wo das steht             |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`ersetzt_durch`**                    | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer Nachfolgeregel.            |  |
| ↳ `dokument_id`                        | `r…`-ID der vorhandenen Nachfolgeregel.                                       |  |
| ↳ `belege`                             | **Liste** · Ablösung durch die Nachfolgeregel                                 | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Nachfolgeregel oder zur bestätigenden Mitteilung                     | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wo die Quelle die Ablösung dieser Regel durch die Nachfolgeregel nennt        |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`ergaenzt`**                         | Liste der ergänzten Hauptregeln                                               | Bei `regeltyp: ergaenzung` mindestens ein Eintrag, sonst weglassen. |
| ↳ `dokument_id`                        | `r…`-ID einer vorhandenen anderen Regel                                       | Jede Zielregel nur einmal angeben. |
| ↳ `belege`                             | **Liste** · Ergänzung der angegebenen Hauptregel                              | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Ergänzung oder zur ausdrücklichen Bestätigung                        | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche Passage der Hauptregel ergänzt wird oder wo der Bezug steht            |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |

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
- **Kopien im Repository** – Für eine vorhandene PDF-Kopie in `dokumente/` reicht im Feld `link_zum_dokument_im_repo` der Dateiname. Bilder liegen in `bilder/` und werden nur im Markdown-Transkript eingebunden.
- **Fehlende Anlage** – Die Fundstelle im Hauptdokument belegt nur, dass die Anlage genannt wird. In `belege` die genaue Passage und den Hinweis „Anlage liegt nicht vor“ festhalten. Keine URL für ein ungesehenes Original ergänzen. Anfragen gehören nicht in den Regel-Datensatz.

## Stellen

`stellen_id` und der belegte Anzeigename `name` sind Pflicht. Die Nachweise für den Anzeigenamen stehen in `name.belege`. Als Namensbeleg reicht die Quelle, aus der der Anzeigename tatsächlich stammt, etwa das FragDenStaat-Profil oder der Wikidata-Eintrag. Der FragDenStaat-Name steht zusätzlich unter `fragdenstaat.name`. Ein separates Feld `wikidata.name` ist im aktuellen Format noch nicht vorgesehen.

Die Angaben unter `fragdenstaat` und `wikidata` werden eingerückt. Sie geben den Stand der jeweiligen Quelle wieder. `letzter_abgleich` ist unser Abrufdatum, nicht das Datum der letzten Änderung an der Quelle.

| Datenfeld                         | Was kommt rein?                                                                             | Bedingungen |
| --------------------------------- | ------------------------------------------------------------------------------------------- | --- |
| `stellen_id`                      | Eindeutige interne `bs…`-ID                                                                 | Pflicht. Kein Beleg nötig. |
| **`name`**                        | Name, den Betriebsregeln anzeigt                                                            | Pflicht. |
| ↳ `name.belege`                   | **Liste** · Schreibweise des Anzeigenamens                                                  | Mindestens ein Beleg. |
| │ ↳ `fundstelle`                  | Link zur Namensquelle, etwa FragDenStaat, Wikidata oder Impressum                           | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                  | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                   | Wo der Name steht und warum diese Schreibweise gewählt wurde                                |  |
| │ ↳ `Belegart`                    | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`fragdenstaat`**                | Angaben aus der FragDenStaat-Behördenliste                                                  |  |
| ↳ `id`                            | Numerische Behörden-ID. Den FragDenStaat-Profillink erzeugen wir daraus.                    |  |
| ↳ `name`                          | Name laut FragDenStaat                                                                      |  |
| ↳ `address`                       | Anschrift als Text                                                                          |  |
| ↳ `url`                           | Website der Stelle selbst                                                                   |  |
| ↳ `email`                         | Öffentliches Funktionspostfach, falls hinterlegt                                            |  |
| ↳ **`jurisdiction`**              | Zuständigkeit laut FragDenStaat                                                             | Als Text oder als Objekt mit den folgenden Feldern. |
| │ ↳ `id`                          | Numerische ID der Zuständigkeit, nicht die ID der Behörde.                                  |  |
| │ ↳ `name`                        | Name der Zuständigkeit, z. B. „Bund“.                                                       |  |
| ↳ `laws`                          | **Liste** öffentlicher URLs zu den bei FragDenStaat zugeordneten Informationszugangsregeln. |  |
| ↳ `parent`                        | API-Link zur übergeordneten Stelle, falls hinterlegt                                        |  |
| ↳ `wikidata_item`                 | Q-ID des verknüpften Wikidata-Eintrags laut FragDenStaat, falls hinterlegt.                 |  |
| ↳ `letzter_abgleich`              | Datum unseres letzten erfolgreichen Abgleichs                                               |  |
| **`ist_eine`**                    | **Optionale Liste:** eine Zeile pro belegter Stellenart.                                    |  |
| ↳ `bezeichnung`                   | Bezeichnung der Stellenart                                                                  | Exakte Schreibweise aus [Zulässige Stellentypen](#zulässige-stellentypen). |
| ↳ `belege`                        | **Liste** · Stellenart oder Rechtsform                                                      | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                  | Link etwa zum Organisationsplan, zur Satzung oder zum Register                              | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                  | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                   | Wie die Quelle die konkrete Stellenart oder Rechtsform belegt                               |  |
| │ ↳ `Belegart`                    | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| ↳ **`zugeordnet_zu`**             | Liste belegter Beziehungen der Stelle in dieser Funktion                                    | Optional. Genau ein Ziel je Eintrag. |
| │ ↳ `stellen_id`                  | Interne `bs…`-ID der Zielstelle, nicht ihre FragDenStaat-ID                                 | Für alle Beziehungsarten außer `zugehoerigkeit`. |
| │ ↳ `fragdenstaat.jurisdiction`   | Name der Ziel-Zuständigkeit bei FragDenStaat, z. B. „Schleswig-Holstein“                    | Nur bei `zugehoerigkeit`. Keine Zuordnung zu einzelnen Stellen im Land. |
| │ ↳ `beziehungsart`               | Art der Beziehung zum Ziel                                                                  | Bei neuen oder geänderten Zuordnungen genau eine [Beziehungsart](#beziehungsarten). |
| │ ↳ `kapitalanteil`               | Kapitalanteil der Stelle am Ziel in Prozent                                                 | Optional. Nur bei `beteiligung`. Zahl von 0 bis 100 ohne Prozentzeichen. |
| │ ↳ `stimmrechtsanteil`           | Stimmrechtsanteil der Stelle am Ziel in Prozent                                             | Optional. Nur bei `beteiligung`. Zahl von 0 bis 100 ohne Prozentzeichen. |
| │ ↳ `belege`                      | **Liste** · Art und Richtung der Beziehung sowie belegte Anteile                            | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ │ ↳ `fundstelle`                | Link etwa zum Organisationsplan oder Beteiligungsbericht                                    | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ │ ↳ `abrufdatum`                | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ │ ↳ `bemerkung`                 | Welche Beziehung oder Quote die Quelle für welchen Stichtag bestätigt                       | Jede angegebene Quote muss mindestens einmal belegt sein. |
| │ │ ↳ `Belegart`                  | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`wikidata`**                    | Angaben aus Wikidata                                                                        |  |
| ↳ `id`                            | Wikidata-Q-ID                                                                               |  |
| ↳ `P31`                           | **Liste** von Q-IDs: Stellenarten, z. B. Schule, Unternehmen oder Gewerkschaft.             |  |
| ↳ `P1454`                         | **Liste** von Q-IDs: Rechtsformen, z. B. GmbH oder eingetragener Verein.                    |  |
| ↳ `P749`                          | **Liste** von Q-IDs: Übergeordnete Organisationen.                                          |  |
| ↳ `P127`                          | **Liste** von Q-IDs: Eigentümer.                                                            |  |
| ↳ `P797`                          | **Liste** von Q-IDs: Aufsichtsbehörden.                                                     |  |
| ↳ `P159`                          | **Liste** von Q-IDs: Sitze der Stelle.                                                      |  |
| ↳ `P6744`                         | **Liste** numerischer FragDenStaat-IDs laut Wikidata, zum Rückabgleich.                     |  |
| ↳ `letzter_abgleich`              | Datum unseres letzten erfolgreichen Abgleichs                                               |  |
| **`hat_regeltypen`**              | **Optionale Liste:** ein Eintrag pro belegtem Regeltyp.                                     |  |
| ↳ `regeltyp`                      | Regeltyp, der für diese Stelle gilt                                                         | Nur [zulässige Regeltypen](#zulässige-regeltypen). |
| ↳ `belege`                        | **Liste** · Geltung dieses Regeltyps bei der Stelle                                         | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                  | Link zur Antwort, Namensliste oder geltenden Regelung                                       | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                  | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                   | Woraus sich die Geltung dieses Typs für die Stelle ergibt                                   |  |
| │ ↳ `Belegart`                    | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| ↳ **`namensliste`**               | Block direkt unter diesem Regeltyp                                                          |  |
| │ ↳ `status`                      | `vollstaendig`, `teilweise` oder `unbekannt`. Gemeint sind Titel, nicht Volltexte.          |  |
| │ ↳ `belege`                      | **Liste** · Umfang und Stand der Namensliste                                                | Bei `unbekannt` ohne Nachweis weglassen. |
| │ │ ↳ `fundstelle`                | Link zur Namensliste oder zur Antwort der Stelle                                            | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ │ ↳ `abrufdatum`                | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ │ ↳ `bemerkung`                 | Welchen Stand die Liste abbildet und wie vollständig sie ist                                |  |
| │ │ ↳ `Belegart`                  | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| │ ↳ `eingegangen_am`              | Wann die Liste angekommen ist, falls bekannt                                                |  |
| │ ↳ **`anfragen`**                | Optionale **Liste:** ein Eintrag pro Anfrage zu dieser Namensliste                          |  |
| │ │ ↳ `url`                       | Link zur Anfrage                                                                            |  |
| │ │ ↳ `reaktion`                  | Z. B. Liste geliefert, Eingrenzung erbeten, Kosten angekündigt, abgelehnt                   | Sichtbar in Redaktion und GitHub-Markdown, nicht auf der öffentlichen Website. |
| │ │ ↳ `antwort`                   | Link zur konkreten Antwort                                                                  | Pflicht, wenn eine `reaktion` eingetragen ist. |
| ↳ **`gilt_auch_fuer`**            | Liste weiterer Stellen oder belegter Auswahlen                                              | Optional. Je Eintrag `stellen_id` oder `auswahl`. Keine Übertragung der Namensliste. |
| │ ↳ `stellen_id`                  | Interne `bs…`-ID der weiteren Stelle                                                        | Genau eine ID, falls keine `auswahl` gesetzt ist. |
| │ ↳ **`auswahl`**                 | Kriterien für die Auswahl weiterer Stellen                                                  | Ohne `stellen_id` mindestens ein Kriterium. Alle müssen zutreffen (UND). |
| │ │ ↳ `ist_eine`                  | Belegte Stellenart aus `ist_eine[].bezeichnung`                                             | Für neue Auswahlen gilt [Zulässige Stellentypen](#zulässige-stellentypen). |
| │ │ ↳ `fragdenstaat.jurisdiction` | Exakter Name der FragDenStaat-Zuständigkeit                                                 | Keine anderen FragDenStaat- oder Wikidata-Felder. |
| │ │ ↳ `hat_regeltypen.regeltyp`   | Einer der direkt belegten Regeltypen. [Zulässige Regeltypen](#zulässige-regeltypen).        |  |
| │ ↳ `belege`                      | **Liste** · Weitergeltung für die Zielstelle oder die gesamte Auswahl                       | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ │ ↳ `fundstelle`                | Link zur Regelung oder Antwort über den erweiterten Geltungsbereich                         | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ │ ↳ `abrufdatum`                | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ │ ↳ `bemerkung`                 | Welche Stellen erfasst sind und warum die Auswahl dazu passt                                |  |
| │ │ ↳ `Belegart`                  | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`hat_regeltypen_nicht`**        | Liste nachweislich nicht geltender Regeltypen                                               | Optional. Ein Eintrag je Typ. Derselbe Typ darf nicht in der Positivliste stehen. |
| ↳ `regeltyp`                      | Regeltyp, der für diese Stelle nachweislich nicht gilt                                      | Nur [zulässige Regeltypen](#zulässige-regeltypen). |
| ↳ `belege`                        | **Liste** · Ausdrücklicher Ausschluss dieses Regeltyps                                      | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                  | Link zur konkreten Antwort oder zur ausschließenden Regelung                                | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                  | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                   | Was ausgeschlossen ist. Fehlende eigene Regeln allein reichen nicht aus.                    |  |
| │ ↳ `Belegart`                    | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`tarifbereiche`**               | Liste der belegten Zuordnungen zu Tarifbereichen                                            | Optional. Kein zusätzliches Branchen- oder Tarifgebietsfeld bei der Stelle. |
| ↳ `tarifbereich`                  | Z. B. „Metall- und Elektroindustrie in Bayern“                                              |  |
| ↳ `belege`                        | **Liste** · Zuordnung zum Tarifbereich                                                      | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                  | Link zur Tarifauskunft oder zum Dokument mit der Zuordnung                                  | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                  | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                   | Warum der Tarifbereich zutrifft und für welchen Standort er belegt ist                      |  |
| │ ↳ `Belegart`                    | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |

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
