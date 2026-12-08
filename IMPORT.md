# Betriebsregeln importieren

Dieser Leitfaden beschreibt das Format und den vorgesehenen Ablauf. Er aktiviert noch keinen Import und ändert keine bestehenden Dokument-IDs.

## Wo kommt was hin?

| Inhalt | Ablage |
| --- | --- |
| Dienst-, Rahmen- und Betriebsvereinbarungen | `Vereinbarungen/<dokument_id>/` |
| Dienstanweisungen und andere Weisungen | `Weisungen/<dokument_id>/` |
| Tarifverträge | Eigener Typ `tarifvertrag` vorgesehen; Ordner und Import dafür sind noch nicht eingerichtet. |
| Vorlage und Doku | Außerhalb der Dokumentordner; werden nicht importiert. |

Jeder Dokumentordner enthält **eine** `dokument.md`, **eine** daraus erzeugte `dokument.json` sowie die nachnutzbare Originaldatei, sofern vorhanden (`Originaldokumente/original.pdf` bei PDF-Quellen). Im Unterordner `Originaldokumente/` liegen das Hauptdokument und seine Anlagen oder deren Verweisdateien. Bei Bedarf kommt `bilder/` hinzu. Der Ordnername entspricht exakt `dokument_id`, zum Beispiel `br1`. Diese ID wird repo-weit nur einmal vergeben (`br1`, `br2`, …), unabhängig von der Dokumentart. Für eine neue Fassung desselben Dokuments bleibt sie unverändert. Die bereitstellende Stelle ändert den Pfad nicht und ist die Mindestzuordnung in `gilt_fuer`. Gesetze und Verordnungen von gesetze-im-internet.de sind Rechtsgrundlagen, keine Weisungen.

## YAML: Was muss rein?

Das YAML steht zwischen zwei Zeilen mit `---` am Dateianfang. Danach kommt der wortgetreue Text. Die [Vorlage](Vorlagen/dokument.md) zeigt lauffähige Beispieldaten zur [BMJ-Vereinbarung](Vereinbarungen/br1/dokument.md).

| Feld | Regel |
| --- | --- |
| `dokument_id` | Muss vorhanden, repo-weit eindeutig und stabil sein, etwa `br1`. Sie muss dem Ordnernamen entsprechen. Nicht umnummerieren oder wiederverwenden. |
| `website_dokument_id` | Optionaler Verweis auf eine bereits vorhandene Website-ID. So kann der spätere Import bestehende Website-URLs erhalten. Nicht als neue Repo-ID verwenden. |
| `art`, `titel`, `sprache` | `vereinbarung` oder `weisung`; Titel aus der Vorlage; Sprachcode wie `de`. |
| `bereitgestellt_von` | Optional: positive numerische FragDenStaat-ID der Stelle, die diese Fassung bereitgestellt hat. Es dokumentiert die Herkunft der Fassung, nicht den persönlichen Geltungsbereich oder die heutige Geltung. |
| `gilt_fuer` | Mindestens die Stelle eintragen, von der die Betriebsregel oder ihre bestätigte Namenslistennennung stammt. Je Stelle `fragdenstaat_id`, `begruendung` und `fundstelle` angeben. Ist nur die Herkunft belegt, diese als Grundlage nennen und den ungeprüften Geltungsumfang in `hinweis` festhalten. Weitere Stellen nur mit ausdrücklichem Beleg ergänzen; keine Vererbung aus dem Organisationsbaum. |
| `original`, optional `freigabequelle` | Öffentlicher Link zur exakten Originalfassung. Bei FragDenStaat-PDFs ausschließlich die Dokumentvorschau verwenden, z. B. `https://fragdenstaat.de/dokumente/…/`, bei einer Fundstelle mit `?page=…`. `freigabequelle` kann separat auf den Vorgang verweisen; das belegt die Herausgabe, nicht automatisch eine Lizenz. |
| `originaldatei` | Separater Eintrag mit `status` (`abgelegt` oder `nur_verlinkt`) und `abrufdatum` (ISO-Datum des tatsächlichen Abrufs). Bei `abgelegt` auch `datei` (relativ zum Dokumentordner) und `sha256` angeben; bei `nur_verlinkt` stattdessen den Grund als `hinweis` festhalten. `original` bleibt der öffentliche Quellenlink. |
| `anlagen` | Jede ins Dokument übernommene oder verlinkte Anlage hat einen Eintrag: `nummer` (als Zeichenkette, z. B. `'2a'`), `name`, `quelle`, `abrufdatum`, `art`, `status` und den relativen Pfad `datei` im Ordner `Originaldokumente/`. `abrufdatum` ist das Datum des tatsächlichen Abrufs, nicht das Datum des Originals. |
| `transkription.status` | Für den Pilot: `haupttext_vollständig` oder `teilweise`. Im Hinweis kenntlich machen, welche Teile fehlen oder nur verlinkt sind. Ein bekannter Titel oder ein PDF-Link allein ist kein Transkript. |

