# Datenfelder

[Regeln](#regeln) · [Stellen](#stellen)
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
| fragdenstaat.de   | für alles |
| dgb.de | - |
| igmetall.de | - |
| dbb-hamburg.de | - |
| aho.de                                    | - |
| chaos.jetzt                               | - |
| gesetze-im-internet.de                    | - |
| evg-online.org                            | - |
| bundesregierung.de                        | - |
| neumuenster.de                            | - |

Zusätzlich gelten die in `fragdenstaat.url` gespeicherten Websites aus dem Basiscommit. Ein führendes `www.` ist für beide Listen optional. Subdomains sind eingeschlossen. GitHub ist als Belegquelle ausgeschlossen. Die Quellenprüfung gilt für Einzelbelege, Beleglisten und Dokumentenlinks.

Neue oder geänderte Links in Stellen und Regeln ohne Tracking-Parameter eintragen (z. B. `utm_source`, `gclid` oder `fbclid`). Nötige Parameter wie `?page=1` bleiben erhalten. 

Bei Dokumenten auf FragDenStaat führt der Link zur öffentlichen Dokumentvorschau (`/dokumente/…`) oder zur Anhangsvorschau im Anfrageverlauf (`/anfrage/…/anhang/…`). Direkte URLs der Medien-Domain `media.frag-den-staat.de` und der Pfad `fragdenstaat.de/files/…` sind in den Textdaten verboten, auch bei Titelbelegen, im Regeltext und in `vorschlaege.json`. Zum Prüfen des Originals darf das auf der Vorschauseite eingebettete PDF geöffnet werden. Gespeichert wird die Vorschau-Adresse.

## Zulässige Belegarten

`Belegart` beschreibt die Funktion des einzelnen Belegs für die jeweilige Aussage. Verwende genau eine der folgenden Schreibweisen, wenn du eine Belegart angibst.

| Wert          | Wann verwenden?                                                           | Beispiel |
| ------------- | ------------------------------------------------------------------------- | --- |
| `Bestätigung` | Die Quelle stützt den erfassten Wert. Das gilt auch für den ersten Beleg. | Eine Namensliste nennt den erfassten Titel. |
| `Ergänzung`   | Die Quelle liefert ein zusätzliches Detail zur selben Aussage.            | Das Original präzisiert den in der Namensliste abgekürzten Titel. |
| `Korrektur`   | Die Quelle belegt, dass eine bisherige Angabe berichtigt werden muss.     | Die Stelle korrigiert ein zuvor falsch angegebenes Datum. |

## Regeln

Die änderungsbezogenen Pflichten für `gilt_fuer`, `tarifbereiche` und `heutige_geltung` gelten für neue oder bearbeitete Regeldateien. Unveränderte Bestandsregeln müssen nicht nachgepflegt werden. Eine reine Neuerzeugung von `dokument.json` ist keine Bearbeitung. Technisch gilt das Prüfschema des Basiscommits.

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
| `dokument_id`                          | Eindeutige interne `r…`-ID                                                    | Pflicht. Darf sich nicht doppelt. muss mit r anfangen |
| **`gilt_fuer`** | **Liste:** direkt erfasste Stellen, je Eintrag eine interne `bs…`-ID. | Mindestens ein belegter Eintrag. Ausgenommen sind `tarifvertrag` und die unter [Zuordnung der Gesetze](#zuordnung-der-gesetze) genannten Regeltypen mit zentral belegter Zuordnung. Jede Stelle höchstens einmal. Nicht direkt eintragen, wenn sie für denselben Regeltyp bereits über `hat_regeltypen[].gilt_auch_fuer` einer direkt eingetragenen Stelle erfasst ist. Das gilt auch für Zuordnungen über `auswahl`. |
| ↳ `belege`                             | **Liste** · Geltung für diese Stelle                                          | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zum Geltungsabschnitt oder zur bestätigenden Antwort                     | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wo die Stelle genannt wird und warum die Regel für sie gilt                   |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`gilt_nicht_fuer`**                  | **Liste** der ausdrücklich ausgenommenen Stellen, Interne `bs…`-ID            | Optional. Je Stelle ein Eintrag. Darf nicht zugleich direkt in `gilt_fuer` stehen. Darf nur Stellen beinhalten, die durch die zuordnung über hat_regeltypen[].gilt_auch_fuer kommen |
| ↳ `belege`                             | **Liste** · Ausnahme für diese Stelle                                         | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Ausnahmeklausel oder zur ausdrücklichen Bestätigung                  | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche Stelle die Quelle in welchem Umfang ausnimmt                           |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`tarifbereiche`** | **Liste:** Ein Eintrag pro belegtem Tarifbereich. | Bei neuen oder bearbeiteten Tarifverträgen mindestens ein Eintrag. `tarifgebiet[].gebiet` bleibt ein Bestandsformat. |
| ↳ `tarifbereich` | Name des Tarifbereichs | Exakt wie in der Liste der [zulässigen Tarifbereiche](#tarifbereiche). |
| ↳ `belege` | **Liste:** Belege für die Zuordnung dieses Vertrags zum Tarifbereich. | Mindestens ein Beleg je Eintrag. |
| │ ↳ `fundstelle` | Link zum Tarifvertrag oder zur Klausel, die den Tarifbereich belegt. | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Woraus sich der Tarifbereich und mögliche Einschränkungen ergeben                   |  |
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
| **`heutige_geltung`** | Belegter Status dieser Fassung: `gilt noch` oder `gilt nicht mehr`. | Pflicht. |
| ↳ `heutige_geltung.belege`             | **Liste** · Aktueller Status dieser Fassung                                   | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Statusbestätigung, Aufhebung oder Nachfolgeregelung                  | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche Fassung die Quelle zu welchem Stand bestätigt                          |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| ↳ `heutige_geltung.bestaetigt_am` | Datum, an dem die zuständige Stelle den Status zuletzt bestätigt hat (`JJJJ-MM-TT`). | Pflicht, wenn der Status „gilt noch“ ist. |
| **Dokumente**                          | **Liste** Aller Dokumente der Regel, Dokumentenid `r...-d---`                 | Doku |
| ↳ Bezeichnung                          | Bezeichnung laut Dokument                                                     |
| ↳ Dokumentenart                        | z.B. Volltext, Anlagen                                                        |
| ↳ Dokumentenlink                       | Link zur Vorschau den Dokuments                                               | Nur URLs aus [zulässigen Quellen](#zulässige-quellen).
| ↳ transkribition                       | Text der Tanskribition
|  ↳ Stauts                              | Status der Transkribition,                                                    | 
| ↳ `transkription_zuletzt_geprueft_am` | Datum des letzten Abgleichs mit dem Original (`JJJJ-MM-TT`). | Nur nach tatsächlicher Prüfung eintragen. Das Änderungsdatum kann separat aus Git angezeigt werden. |
|  ↳ Bermerkung                          | Bemerkungsfeld
| ↳ `belege`                             | **Liste** · Anlage oder deren Erwähnung im Hauptdokument                      | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Anlage oder, wenn sie fehlt, zum Hauptdokument                       | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Wo die Anlage steht oder erwähnt wird und ob sie vorliegt                     |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`verwandte_themen`**                 | Liste redaktioneller Schlagwörter, z. B. „Homeoffice“ oder „Datenschutz“      | Kein Beleg nötig. |
| **`ersetzt`** | **Optionale Liste:** Ein Eintrag pro `r…`-ID einer abgelösten Regel. | Die Zielregel darf unter `heutige_geltung` nicht als `gilt noch` geführt werden. Die Ablösung belegen; den Status der Zielregel nicht automatisch ändern. |
| ↳ `dokument_id`                        | `r…`-ID der vorhandenen Vorgängerregel.                                       |  |
| ↳ `belege`                             | **Liste** · Ablösung der Vorgängerregel                                       | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Ablösungsklausel oder zur bestätigenden Mitteilung                   | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche frühere Regel die aktuelle Fassung ablöst und wo das steht             |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`ergaenzt`**                         | Liste der ergänzten Hauptregeln                                               | Bei `regeltyp: ergaenzung` mindestens ein Eintrag, sonst weglassen. |
| ↳ `dokument_id`                        | `r…`-ID einer vorhandenen anderen Regel                                       | Jede Zielregel nur einmal angeben.   |
| ↳ `belege`                             | **Liste** · Ergänzung der angegebenen Hauptregel                              | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                       | Link zur Ergänzung oder zur ausdrücklichen Bestätigung                        | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                       | Datum des Abrufs (`JJJJ-MM-TT`)                                               | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                        | Welche Passage der Hauptregel ergänzt wird oder wo der Bezug steht            |  |
| │ ↳ `Belegart`                         | Z. B. Korrektur, Ergänzung oder Bestätigung                                   | Nur [zulässige Belegarten](#zulässige-belegarten). |


Eine Ergänzung liegt einmal als selbstständige Regel unter `Vereinbarungen/`, auch wenn sie mehrere Hauptregeln ergänzt. Gültigkeit, Volltext und Anlagen gehören zur Ergänzung selbst. Die Ansicht kann bei jeder Hauptregel unter „Ergänzungsvereinbarungen“ auf denselben Datensatz zurückverweisen; der Rückverweis wird nicht im Markdown der Hauptregel gepflegt. Gültigkeit und Geltungsbereich werden zwischen den Regeln nicht automatisch übertragen.

### Zulässige Regeltypen

| Abgeleitete Art | Werte für `regeltyp` |
| --------------- | --- |
| `vereinbarung` | `dienstvereinbarung`, `rahmendienstvereinbarung`, `einzelrahmendienstvereinbarung`, `ergaenzung`, `betriebsvereinbarung`, `gesamtbetriebsvereinbarung`, `konzernbetriebsvereinbarung`, `integrationsvereinbarung`, `inklusionsvereinbarung`, `hamburger_regelung_paragraf_93`, `schleswig_holstein_regelung_paragraf_59`, `satzung`, `verhaltenskodex`, `leitbild`, `tarifvertrag` |
| `weisung` | `dienstanweisung`, `geschaeftsanweisung`, `fachliche_weisung`, `dienstvorschrift`, `organisationsverfuegung`, `richtlinie`, `erlass`, `leitlinie`, `verwaltungsvorschrift`, `hausanordnung`, `hausordnung`, `schulordnung`, `belehrungsinhalte` |


### Zuordnung der Gesetze

Eine Ausnahme von `gilt_fuer` setzt für die konkrete Regel-ID eine belegte zentrale Zuordnung im Prüfschema voraus (`pflicht_bei_bearbeitung.zentrale_zuordnungen`). Der Regeltyp allein reicht nicht. Bis diese Zuordnung belegt ist, gilt die normale Pflicht.

| Rechtsgrundlage | `regeltyp` | Zugeordnete Stellen | Belege |
| --- | --- | --- | --- |
| § 93 HmbPersVG | `hamburger_regelung_paragraf_93` | Noch offen | Noch offen |
| § 59 MBG Schleswig-Holstein | `schleswig_holstein_regelung_paragraf_59` | Noch offen | Noch offen |

### Tarifbereiche

Das Prüfschema führt die erlaubten Namen unter `pflicht_bei_bearbeitung.tarifbereiche`. Die Liste ist noch leer: Neue oder bearbeitete Tarifverträge können erst geprüft und übernommen werden, wenn ihr Tarifbereich belegt eingetragen ist. Unveränderte Tarifverträge bleiben im Bestand.

| Name des Tarifbereichs | Zuständige Gewerkschaft | Zuständiger Arbeitgeber oder Arbeitgeberverband | Belege |
| --- | --- | --- | --- |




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
| **`ist_eine`** | **Liste:** Ein Eintrag pro belegter Stellenart. | Mindestens ein belegter Eintrag bei neuen oder aktualisierten Stellen. Bei unveränderten Bestandsstellen darf die Angabe fehlen. |
| ↳ `bezeichnung`                   | Bezeichnung der Stellenart                                                                  | Exakte Schreibweise aus [Zulässige Stellentypen](#zulässige-stellentypen). |
| ↳ `belege`                        | **Liste** · Stellenart oder Rechtsform                                                      | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                  | Link etwa zum Organisationsplan, zur Satzung oder zum Register                              | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                  | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                   | Wie die Quelle die konkrete Stellenart oder Rechtsform belegt                               |  |
| │ ↳ `Belegart`                    | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| ↳ **`zugeordnet_zu`**             | Liste belegter Beziehungen der Stelle in dieser Funktion                                    | Optional. Genau ein Ziel je Eintrag. |
| │ ↳ `stellen_id`                  | Interne `bs…`-ID der Zielstelle, nicht ihre FragDenStaat-ID                                 | Für alle Beziehungsarten außer `zugehoerigkeit`. |
| │ ↳ `fragdenstaat.jurisdiction`   | Name der Ziel-Zuständigkeit bei FragDenStaat, z. B. „Schleswig-Holstein“                    | Nur bei `zugehoerigkeit`. Keine Zuordnung zu einzelnen Stellen im Land. |
| │ ↳ `beziehungsart`               | Art der Beziehung zum Ziel                                                                  | Bei jeder Zuordnung genau eine [Beziehungsart](#beziehungsarten). |
| │ ↳ `kapitalanteil`               | Kapitalanteil der Stelle am Ziel in Prozent                                                 | Optional. Nur bei `beteiligung`. Zahl von 0 bis 100 ohne Prozentzeichen. |
| │ ↳ `stimmrechtsanteil`           | Stimmrechtsanteil der Stelle am Ziel in Prozent                                             | Optional. Nur bei `beteiligung`. Zahl von 0 bis 100 ohne Prozentzeichen. |
| │ ↳ `belege`                      | **Liste** · Art und Richtung der Beziehung sowie belegte Anteile                            | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ │ ↳ `fundstelle`                | Link etwa zum Organisationsplan oder Beteiligungsbericht                                    | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ │ ↳ `abrufdatum`                | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ │ ↳ `bemerkung`                 | Welche Beziehung oder Quote die Quelle für welchen Stichtag bestätigt                       | Jede angegebene Quote muss mindestens einmal belegt sein. |
| │ │ ↳ `Belegart`                  | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |
| **`wikidata`**                    | Angaben aus Wikidata                                                                        | Die Werte dürfen aus wikidata.org übernommen werden |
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
| │ ↳ **`deckt_ab`**               | **Optionale Liste · Entwurf:** Welche weiteren Stellen die zentrale Namensliste abdeckt. | [Abdeckung zentraler Namenslisten](#abdeckung-zentraler-namenslisten). Noch nicht im Prüfschema freigegeben. |
| │ │ ↳ `auswahl.nachgeordnet_zu`  | Interne `bs…`-ID der Stelle, von der aus die Nachordnung verfolgt wird. | In diesem Entwurf die ID der Stelle, bei der die Namensliste gespeichert ist. |
| │ │ ↳ `auswahl.ebenen`           | `direkt` oder `alle`. | `direkt` umfasst die unmittelbar zugeordneten Stellen, `alle` zusätzlich die indirekt nachgeordneten. |
| │ │ ↳ `belege`                  | **Liste** · Beleg für die Abdeckung der Namensliste. | Mindestens ein Beleg für den gewählten Umfang. Eine Quelle zur Organisationsstruktur allein reicht nicht. |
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
| **`tarifbereiche`** | **Optionale Liste:** belegte Zuordnungen zu Tarifbereichen. | Nur Namen aus der Tabelle [Tarifbereiche](#tarifbereiche). |
| ↳ `tarifbereich` | Name des Tarifbereichs, z. B. „Metall- und Elektroindustrie in Bayern“. | Exakte Schreibweise aus der Tabelle [Tarifbereiche](#tarifbereiche). |
| ↳ `belege`                        | **Liste** · Zuordnung zum Tarifbereich                                                      | Mindestens ein Beleg, wenn die Angabe erfasst ist. |
| │ ↳ `fundstelle`                  | Link zur Tarifauskunft oder zum Dokument mit der Zuordnung                                  | Nur URLs aus [zulässigen Quellen](#zulässige-quellen). |
| │ ↳ `abrufdatum`                  | Datum des Abrufs (`JJJJ-MM-TT`)                                                             | Bei Altbelegen darf ein unbekanntes Datum fehlen. |
| │ ↳ `bemerkung`                   | Warum der Tarifbereich zutrifft und für welchen Standort er belegt ist                      |  |
| │ ↳ `Belegart`                    | Z. B. Korrektur, Ergänzung oder Bestätigung                                                 | Nur [zulässige Belegarten](#zulässige-belegarten). |

### Abdeckung zentraler Namenslisten

> **Entwurf:** `namensliste.deckt_ab` beschreibt nur das geplante Datenmodell. Das Prüfschema, die Redaktion und die Website unterstützen das Feld noch nicht. Bis dahin keine Bestandsdaten damit speichern.

Die Namensliste bleibt bei der Stelle, die sie führt. Die Auswahl folgt ausschließlich belegten Beziehungen mit `beziehungsart: nachordnung` unter `ist_eine[].zugeordnet_zu` und einer konkreten `stellen_id`. Aufsicht, eine gemeinsame Zuständigkeit oder `fragdenstaat.parent` allein reichen nicht. Bei `ebenen: alle` werden die Stellen über mehrere Ebenen ermittelt und nur einmal angezeigt. Ändert sich die belegte Nachordnung, ändert sich die abgeleitete Zuordnung; es werden keine Kopien der Namensliste gespeichert.

Die Abdeckung und der Status der Liste beziehen sich auf die **zentral erfassten Titel**. Eine vollständige zentrale Namensliste bedeutet weder, dass sämtliche darin genannten Weisungen für jede ausgewählte Stelle gelten, noch, dass eigene Weisungen einer nachgeordneten Stelle erfasst sind oder fehlen. `gilt_auch_fuer`, `gilt_fuer` und `gilt_nicht_fuer` behalten ihre bisherige Bedeutung. Ist die Abdeckung aller Ebenen nicht belegt, wird `alle` nicht gesetzt.

**Beispiel für `bs158` (Bundesagentur für Arbeit), nur bei entsprechendem Beleg:**

```yaml
hat_regeltypen:
  - regeltyp: fachliche_weisung
    namensliste:
      deckt_ab:
        - auswahl:
            nachgeordnet_zu: bs158
            ebenen: alle
          belege:
            - fundstelle: "<URL zum Beleg für den Umfang der Namensliste>"
              abrufdatum: "<JJJJ-MM-TT>"
              bemerkung: "<Welche Ebenen und welche zentralen Weisungen die Liste erfasst>"
```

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

Jede Zuordnung enthält genau eine `beziehungsart`. Für `zugehoerigkeit` ist das Ziel `fragdenstaat.jurisdiction`, für die anderen Beziehungen `stellen_id`. Weitere Quellen für dieselbe Beziehung kommen in deren `belege`. Auch bisherige Zuordnungen brauchen eine belegte Beziehungsart.

`kapitalanteil` und `stimmrechtsanteil` sind nur bei `beziehungsart: beteiligung` zulässig und unabhängig voneinander optional. Die Werte sind Prozentzahlen von 0 bis 100 einschließlich, ohne Prozentzeichen; Dezimalwerte wie `12.5` sind zulässig. `0` bedeutet nachweislich kein entsprechender Anteil. Fehlt der Wert, ist er nicht belegt. Aus einem Anteil wird der andere nicht abgeleitet. In `bemerkung` des jeweiligen Belegs angeben, welche Quote er bestätigt und für welchen Stichtag, sofern bekannt.

**Ableitung:** Eine Rückansicht wie „Rechtsaufsicht durch …“ oder „Beteiligt an dieser Stelle: …“ darf aus dem gespeicherten Eintrag erzeugt werden. Daraus folgen keine weiteren organisatorischen Zuordnungen und kein Geltungsbereich von Regeln.

### Zulässige Stellentypen

Diese Tabelle nennt die im [Prüfschema](PRUEFSCHEMA-V2.json) zugelassenen Werte für `ist_eine[].bezeichnung` und `hat_regeltypen[].gilt_auch_fuer[].auswahl.ist_eine`. Sie beschränkt weder `wikidata.P31` noch `wikidata.P1454`.

| Stellentyp (exakte Schreibweise)   | Gruppe                           | Oberbegriff         |
| ---------------------------------- | -------------------------------- | ------------------- |
| `Oberste Landesbehörde` | Allgemeine Verwaltungsebene      | `Behörde`           |
| `Landesoberbehörde` | Allgemeine Verwaltungsebene      | `Behörde`           |
| `Untere Landesbehörde` | Allgemeine Verwaltungsebene      | `Behörde`           |
| `Landesbehörde` | Allgemeine Verwaltungsebene      | `Behörde`           |
| `Amt` | Organisation                     | `Behörde`           |
| `Zugeordnetes Amt` | Organisation                     | `Behörde`           |
| `Gemeinsame Behörde` | Organisation                     | `Behörde`           |
| `Amtsgericht` | Fachliche Stellenart             | `Behörde`           |
| `Institut` | Fachliche Stellenart             |                     |
| `Justizvollzugsanstalt` | Fachliche Stellenart             | `Behörde`           |
| `Landesarchiv` | Fachliche Stellenart             | `Behörde`           |
| `Landeskriminalamt` | Fachliche Stellenart             | `Behörde`           |
| `Landespolizeiamt` | Fachliche Stellenart             | `Behörde`           |
| `Polizeidirektion` | Fachliche Stellenart             | `Behörde`           |
| `Schulamt` | Fachliche Stellenart             | `Behörde`           |
| `AöR` | Öffentlich-rechtliche Rechtsform |                     |
| `Landesbetrieb` | Öffentliche Organisationsform    | `Staatliche Stelle` |
| `Einzelunternehmen` | Unternehmensform                 | `Unternehmen`       |
| `e.K.` | Registerzusatz                   | `Unternehmen`       |
| `GbR` | Personengesellschaft             | `Unternehmen`       |
| `eGbR` | Personengesellschaft             | `Unternehmen`       |
| `OHG` | Personengesellschaft             | `Unternehmen`       |
| `KG` | Personengesellschaft             | `Unternehmen`       |
| `GmbH & Co. KG` | Personengesellschaft             | `Unternehmen`       |
| `UG (haftungsbeschränkt) & Co. KG` | Personengesellschaft             | `Unternehmen`       |
| `AG & Co. KG` | Personengesellschaft             | `Unternehmen`       |
| `Stiftung & Co. KG` | Personengesellschaft             |                     |
| `PartG` | Personengesellschaft             |                     |
| `PartG mbB` | Personengesellschaft             |                     |
| `GmbH` | Kapitalgesellschaft              | `Unternehmen`       |
| `gGmbH` | Kapitalgesellschaft              | `Unternehmen`       |
| `UG (haftungsbeschränkt)` | Kapitalgesellschaft              | `Unternehmen`       |
| `gUG (haftungsbeschränkt)` | Kapitalgesellschaft              | `Unternehmen`       |
| `AG` | Kapitalgesellschaft              | `Unternehmen`       |
| `gAG` | Kapitalgesellschaft              | `Unternehmen`       |
| `KGaA` | Kapitalgesellschaft              | `Unternehmen`       |
| `GmbH & Co. KGaA` | Kapitalgesellschaft              | `Unternehmen`       |
| `eG` | Genossenschaft                   | `Unternehmen`       |
| `VVaG` | Versicherungsverein              |                     |
| `Staatliche Stelle` | Überbegriff                      |                     |
| `Behörde` | Überbegriff                      | `Staatliche Stelle` |
| `Verein` |                                  |                     |

Die Spalte „Oberbegriff“ dient der Orientierung und Suche. Ein leeres Feld lässt die Einordnung offen. Aus einem Oberbegriff folgt keine automatische Erweiterung des Geltungsbereichs.

Neue Typen sind erst nach ihrer Aufnahme ins Prüfschema für neue Einträge verfügbar. Unveränderte Altbezeichnungen dürfen bestehen bleiben.