**FragDenStaat: ein Dokumentlink, kein Download.** Diese Regel gilt für externe Quellenlinks zu Hauptdokumenten und Anlagen, für Markdown und JSON sowie für die spätere Website-Anzeige. Die zulässige Kopie im Repository wird separat über `originaldatei` erfasst, nicht als zusätzlicher Downloadlink für die Website. Keine direkten Links auf `.pdf`-Anhänge, `media.frag-den-staat.de` oder Download-Endpunkte ergänzen. Führt ein Link direkt zum Download oder lässt sich für die genaue Fassung keine öffentliche Vorschau verifizieren, den Vorschau-Link offenlassen und den Vorgang separat kennzeichnen; keinen Datei-Link als Ersatz eintragen.

**Wenn belegt, ergänzen:** Fassung, `unterzeichnet_am`, `inkrafttreten`, `fundstelle_inkrafttreten`, `heutige_geltung` (sonst `ungeprüft`) und `evaluationen`. Kalenderdaten als Zeichenketten im Format `'JJJJ-MM-TT'`. Bei einer geplanten Evaluation Gegenstand, Fundstelle und belegte Frist erfassen; wenn der Fristbeginn nicht ausdrücklich belegt ist, kein Datum errechnen. Planung und tatsächliche Durchführung getrennt halten.

## Wenn nur der Titel bekannt ist

Nach der Onlinesuche in offiziellen Quellen und auf FragDenStaat einen normalen Ordner mit stabiler `dokument_id` anlegen, aber `dokumentstatus: nur_titel` setzen. Unter `titelquelle` den Beleg für den Titel (`url`, `art`, `stelle`, `fragdenstaat_id`, optional `stand`) und separat das Prüfdatum als `online_recherche_am` angeben. Eine vorhandene Volltextanfrage unter `volltext_anfrage` verlinken; keine zweite Anfrage anstoßen. Die Stelle, die den Titel in ihrer eigenen Namensliste bestätigt hat, mindestens unter `gilt_fuer` eintragen. Dazu die Namensliste als Fundstelle und die nicht geprüften Geltungsdetails im Hinweis festhalten.

Die Markdown-Datei besteht nur aus dem YAML-Block. Titel, Status, Quellen und gegebenenfalls die Volltextanfrage stehen ausschließlich in den Metadaten. Unterhalb des YAML-Blocks stehen weder Überschrift noch Hinweis oder Linkliste. In JSON bleibt `text_markdown` leer (`""`). Ohne Original und ohne bekannte Anlagen entfallen `original`, `originaldatei`, `transkription`, `anlagen` und der Ordner `Originaldokumente/`. Ein künftiger Website-Import darf so einen Eintrag nicht als öffentlich lesbare Betriebsregel oder als Transkription mitzählen. Wenn der Volltext später vorliegt, dieselbe ID weiterverwenden. [Pilot: br3](Vereinbarungen/br3/dokument.md).

## Vom Original zur Website

1. **Quelle prüfen.** In `Originaldokumente/` nur öffentlich abrufbare Dateien einer offiziellen Stelle oder öffentlich freigegebene Anhänge auf FragDenStaat ablegen. Exakte Fassung, Herausgeber, Anlagen und Abruf prüfen. Nur Material mit nachvollziehbarer Nachnutzungsgrundlage ins öffentliche Repo übernehmen. Die exakt geprüfte veröffentlichte Fassung bytegleich speichern und per SHA-256 prüfen. Keine privaten Sicherungen, Zugangsdaten oder Daten unter Schwärzungen übernehmen. Sichtbare Unterschriften im Original wie unten beschrieben prüfen und kennzeichnen. Logos und Unterschriften werden weder transkribiert noch als separate Bilder gespeichert. Wenn die unveränderte Datei nicht öffentlich abgelegt werden kann, einen Originalverweis als `Originaldokumente/original.md` hinterlegen; eine bearbeitete PDF niemals als unverändertes Original kennzeichnen. Anlagen, die bereits im Original-PDF enthalten sind, über ihren Seitenbereich referenzieren statt das gesamte PDF je Anlage zu duplizieren. Separat veröffentlichte, nachnutzbare Originalanlagen unter `Originaldokumente/` ablegen.
2. **Datei anlegen.** Vorlage kopieren, Beispieldaten ersetzen, Originalwortlaut abgleichen. Layout kann sich ändern, Wortlaut und Gliederung nicht. Inhaltsverzeichnisse aus der Vorlage weglassen, auch in Leseanlagen und auch, wenn sie sich über mehrere Seiten erstrecken. Die eigentlichen Kapitel- und Abschnittsüberschriften, ihre Nummern und Reihenfolge bleiben erhalten. GitHub erzeugt daraus die klickbare Gliederung. Abgleichhinweise getrennt vom Originaltext lassen.
3. **Anlagen ans Textende.** Für jede übernommene Anlage einen eigenen Abschnitt `## Anlage 1`, `## Anlage 2` usw. und eine Datei in `Originaldokumente/` neben der Originaldatei bzw. dem Originalverweis anlegen. Unter einem Vordruck steht nur der verlinkte Name der Anlage; das Ziel ist die Datei in `Originaldokumente/`. Wenn das Original nicht ins öffentliche Repo übernommen werden kann, ist diese Datei ein Verweis zur amtlichen Fundstelle, keine Kopie. Bei FragDenStaat führt der Verweis nur zur Vorschau. Leseanlagen und Glossare stehen wortgetreu im Abschnitt der gemeinsamen Markdown-Datei und im daraus erzeugten JSON. Ihr Eintrag in `Originaldokumente/` verweist auf diesen Abschnitt, ohne den Volltext zu duplizieren. Fehlende Anlagen getrennt kennzeichnen; keinen Abruf erfinden. Vor einem vorausgefüllten Anfragelink nach einem öffentlichen Original oder einer laufenden Anfrage suchen. Beim Import wird nichts abgesendet.
4. **Bilder relativ verlinken.** Nur freigegebene Bilder in `bilder/` ablegen, z. B. `![Beschreibung](bilder/ablauf.png)`. Originalfundstelle und Nachnutzungsbeleg festhalten. Keine neu gezeichnete Grafik als Original ausgeben.
5. **JSON aus Markdown erzeugen.** Der vorhandene Pilot nutzt `schema_version`, `metadaten`, `text_markdown` und `bilder`. `metadaten` spiegelt das YAML, `text_markdown` den Text nach dem YAML, `bilder` enthält die relativen Pfade. Beide Dateien zusammen ändern, nie getrennt von Hand pflegen.
6. **Vor der Übernahme prüfen.** Eindeutige ID, gültiges YAML, gleiche Daten in Markdown und JSON, bekannte FragDenStaat-IDs, bereitstellende bzw. titelbestätigende Stelle in `gilt_fuer`, belegte Begründung und Fundstelle je Zuordnung, funktionierende Original- und Bilderlinks sowie vorhandene relative Dateipfade und passende SHA-256-Werte für abgelegte Originale. Zuerst eine Vorschau prüfen. Die Website soll das Dokument einmal über seine ID verwalten und bei jeder belegten Stelle aus `gilt_fuer` anzeigen, ohne zusätzliche Kopien. Bestehende URLs erhalten; fehlgeschlagene Prüfungen dürfen den letzten gültigen Stand nicht überschreiben.


### Sichtbare Unterschriften in Originaldateien

Den Hinweis in der Verweisdatei direkt in `Originaldokumente/` setzen, bei der Hauptdatei in `original.md`, bei einer separaten Anlage in ihrer eigenen Markdown-Datei. Fundstelle oder PDF-Seite nennen, keine Unterschriftenbilder oder Namen für den Hinweis übernehmen. Leere Unterschriftsfelder und vollständig geschwärzte Unterschriften lösen keinen Hinweis aus.

**Offizielle Stelle:**

> [!NOTE]
> Die offiziell veröffentlichte PDF enthält sichtbare Unterschriften auf PDF-Seite … . Sie sind nicht Teil der Transkription.

**FragDenStaat:**

> [!WARNING]
> Die öffentlich freigegebene FragDenStaat-Fassung enthält sichtbare Unterschriften auf PDF-Seite … . Vor der Ablage eine geschwärzte öffentliche Fassung suchen und prüfen, ob eine unveränderte Kopie weiterveröffentlicht werden kann.

Ein Hinweis ersetzt weder die Prüfung des Schutzbedarfs noch die Prüfung der Nachnutzungsgrundlage. Ist die öffentliche Weiterveröffentlichung der konkreten Datei nicht ausreichend geklärt, nur die geprüfte Quelle verlinken.
