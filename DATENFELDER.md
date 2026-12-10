# Datenfelder

Diese Seite ist die Referenz für die Datenbank. [IMPORT.md](IMPORT.md) erklärt, wie neue Einträge aufgenommen werden. Wenn du nur ein Feld nachschlagen willst, starte hier:

- [Daten erfassen: Wert und Beleg](#daten-erfassen-wert-und-beleg)
- [Regeltyp und Ablage](#betriebsregeln-ablage-und-regeltyp)
- Regeln: [Quellen](#quelle-und-bereitstellung), [Geltung](#geltungsbereich-und-fassungsstand), [Volltext und Anlagen](#haupttext-transkription-und-anlagen)
- [Stellen und Namenslisten](#stellen-und-namenslisten)
- [Gruppen](#gruppen), [Gruppenregeln](#gruppenregeln) und [Geltung über Gruppen](#geltung-über-gruppen)
- [Jedes Feld im Detail](#felder-im-detail-wert-und-format)
- [Erlaubte Feldpfade für GitHub](#erlaubte-feldpfade-für-den-import)

## Daten erfassen: Wert und Beleg

Ein **inhaltlicher Wert** sagt etwas über die Regel, Stelle oder Gruppe aus. Der **Beleg** zeigt, woher diese Angabe kommt. Das gilt auch für Verknüpfungen, etwa „diese Regel gilt für diese Gruppe“.

### So wird ein Feld belegt

| In der Redaktion | In Markdown | Was gehört hinein? |
| --- | --- | --- |
| Quelle (URL) | `feldbelege.fundstelle` | Öffentlicher Link zur konkreten Fundstelle. Bei FragDenStaat die Dokumentvorschau, nicht den Mediendownload, verwenden. |
| Abgerufen (Datum) | `feldbelege.abrufdatum` | Tag, an dem die Quelle tatsächlich geprüft wurde (`JJJJ-MM-TT`). Nicht das Datum des Dokuments. |
| Bemerkung | `feldbelege.bemerkung` | Kurze Erklärung, wie die Quelle den Wert stützt, z. B. „Wortlaut auf dem Deckblatt“. |
| Beleg gilt für | `feldbelege.felder` | Die konkreten Felder, die diese Quelle stützt, z. B. `titel`. |

**Kleines YAML-Beispiel:** Der Titel wird vom Deckblatt übernommen. URL und Werte sind frei erfunden.

```yaml
dokument_id: r900001
titel: "Dienstvereinbarung zur mobilen Arbeit"
feldbelege:
  - felder: [titel]
    fundstelle: https://example.org/mobile-arbeit.pdf#page=1
    abrufdatum: '2026-12-10'
    bemerkung: "Wortlaut auf dem Deckblatt."
```

- **Mindestens ein Beleg pro inhaltlichem Wert.** Eine Quelle darf mehrere Felder belegen, wenn sie alle Aussagen tatsächlich stützt. Eine unklare Angabe bleibt offen oder ein redaktioneller Vorschlag. Die GitHub Action prüft neue und geänderte Werte. Unveränderte Altwerte werden nicht auf Vorrat nachbelegt.
- **Was keinen eigenen Beleg braucht:** die eigene `dokument_id`, entsprechend die eigene `stellen_id` oder `gruppen_id`, und technisch erzeugte Werte. Insbesondere wird `art` einer Betriebsregel aus ihrem belegten `regeltyp` errechnet. Eine ID, die auf einen **anderen** Datensatz verweist, ist dagegen eine inhaltliche Angabe.
- **Was ein Beleg nicht beweist:** Eine Titelliste kann einen Titel belegen, aber nicht automatisch den Geltungsbereich oder die heutige Gültigkeit. Ein Link allein sagt auch nicht, welche Stelle das Dokument bereitgestellt hat.

Wenn ein Regeltyp aus dem Titel hervorgeht, gehört das in die Bemerkung, etwa „Typ aus der Bezeichnung ‚Dienstvereinbarung‘ auf dem Deckblatt abgeleitet“. Unterscheidet sich die Begründung je Wert, werden getrennte Belege erfasst, auch wenn sie dieselbe URL verwenden.

## Vier Fragen zu einer Regel

| Frage | Feld | Nicht daraus ableiten |
| --- | --- | --- |
| Welche Stelle hat den Titel oder die Fassung bereitgestellt? | `bereitgestellt_von` | Dass die Regel dort gilt. |
| Wo ist der Titel belegt? | `titelquelle` | Dass die konkrete Fassung öffentlich lesbar ist. |
| Wo ist die konkrete Fassung lesbar? | `original`; ohne Original ggf. `freigabequelle` für den öffentlichen Vorgang | Dass die Fassung heute noch gilt. |
| Für welche Gruppen gilt die Fassung laut Beleg? | `gilt_fuer` | Dass alle Beschäftigten einer zugeordneten Stelle erfasst sind. |

Ob ein Haupttext transkribiert wurde, steht separat in `haupttext_status`. Wann der Originalwortlaut zuletzt vollständig abgeglichen wurde, steht in `transkription.zuletzt_geprueft_am`.

## Betriebsregeln: Ablage und Regeltyp

| Feld | Was gehört hinein? | Beispiel |
| --- | --- | --- |
| `dokument_id` | Dauerhafte, im Repository eindeutige ID. Sie entspricht dem Ordnernamen und bleibt bei einer Korrektur gleich. | `r1` |
| `titel` | Der belegte Originaltitel, nicht der Titel der Anfrage oder des Begleitschreibens. | Dienstvereinbarung über „ortsflexibles Arbeiten“ |
| `art` | Grobe **Ablagekategorie**: `vereinbarung` für `Vereinbarungen/`, `weisung` für `Weisungen/`. Bei neuen Regeln **nicht eingeben**: Die GitHub Action setzt `art` aus `regeltyp`. Nicht als konkreten Typ anzeigen. | `vereinbarung` |
| `regeltyp` | Vorgesehen für die **genaue Dokumentart**. Bei einer Einstufung das Original, eine amtliche Namensliste oder eine eindeutige Antwort als Beleg verwenden. Weist die Quelle nur auf einen möglichen Typ hin, die Einstufung ausdrücklich als `unsicher` markieren; für neue Regeln Pflicht. Ohne Anhaltspunkt nicht raten; den Import zurückstellen. Im Altbestand kann das Feld fehlen. | `dienstvereinbarung` |
| `regeltyp_sicherheit` | **Sicherheit der Einstufung**: `sicher` bei eindeutig belegtem Typ, `unsicher` bei vorläufiger Einstufung; für neue Regeln Pflicht. Im Altbestand kann das Feld fehlen. Bewertet nur den Regeltyp, nicht Fassungsstand, heutige Geltung oder betroffene Stellen. | `unsicher` |
| `regeltyp_beleg` | Bei `sicher` ist ein Beleg Pflicht: `quelle` mit einem HTTP(S)-Link zur Fundstelle. Belegt das Original den Typ, `art: dokument` setzen und das PDF oder die Originalseite in `original` verlinken. `rechtsgrundlage` kann ergänzt werden, ersetzt aber keinen Quellenlink. | § 94 HmbPersVG a. F. |
| `sprache` | Sprachcode des Originaldokuments. | `de` |

### Werte für den Regeltyp

| `art` | Zulässige Werte für `regeltyp` (wenn belegt) |
| --- | --- |
| `vereinbarung` | `dienstvereinbarung`, `rahmendienstvereinbarung`, `einzelrahmendienstvereinbarung`, `betriebsvereinbarung`, `gesamtbetriebsvereinbarung`, `konzernbetriebsvereinbarung`, `integrationsvereinbarung`, `inklusionsvereinbarung`, `hamburger_regelung_paragraf_93`, `satzung`, `verhaltenskodex`, `leitbild` |
| `weisung` | `dienstanweisung`, `geschaeftsanweisung`, `dienstvorschrift`, `organisationsverfuegung`, `richtlinie`, `erlass`, `leitlinie`, `verwaltungsvorschrift`, `hausordnung`, `schulordnung` |

- [BMJV, r1](Vereinbarungen/r1/dokument.md): `art` ist **Vereinbarung**, der genaue Typ **Dienstvereinbarung**.
- [Deutsche Bahn, r1283](Vereinbarungen/r1283/dokument.md): ebenfalls `art` **Vereinbarung**, aber der genaue Typ ist **Konzernbetriebsvereinbarung**.
- `hamburger_regelung_paragraf_93` wird als **§ 93 Hamburger Regelung** angezeigt. Die Hamburger Namensliste führt die als §-93-Regelungen bezeichneten oder amtlich als solche naheliegenden Einträge vorläufig als `unsicher`. Belegte Vereinbarungen nach **§ 94 HmbPersVG a. F.** gehören ebenfalls zu diesem Typ. Die historische Rechtsgrundlage bleibt im Beleg stehen. Der **heutige § 94**, FAQs und bloße Verweise reichen dafür nicht. [Gesetzesbegründung, Zu § 93](https://www.buergerschaft-hh.de/parldok/tcl/PDDocView.tcl?doknum=10838&lp=20&mode=get#page=66).
- Satzung, Code of Conduct (Verhaltenskodex) und Leitbild werden unter **Vereinbarungen** abgelegt; Hausordnung und Schulordnung unter **Weisungen**. Die Ablage ist eine Katalogkategorie, keine rechtliche Einordnung.
- `geschaeftsanweisung` steht für **Geschäftsanweisung**, wenn die herausgebende Stelle das Dokument so bezeichnet.
- Sagt die Quelle nur „Vereinbarung“ oder „Weisung“, reicht das für die grobe Ablage, nicht für den genauen Typ. Nicht vom Thema, Dateinamen oder Regeltyp eines zitierten Dokuments auf den Typ schließen.
- Rechtsgrundlagen aus Gesetze im Internet, etwa die Arbeitsstättenverordnung, sind keine Weisungen im Katalog. Für Tarifverträge gibt es noch keinen Importpfad. Weitere Typen erst nach belegtem Bedarf ergänzen.
- Passt der belegte Typ nicht zum Ordner oder zur Ablagekategorie, den Eintrag prüfen. Bei einer Korrektur Markdown bearbeiten und JSON durch die Action synchronisieren lassen. Die `br`-ID beibehalten und bestehende Links berücksichtigen.

Bei `regeltyp_sicherheit: sicher` verlangt die GitHub-Prüfung für neue oder in ihrer Einstufung bzw. Belegquelle geänderte Einträge einen Beleg. Unveränderte Altbestände werden nicht rückwirkend blockiert. Die Prüfung kontrolliert das Linkformat; ob die Quelle die Einstufung tatsächlich belegt, bleibt Teil der redaktionellen Prüfung.

## Weitere Felder für Betriebsregeln

### Quelle und Bereitstellung

| Feld | Inhalt |
| --- | --- |
| `bereitgestellt_von` | Pflicht bei neuen Regeln ohne `gruppen_id`: interne `stellen_id` der bereitstellenden Stelle, z. B. `bs62`. Die Stelle muss unter `Stellen/` existieren. Keine FragDenStaat-ID und kein Nachweis der Geltung. |
| `gruppen_id` | Interne `g…`-ID der herausgebenden Gruppe. Anstelle von `bereitgestellt_von` verwenden. Belegt keine Geltung; `gilt_fuer` bleibt ohne eigenständigen Nachweis leer. |
| `titelquelle` | Öffentliche Quelle, in der der Titel eindeutig genannt wird, zum Beispiel die konkrete Nachricht mit der Namensliste oder die amtliche Dokumentseite. Eine URL als Text ist zulässig. Verwende ein Objekt mit `url`, wenn du Zusatzangaben wie `stand`, `bezeichnung`, `listenposition` oder `fundstelle` erfassen willst. Die Titelquelle ist kein Nachweis für das Vorliegen des Volltexts. |
| `original`, `original_status`, `original_abrufdatum` | `original` verlinkt die exakte öffentlich zugängliche Fassung. Status `nur_verlinkt` für einen direkten Quellenlink oder `nur_vorgang`, wenn nur der öffentliche Vorgang verlinkt werden kann. Im zweiten Fall `original` weglassen und `freigabequelle` als Beleg zum Vorgang verwenden. Das tatsächliche Abrufdatum unter `original_abrufdatum` angeben. |
| `quellenkandidaten`, `hinweis_zur_quelle` | Mögliche öffentliche Fundstellen (`titel`, `url`) und ein Hinweis zur Identifizierung der Fassung. Quellkandidaten sind kein belegtes Original und ändern den Haupttextstatus nicht. |
| `quellenmetadaten` | Optionale Angaben zur amtlichen Fundstelle: `portal`, `externe_dokument_id`, `normgeber`, `aktenzeichen`, `fundstelle`, `fassung_vom`, `fassung_gueltig_ab` und ggf. `fassung_gueltig_bis`. Die Fassungsdaten beschreiben die konkrete verlinkte Fassung, nicht automatisch das ursprüngliche Inkrafttreten. |

### Geltungsbereich und Fassungsstand

| Feld | Inhalt |
| --- | --- |
| `gilt_fuer` | Pflicht: nicht leere Liste der belegten Gruppen-IDs (`g…`). Keine Stellen-IDs oder Unterfelder. |
| `gilt_nicht_fuer` | Optional: Liste belegter Ausnahmen (`g…`). Jede Ausnahme muss eine echte Teilgruppe mindestens einer in `gilt_fuer` genannten Gruppe sein. |
| `inkrafttreten`, `gueltig_bis` | Beginn und Ende der Geltung, wie im Dokument oder einer ausdrücklichen Aufhebungs-/Ablösungsregel angegeben. Datum im Format `JJJJ-MM-TT`. Ist kein genaues Datum belegt, Feld weglassen; ein leeres Ende bedeutet nicht „unbefristet“. Nicht aus Unterzeichnung, PDF-Stand oder Abrufdatum ableiten. |
| `geltung_bestaetigt_am`, `geltung_bestaetigt_quelle` | Datum einer ausdrücklichen Bestätigung der Geltung dieser Fassung und öffentlicher Link zur konkreten Bestätigung. Beide Felder zusammen erfassen. Nicht mit Inkrafttreten, Abrufdatum oder Titelquelle verwechseln. |

Unterzeichnung und Evaluation nur mit Beleg eintragen. Bei Evaluationen Planung und Durchführung trennen. Ohne bestätigte heutige Geltung `heutige_geltung: ungeprüft` setzen. Datumswerte in YAML als Zeichenketten im Format `JJJJ-MM-TT`. `website_dokument_id` erhält eine alte Website-Zuordnung.

### Haupttext, Transkription und Anlagen

| Feld | Inhalt |
| --- | --- |
| `haupttext_status` | Immer setzen: `nur_titel`, `nur_original`, `teilweise_transkribiert` oder `transkribiert`. Gilt nur für den Haupttext. Unter `transkription` stehen bei Bedarf Hinweise zum Abgleich, kein zweiter Status. |
| `anlagen` | Je Anlage: `nummer` als Zeichenkette und `name`. Erlaubte Statuswerte: `transkribiert`, `teilweise_transkribiert`, `nur_verlinkt`, `fehlt`. Bei vorliegenden Anlagen auch `quelle` als direkten Link, `abrufdatum` und `art` erfassen. Bei `fehlt` keinen Quellenlink oder Abruf erfinden. Eine leere oder fehlende Liste bedeutet nur, dass keine Anlagen erfasst sind. |
| `bestandteile` | Benannte Abschnitte im selben Original, keine separaten Regeln oder formellen Anlagen. Je Eintrag `titel`, `quelle` mit Sprung zur Fundstelle und optional `listenposition` als Nummer in der Namensliste. | 
| `begleitmaterial` | Ergänzende Dokumente außerhalb der formellen Anlagen, z. B. eine FAQ. Je Eintrag `titel`, `art`, `status`; ohne bestätigten öffentlichen Volltext `status: fehlt` und `titelquelle`. `beleg_zur_einordnung` kann einen ergänzenden Verweis dokumentieren; er ist kein Volltextlink. | 

`transkription.zuletzt_geprueft_am` ist das Datum des vollständigen Abgleichs des **Haupttexts** mit dem Original. Kein Prüfdatum für einen PDF-Link, einen OCR-Entwurf oder eine Teiltranskription eintragen. Anlagen separat bewerten.

## Stellen und Namenslisten

### Identität und Abgleich

| Feld | Inhalt |
| --- | --- |
| `stellen_id` | Dauerhafte Projekt-ID, z. B. `bs62`. |
| `name`, `zustaendigkeit` | Name der Stelle und Zuständigkeit laut Behördenverzeichnis. |
| `fragdenstaat_id`, `wikidata_id` | Numerische FragDenStaat-ID und eindeutige Wikidata-Q-ID. Fehlt ein eindeutiger Treffer, bleibt die Wikidata-ID leer. |
| `ist_eine` | Optionale redaktionelle Liste von Wikidata-Klassen (Q-IDs), etwa `Q99935030` für oberste Bundesbehörden. Die Klassifikation belegt keinen Regeltyp und keine heutige Geltung. |
| `zuordnung`, `zuletzt_abgeglichen` | Ergebnis und Datum des Wikidata-Abgleichs. |

Der wöchentliche Abgleich hält automatisch gelesene Namen, Klassen, Rechtsformen, Orts- und Organisationsbezüge, Beteiligungen und weitere Wikidata-Angaben getrennt im Datenzweig `wikidata-klassen` fest. Er ändert keine Stellendateien und schreibt nichts nach Wikidata zurück. Kontakt und Gewerkschaftszuordnung werden nicht aus Wikidata-Links oder Branchen geraten.

### Kontakt und Transparenz

| Feld | Inhalt |
| --- | --- |
| `kontakt_url` | Optionaler offizieller Kontakt oder Tarifauskunft der Stelle (öffentliche HTTPS-Seite). Kein Ersatz für ein FragDenStaat-Profil. |
| `tarif_gewerkschaften` | Optionale Liste belegter Anlaufstellen für Tarifauskünfte. Pro Eintrag: `stellen_id` der Gewerkschaft als eigener Stellendatensatz, `bereich` (Betrieb, Region oder Beschäftigtengruppe), `quelle` (öffentlicher HTTPS-Beleg) und optional `stand` (`JJJJ-MM-TT`). Kein Verweis auf Mitgliedschaft, Eigentum oder Geltung eines bestimmten Tarifvertrags. Mehrere Einträge möglich. |
| `transparenzvorschriften` | Von FragDenStaat für diese Stelle hinterlegte Rechtsgrundlagen für Informationsanfragen. Keine Zuordnung nur nach Bund oder Bundesland und keine Aussage dazu, ob im Einzelfall ein Anspruch besteht. Fehlt der Block, wurde die Stelle noch nicht abgeglichen. |
| `transparenzvorschriften.quelle` | Öffentliches FragDenStaat-Behördenprofil als Beleg für die Zuordnung; technisch gelesen aus `laws` in der [Behörden-API](https://fragdenstaat.de/api/v1/publicbody/). |
| `transparenzvorschriften.abgerufen_am` | Datum des Datenabrufs (`JJJJ-MM-TT`), kein Inkrafttretensdatum. |
| `transparenzvorschriften.vorschriften` | Liste der konkreten Vorschriften. Je Eintrag: numerische `fragdenstaat_gesetz_id`, `tag` als Bezeichnung bei FragDenStaat, optional `art` (z. B. `IFG`, `UIG`, `Satzung`) und `quelle` als verlinkte FragDenStaat-Gesetzesseite. Eine leere Liste heißt: Beim Abruf war keine konkrete Vorschrift hinterlegt. Reine Sammelvorlagen, Kontaktangaben und Brieftexte werden nicht übernommen. |

### Regeltypen, Namenslisten und Anfragen

| Feld | Inhalt |
| --- | --- |
| `hat_regeltypen` | **Hat Regeltypen**: Liste der für die Stelle belegten oder vorläufig erfassten Regeltypen. Bei neu angelegten oder inhaltlich bearbeiteten Stellen ist mindestens ein Eintrag Pflicht. `hat_regeltypen: []` im nicht bearbeiteten Altbestand heißt, dass noch kein Typ erfasst ist. Je Eintrag `regeltyp`, `regeltyp_sicherheit` (`sicher` oder `unsicher`), `quelle` und optional `bemerkung`. Pro Regeltyp nur einen Eintrag. Bei `sicher` muss `quelle` einen HTTP(S)-Link zum Beleg enthalten. Ohne Beleg heißt der Status `unsicher`. Bei bestehenden Stellen kann das Feld fehlen. Weder ein fehlendes Feld noch eine leere Liste ist eine Negativaussage. Nicht aus `gilt_fuer` abschreiben: Daraus kann das Frontend bereits belegte Typen ergänzen und doppelte Typen zusammenführen. `hat_regeltypen` sagt nicht, dass eine konkrete Regel für die Stelle gilt. |
| `namenslisten` | Objekt mit einer Zeile pro Namensliste. Jede Liste braucht `regeltypen` mit mindestens einem Regeltyp. `nachweise` ordnet Quellen und Stand einzelnen erfassten Regeltypen zu. Keine einzelnen Dokumenttitel speichern. |
| `anfrage_reaktionen` | Optional. Liste öffentlicher FragDenStaat-Anfragen mit `anfrage_url` und festen `reaktionen`. Im öffentlichen Markdown lesbar, auf Betriebsregeln.org nicht angezeigt. Nur ohne Anmeldung belegte Reaktionen aufnehmen. |

Mehr zum [Stellenverzeichnis](Stellen/README.md).

## Namenslisten bündeln

Standardbündel sind Dienst-, Rahmendienst- und Einzelrahmendienstvereinbarungen; Betriebs-, Gesamtbetriebs- und Konzernbetriebsvereinbarungen; sowie Dienstanweisungen und Organisationsverfügungen. Andere erfasste Typen behalten eigene Namenslisten und werden keinem Standardbündel hinzugerechnet.

```yaml
namenslisten:
  dienstvereinbarungen:
    regeltypen:
      - dienstvereinbarung
      - rahmendienstvereinbarung
      - einzelrahmendienstvereinbarung
    nachweise:
      dienstvereinbarung:
        alle_titel_bekannt: true
        bekannt_seit: "2026-02-13"
        quelle: "https://fragdenstaat.de/anfrage/namen-dienstvereinbarungen-bundesministerium-der-justiz-und-fuer-verbraucherschutz/#nachricht-1089446"
        bemerkung: "Die Quelle betrifft nur Dienstvereinbarungen."
```

Jeder Regeltyp steht höchstens in einer Namensliste. `nachweise` ist ohne Eintrag (`{}`) erlaubt; dadurch bleiben die Typen unbestätigt. `alle_titel_bekannt`: `true` heißt Vollständigkeit des betreffenden Typs belegt, `false` nachweislich unvollständig, `null` unbekannt. Das Datum bezeichnet die Auskunft oder dokumentierte Veröffentlichung, nicht das Inkrafttreten. Erst wenn die Nachweise alle Typen im Bündel abdecken, ist das Bündel vollständig. Ein Typ im Anfragebündel beweist nicht, dass die Stelle diesen Typ hat oder eine konkrete Regel für sie gilt.

Der PR-Check überträgt alte Nachweise auf ihren ursprünglichen Typ und ergänzt fehlende Namenslisten für `hat_regeltypen`. Beim Entfernen eines Regeltyps wird nur sein Mitgliedseintrag mit zugehörigem Nachweis entfernt, nicht das restliche Bündel. Wird eine Namensliste oder ein Mitglied daraus entfernt, entfernt der Check die entsprechenden bisher zugeordneten Regeltypen, solange sie nicht einer anderen Liste zugeordnet wurden. Der letzte erfasste Regeltyp darf dabei nicht versehentlich verschwinden.

Bestand prüfen: `python skripte/namenslisten_migrieren.py` (ohne Schreiben); mit `--schreiben` anwenden.

## Reaktionen auf FragDenStaat-Anfragen

`anfrage_reaktionen` ist optional und gehört zur **Stelle**. Eine Anfrage kann mehrere Tags haben und steht pro Stelle nur einmal in dieser Liste. `anfrage_url` ist die öffentliche FragDenStaat-Anfrageseite ohne Suchparameter oder Sprungmarke. Als Reaktion zählt nur, was dort ohne Anmeldung nachvollziehbar ist. Keine Nachrichtentexte, persönlichen Kontaktdaten oder privaten Hinweise erfassen. Ein fehlender Eintrag sagt nichts darüber aus, ob die Stelle geantwortet hat.

| Wert | Bedeutung |
| --- | --- |
| `abgelehnt` | Abgelehnt |
| `eingegrenzt` | Um Eingrenzung gebeten |
| `kosten` | Kosten verlangt |
| `rueckfrage` | Rückfrage gestellt |
| `verlaengert` | Frist verlängert |
| `weitergeleitet` | Weitergeleitet |
| `empfang` | Eingang bestätigt |
| `teilauskunft` | Teilweise beantwortet |
| `auskunft` | Auskunft erteilt |
| `dokumente` | Dokumente bereitgestellt |
| `sonstiges` | Sonstige öffentlich belegte Reaktion |

Beispiel mit einem Platzhalter für die Anfrage:

```yaml
anfrage_reaktionen:
  - anfrage_url: https://fragdenstaat.de/anfrage/beispiel/
    reaktionen:
      - eingegrenzt
      - kosten
```

Die Tags sind in der GitHub-Markdown-Datei öffentlich lesbar, aber kein Teil der öffentlichen Anzeige auf Betriebsregeln.org. Browserlokale Redaktionsnotizen werden nicht automatisch veröffentlicht.

### Frühere Anfragen einer Namensliste

`namenslisten.<liste>.anfrage_url` enthält optional den Link zur aktuell geführten öffentlichen Anfrage. `namenslisten.<liste>.alte_anfragen` enthält **nur eine Liste früherer öffentlicher Anfragelinks, ohne Datum und ohne Objekte**. Wird eine neue Anfrage als aktuell gesetzt, bleibt der bisherige Link in `alte_anfragen` erhalten. Derselbe Link soll pro Namensliste nur einmal vorkommen. Die FragDenStaat-Quelle unter einem Nachweis bleibt davon unberührt.

Reaktions-Tags stehen weiterhin einmal pro Stelle und Anfrage unter `anfrage_reaktionen`, verknüpft über dieselbe kanonische URL. Eine Anfrage, eine Ablehnung oder eine Gebührenforderung belegt nicht, dass die Namensliste vollständig ist. Dafür sind ausschließlich die typbezogenen `nachweise` da. Anfragelisten und Reaktions-Tags sind im Markdown sichtbar, werden aber auf Betriebsregeln.org nicht angezeigt.

```yaml
namenslisten:
  dienstvereinbarungen:
    regeltypen:
      - dienstvereinbarung
      - rahmendienstvereinbarung
      - einzelrahmendienstvereinbarung
    anfrage_url: https://fragdenstaat.de/anfrage/beispiel-aktuell/
    alte_anfragen:
      - https://fragdenstaat.de/anfrage/beispiel-zuerst/
      - https://fragdenstaat.de/anfrage/beispiel-frueher/
    nachweise: {}
anfrage_reaktionen:
  - anfrage_url: https://fragdenstaat.de/anfrage/beispiel-zuerst/
    reaktionen: [kosten]
```

## Gruppen

[Gruppen](Gruppen/README.md) ergänzen das Stellenverzeichnis. Eine bereits erfasste Behörde, ein Unternehmen oder eine andere Stelle behält ihre `bs…`-ID. Eine Gruppe bekommt eine `g…`-ID, wenn kein passender eigener Stelleneintrag vorhanden ist, etwa für ein Referat, einen Personalrat, einen regionalen Verband oder eine belegte Beschäftigtengruppe. Keine einzelnen Beschäftigten erfassen.

| Feld in `Gruppen/gN.md` | Was gehört hinein? |
| --- | --- |
| `gruppen_id` | Dauerhafte ID der Gruppe, z. B. `g4`. Sie entspricht dem Dateinamen und bleibt bei einer Namensänderung gleich. |
| `name` | Belegter Name der Gruppe; für eine Geltungsgruppe eine verständliche Bezeichnung, die den belegten Umfang nicht erweitert. |
| `art` | `arbeitgeber`, `gewerkschaftsgliederung`, `geltungsgruppe`, `organisationseinheit`, `personalvertretung` oder `gemeinschaft` (eine eigenständig auftretende Gemeinschaft ohne eigenen Stellen-Datensatz). Dieses Feld ist nicht die Ablagekategorie einer Betriebsregel. |
| `quellen` | Liste mit mindestens einer öffentlichen URL, die die Gruppe oder ihre im Dokument beschriebene Rolle belegt. |
| `stellen_ids` | Direkte Zuordnung zu einer oder mehreren vorhandenen Stellen (`bs…`), jeweils belegt. Bei einer Teilgruppe nur eintragen, wenn ihre Stellenzuordnung eine Einschränkung braucht oder sich nicht eindeutig aus der Obergruppe ergibt. |
| `teilgruppe_von` | Optionale ID genau einer vorhandenen Obergruppe (`g…`). Der Beleg muss zeigen, dass die Teilgruppe vollständig zur Obergruppe gehört. Kein Verweis auf sich selbst und keine Kreise. |

**Verhandlung und Geltung sind getrennt.** Eine Vertragspartei oder ihre Vertretung kann im Abschnitt „Verhandlungspartner“ verlinkt werden. Der „Geltungsbereich“ verweist dagegen auf die tatsächlich erfasste Gruppe und übernimmt Bedingungen und Ausnahmen aus der konkreten Fassung. Beispiel: Bei [BACom II](Vereinbarungen/r1709/dokument.md#2-geltungsbereich) erfasst [g4](Gruppen/g4.md) Beschäftigte nur, soweit sie BACom II oder seine Fachverfahren für ihre Aufgaben nutzen; daraus folgt keine pauschale Zuordnung aller Hamburger Dienststellen.

### Geltung über Gruppen

| Wo? | Was wird gespeichert und belegt? |
| --- | --- |
| Regel | `gilt_fuer`: eine oder mehrere eingeschlossene Gruppen. `gilt_nicht_fuer`: ausdrücklich ausgenommene Gruppen, falls vorhanden. Beide Listen enthalten nur `g…`-IDs. Beleg ist der Geltungssatz der konkreten Fassung. |
| Gruppe | `stellen_ids` für direkte Zuordnungen oder `teilgruppe_von` für eine belegte Obergruppe. Die Beziehung steht nur an der Gruppe. Eine Stelle kann mehrere Gruppen haben und eine Gruppe mehreren Stellen zugeordnet sein. |
| Website | Zeigt die Regel je zugeordneter Stelle einmal. Eine Teilgruppe ohne eigene Stellenliste übernimmt eine eindeutige einzelne Stelle ihrer Obergruppe. Hat die Obergruppe mehrere Stellen, werden diese nicht pauschal übernommen; die Teilgruppe braucht dann eine eigene belegte Zuordnung. Die Anzeige nennt Umfang und Ausnahmen, ohne daraus Geltung für die ganze Stelle oder Tochterunternehmen abzuleiten. |

#### Eindeutige Ein- und Ausschlüsse

- `gilt_fuer` muss mindestens eine gültige Gruppe enthalten. `gilt_nicht_fuer` kann fehlen oder leer sein. Doppelte IDs, nicht vorhandene Gruppen und dieselbe ID in beiden Listen sind unzulässig.
- Eine Ausnahme muss über mindestens einen `teilgruppe_von`-Schritt zu einer eingeschlossenen Gruppe führen. Der Ausschluss erfasst auch sämtliche Untergruppen dieser Ausnahme und hat Vorrang. Eine Untergruppe, die unter einer Ausnahme liegt, darf nicht zugleich ausdrücklich in `gilt_fuer` stehen.
- Obergruppenketten müssen auch nach einer Änderung oder Löschung gültig bleiben. Wenn eine Gruppenbeziehung geändert wird, sind die Regeln, die von dieser Beziehung abhängen, erneut zu prüfen. Aus zwei Gruppen mit unterschiedlichen Namen folgt nicht, dass sie sich personell nicht überschneiden.
- Eine ausgeschlossene Gruppe erzeugt keine zusätzliche Stellenseite. Kann eine Stellengeltung aus den Gruppen nicht eindeutig abgeleitet werden, bleibt sie offen. Weder die bereitstellende Stelle noch Wikidata ergänzen stillschweigend den Geltungsbereich.

#### Durchgehendes Beispiel: Beschäftigte bei BMW, ohne Auszubildende

Die folgenden drei **Ausschnitte** zeigen das Format. Die kurzen Gruppennamen werden in der Anzeige durch die zugehörige Stelle ergänzt. IDs, Links und Geltung sind nur ein Beispiel, keine Aussage über eine tatsächliche BMW-Vereinbarung.

```yaml
# In der Regel
gilt_fuer: [g1]        # Beschäftigte bei BMW
gilt_nicht_fuer: [g2]  # Auszubildende bei BMW
feldbelege:
  - felder: ['gilt_fuer[1]', 'gilt_nicht_fuer[1]']
    fundstelle: https://example.org/mobile-arbeit.pdf#page=2
    abrufdatum: '2026-12-10'
    bemerkung: "Der Geltungsabschnitt nennt Beschäftigte bei BMW und schließt Auszubildende aus."
```

```yaml
# In Gruppen/g1.md
gruppen_id: g1
name: Beschäftigte
stellen_ids: [bs123]  # BMW
feldbelege:
  - felder: [name, 'stellen_ids[1]']
    fundstelle: https://example.org/mobile-arbeit.pdf#page=2
    abrufdatum: '2026-12-10'
    bemerkung: "Der Abschnitt ordnet die genannte Beschäftigtengruppe der BMW AG zu."
```

```yaml
# In Gruppen/g2.md
gruppen_id: g2
name: Auszubildende
teilgruppe_von: g1
feldbelege:
  - felder: [name, teilgruppe_von]
    fundstelle: https://example.org/mobile-arbeit.pdf#page=2
    abrufdatum: '2026-12-10'
    bemerkung: "Der Geltungsabschnitt benennt Auszubildende als Teil der Beschäftigten bei BMW."
```

`g2` bleibt Teil von `g1`. Erst der Eintrag unter `gilt_nicht_fuer` schließt die Auszubildenden **bei dieser Regel** aus. Ohne diese Ausnahme gehören sie zum Umfang von `g1`. Eine Regel nur für Auszubildende kann direkt `g2` einschließen. Der Beleg zur Teilgruppe ersetzt nicht den Beleg für den Ausschluss in der Regel. Wikidata `ist_eine` klassifiziert die Stelle (z. B. „Unternehmen“), belegt aber weder diese Gruppenbeziehung noch die Regelgeltung.

## Gruppenregeln

[Gruppenregeln](Gruppenregeln/) sind Regelwerke einer Gemeinschaft ohne Stellen-Datensatz, zum Beispiel eine Vereinssatzung oder ein Verhaltenskodex. Sie stehen getrennt von Betriebsvereinbarungen und Weisungen. Eine Gruppe bekommt weder eine fiktive Stellen-ID noch eine FragDenStaat-Zuordnung.

| Feld | Was gehört hinein? |
| --- | --- |
| `dokument_id` | Dauerhafte ID `gr…`, passend zum Verzeichnis `Gruppenregeln/grN/`. |
| `titel` | Titel aus der Originalquelle. |
| `regeltyp` | `vereinssatzung` für die Satzung eines Vereins, `verhaltenskodex` für einen Code of Conduct. |
| `gruppen_id` | Vorhandene `g…`-ID der herausgebenden Gruppe. Das Feld sagt nicht, für welche Personen, Räume oder Veranstaltungen die Regel gilt. |
| `original`, `original_status` | Öffentlicher Originallink und `nur_verlinkt`. Das Original bleibt bei der Quelle; hier werden Titel und Metadaten erfasst. |
| `feldbelege` | Fundstelle, Abrufdatum und Bemerkung für alle inhaltlichen Werte. Der Link auf eine Satzung oder Wiki-Fassung bestätigt nicht automatisch deren heutige Geltung. |

`dokument.md` ist die Quelle innerhalb des Repos. `dokument.json` enthält dieselben Metadaten, den redaktionellen Hinweis im Markdown-Text und keine Kopie des Originalwortlauts. Beim ersten Import wird dieses getrennte Schema zusammen mit den Beispielen geprüft und freigegeben. Danach liest die Action die erlaubten Feldpfade und Typen aus der Basis auf `main`.

### Werte für den Gruppenregeltyp

| Gruppenregeltyp | Bedeutung |
| --- | --- |
| `vereinssatzung` | Satzung eines Vereins. |
| `verhaltenskodex` | Code of Conduct. |

## Felder im Detail: Wert und Format

Die Tabellen erklären jeden erlaubten Pfad einzeln. Feldnamen im YAML exakt wie dokumentiert schreiben. Bei einem Pfad mit Punkten sind die Teile verschachtelt; `*` steht für den Schlüssel im Namenslistenobjekt, nicht für ein wörtliches Sternchen. Datumswerte als Text `JJJJ-MM-TT` schreiben; fehlende Werte nicht erfinden. Pflichtfelder und erlaubte Werte hängen vom Datensatztyp und Status ab. Die darunterstehende technische Erlaubnisliste dient der GitHub Action.

### Betriebsregel

| Feldpfad | Was darf hinein? |
| --- | --- |
| `feldbelege.felder` | Liste konkreter Feldpfade; Listenpositionen ab 1, keine Platzhalter. Betroffene konkrete YAML-Pfade; jeder Pfad muss auf den belegten Wert zeigen. |
| `feldbelege.fundstelle` | Öffentliche HTTP(S)-URL. Öffentlicher Link zur genauen Fundstelle, möglichst mit Seite oder Nachricht. |
| `feldbelege.abrufdatum` | Tatsächliches Abrufdatum als Text `JJJJ-MM-TT`. Tatsächlicher Abruf der Fundstelle, nicht Datum ihrer Veröffentlichung. |
| `feldbelege.bemerkung` | Kurze, nicht leere Erklärung, wie die Fundstelle den Wert stützt. |
| `dokument_id` | Text: `r…` bei Betriebsregeln, `gr…` bei Gruppenregeln. Pflicht; muss dem Ordnernamen entsprechen. Interne r-Kennung; mit Ordnernamen und repo-weitem Index abgleichen. |
| `titel` | Wortlaut des Titels; am Dokumentkopf oder an der konkreten Namensliste prüfen. |
| `sprache` | Sprachcode; aus der Sprache des Dokuments, nicht aus der Website-Sprache bestimmen. |
| `art` | Erzeugte Ablagekategorie; Zuordnung des Regeltyps und Verzeichnis prüfen. |
| `website_dokument_id` | Historische Webseiten-ID; gegen die frühere Seite oder den Importbeleg prüfen. |
| `regeltyp` | Pflicht bei neuen Betriebsregeln; nur Werte aus [Werte für den Regeltyp](#werte-für-den-regeltyp). Konkrete Dokumentart; Selbstbezeichnung im Original oder amtliche Auskunft prüfen. |
| `regeltyp_sicherheit` | `sicher` oder `unsicher`; `sicher` nur mit Beleg. Pflicht bei neuen Betriebsregeln. Sicherheit der Typzuordnung; sicher nur bei eindeutigem Beleg. |
| `regeltyp_beleg.quelle` | Öffentlichen Nachweis für die Dokumentart öffnen und konkrete Fassung abgleichen. |
| `regeltyp_beleg.art` | Art des Typbelegs; etwa Originaldokument von einer Auskunft unterscheiden. |
| `regeltyp_beleg.rechtsgrundlage` | Genannte Rechtsgrundlage; die einschlägige, ggf. historische Fassung prüfen. |
| `bereitgestellt_von` | Text: genau eine vorhandene `bs…`-ID. Pflicht bei neuen Regeln ohne `gruppen_id`. Interne ID der bereitstellenden Stelle; Absender bzw. Veröffentlichende prüfen, keine Geltung ableiten. |
| `gruppen_id` | Text: `g…` einer vorhandenen herausgebenden Gruppe, statt `bereitgestellt_von`. Nachweis bei der Originalquelle prüfen; nicht als Geltungsbereich behandeln. |
| `titelquelle.url` | Öffentliche Fundstelle zum Titel; exakten Eintrag suchen. |
| `titelquelle.art` | Gattung der Titelquelle; Art der geöffneten Quelle überprüfen. |
| `titelquelle.bezeichnung` | Bezeichnung der Titelquelle; am Kopf oder an der Überschrift prüfen. |
| `titelquelle.fragdenstaat_id` | FragDenStaat-ID im Kontext der Titelquelle; mit dem referenzierten Profil abgleichen. |
| `titelquelle.fundstelle` | Genauere Fundstelle innerhalb der Titelquelle; etwa Nachricht, Seite oder Abschnitt. |
| `titelquelle.listenposition` | Position des Eintrags; die Nummer in der ursprünglichen Namensliste prüfen. |
| `titelquelle.stand` | Stand der Titelquelle; aus der Liste oder Veröffentlichung, nicht vom Abrufdatum übernehmen. |
| `titelquelle.stelle` | Stelle laut Titelquelle; den dort genannten Bezug prüfen. |
| `gilt_fuer` | Nicht leere Liste eindeutiger IDs vorhandener Gruppen (`g…`). Jede Aufnahme anhand des Geltungssatzes belegen. |
| `gilt_nicht_fuer` | Optionale Liste eindeutiger IDs vorhandener Teilgruppen (`g…`). Jede Ausnahme muss aus der Fassung hervorgehen und über mindestens einen `teilgruppe_von`-Schritt zu einer eingeschlossenen Gruppe führen. Dieselbe Gruppe darf nicht in beiden Listen stehen. Gruppen ohne diese Verbindung sind als Ausnahme unzulässig. |
| `haupttext_status` | `nur_titel`, `nur_original`, `teilweise_transkribiert` oder `transkribiert`. Verfügbarkeit des Haupttexts; Titel, Original, Teil- und Volltranskription auseinanderhalten. |
| `original` | Öffentliches Original; konkrete Fassung öffnen, bei FragDenStaat Vorschau statt Download. |
| `original_status` | Bei Betriebsregeln `nur_verlinkt` oder `nur_vorgang`; bei Gruppenregeln `nur_verlinkt`. Status des Originallinks; konkrete Fassung und bloßen Vorgang unterscheiden. |
| `original_abrufdatum` | Tatsächliches Abrufdatum des konkreten Originals. |
| `freigabequelle` | Öffentlicher Beleg für den Vorgang, nicht Ersatz für eine lesbare Originalfassung. |
| `online_recherche_am` | Datum der tatsächlich durchgeführten Online-Recherche; keine Aussage über Nichtvorhandensein. |
| `quellenkandidaten.titel` | Titel eines ungeprüften Quellenkandidaten; noch nicht als bestätigten Originaltitel werten. |
| `quellenkandidaten.url` | Link zum Kandidaten; Identität und Fassung vor Übernahme prüfen. |
| `hinweis_zur_quelle` | Redaktioneller Hinweis zur Quelle; von Originalwortlaut und Belegstatus trennen. |
| `quellenmetadaten.portal` | Amtliches Portal; mit dessen eigener Seitenbezeichnung abgleichen. |
| `quellenmetadaten.externe_dokument_id` | Dokumentkennung des Portals; auf der konkreten Dokumentseite prüfen. |
| `quellenmetadaten.normgeber` | Normgebende Stelle laut amtlicher Fundstelle. |
| `quellenmetadaten.aktenzeichen` | Aktenzeichen; mit dem amtlichen Dokumentkopf abgleichen. |
| `quellenmetadaten.fundstelle` | Amtliche Fundstellenangabe; z. B. Publikationsorgan und Seitenangabe. |
| `quellenmetadaten.fassung_vom` | Datum dieser Fassung laut Portal oder Dokument. |
| `quellenmetadaten.fassung_gueltig_ab` | Beginn des Fassungszeitraums laut Portal; nicht ohne Weiteres ursprüngliches Inkrafttreten. |
| `quellenmetadaten.fassung_gueltig_bis` | Ende des Fassungszeitraums laut Portal; aus leeren Angaben keine Unbefristung ableiten. |
| `anlagen.nummer` | Text, auch bei einer rein numerischen Nummer (z. B. `"1"`). Anlagennummer als Zeichenkette; mit Originalverzeichnis oder Anlagenkopf abgleichen. |
| `anlagen.name` | Name der Anlage; Überschrift der konkreten Anlage prüfen. |
| `anlagen.status` | `transkribiert`, `teilweise_transkribiert`, `nur_verlinkt` oder `fehlt`. Verfügbarkeit der einzelnen Anlage; getrennt vom Haupttext prüfen. |
| `anlagen.quelle` | Öffentlicher Link zur Anlage oder ihrer Seite im Original. |
| `anlagen.abrufdatum` | Tatsächliches Abrufdatum der Anlage. |
| `anlagen.art` | Art der Anlage; etwa Vordruck von Lesetext unterscheiden. |
| `bestandteile.titel` | Titel eines Abschnitts im selben Original; nicht automatisch als eigene Regel behandeln. |
| `bestandteile.quelle` | Fundstelle des Abschnitts, möglichst mit Seitenangabe. |
| `bestandteile.listenposition` | Position des Bestandteils in der ursprünglichen Namensliste. |
| `begleitmaterial.titel` | Titel des ergänzenden Materials; im Material oder der öffentlichen Liste prüfen. |
| `begleitmaterial.art` | Art des Materials; etwa FAQ, nicht ohne Nachweis als formelle Anlage einstufen. |
| `begleitmaterial.status` | Verfügbarkeit des Materials; Titelbeleg und Volltext unterscheiden. |
| `begleitmaterial.titelquelle.listenposition` | Position in der Liste, die das ergänzende Material nennt. |
| `begleitmaterial.titelquelle.url` | Öffentliche Quelle zum Titel des Begleitmaterials. |
| `begleitmaterial.beleg_zur_einordnung` | Beleg, warum das Material zu dieser Regel gehört; kein Ersatz für sein Original. |
| `anfragen.url` | Kanonische öffentliche URL der Anfrage; Identität und Empfänger prüfen. |
| `anfragen.gestellt_am` | Datum der Antragstellung; anhand der öffentlichen Chronologie prüfen. |
| `anfragen.geprueft_am` | Datum der tatsächlich erfolgten Prüfung des Anfrageverlaufs. |
| `anfragen.fundstelle` | Öffentliche Fundstelle für den erfassten Anfrageverlauf. |
| `anfragen.ziele.ziel` | Angefragtes Ziel; Hauptdokument bzw. konkrete Anlage anhand der Anfrage identifizieren. |
| `anfragen.ziele.ergebnis` | Ergebnis je Ziel; tatsächliche Antwort oder bereitgestelltes Dokument prüfen. |
| `anfragen.ziele.geprueft_am` | Datum der Prüfung dieses einzelnen Ziels. |
| `anfragen.ziele.fundstelle` | Öffentliche Nachricht oder Anlage, die das Ergebnis des Ziels belegt. |
| `fassung` | Fassungsbezeichnung; mit Datum oder Versionsangabe auf der Quelle abgleichen. |
| `unterzeichnet_am` | Unterzeichnungsdatum; nicht mit Inkrafttreten gleichsetzen. |
| `inkrafttreten` | Belegter Beginn der Geltung; Inkrafttretensklausel oder ausdrückliche Bestätigung prüfen. |
| `gueltig_bis` | Belegtes Ende der Geltung; Befristung, Ablösung oder Aufhebung direkt prüfen. |
| `geltung_bestaetigt_am` | Datum der ausdrücklichen Bestätigung dieser Fassung. |
| `geltung_bestaetigt_quelle` | Öffentliche Quelle der Bestätigung; prüfen, ob sie sich auf dieselbe Fassung bezieht. |
| `fundstelle_inkrafttreten` | Fundstelle für den Regelungsbeginn; konkrete Klausel öffnen. |
| `heutige_geltung` | Heutiger Geltungsstatus; ohne belastbaren Nachweis als ungeprüft behandeln. |
| `evaluationen.gegenstand` | Gegenstand der Evaluation; im Wortlaut der Evaluationsklausel prüfen. |
| `evaluationen.nach_monaten` | Zahl der Monate bis zur Evaluation; nicht ohne belegten Fristbeginn in ein Datum umrechnen. |
| `evaluationen.fristbeginn` | Belegter Auslöser bzw. Beginn der Evaluationsfrist. |
| `evaluationen.rhythmus` | Vorgesehener Wiederholungsrhythmus laut Klausel. |
| `evaluationen.fundstelle` | Öffentlicher Beleg für Planung oder Durchführung. |
| `evaluationen.durchführung` | Erfasste tatsächliche Durchführung; nicht allein aus einer Soll-Klausel ableiten. |
| `transkription.zuletzt_geprueft_am` | Datum des vollständigen Haupttextabgleichs; kein OCR-, Import- oder Abrufdatum. |
| `transkription.hinweis` | Hinweis zur Transkription; vom Originalwortlaut getrennt lesen. |
| `transkription.redaktionelle_hinweise` | Redaktionelle Hinweise zum Text; nicht als Inhalt des Originals ausgeben. |
| `themen` | Themenzuordnung; prüfen, ob der Titel oder Originaltext das Thema trägt. |

### Stelle

| Feldpfad | Was darf hinein? |
| --- | --- |
| `feldbelege.felder` | Liste konkreter Feldpfade; Listenpositionen ab 1, keine Platzhalter. Betroffene konkrete YAML-Pfade; jeder Pfad muss auf den belegten Wert zeigen. |
| `feldbelege.fundstelle` | Öffentliche HTTP(S)-URL. Öffentlicher Link zur genauen Fundstelle, möglichst mit Seite oder Nachricht. |
| `feldbelege.abrufdatum` | Tatsächliches Abrufdatum als Text `JJJJ-MM-TT`. Tatsächlicher Abruf der Fundstelle, nicht Datum ihrer Veröffentlichung. |
| `feldbelege.bemerkung` | Kurze, nicht leere Erklärung, wie die Fundstelle den Wert stützt. |
| `stellen_id` | Text: interne Kennung `bs…`; keine externe ID. Interne bs-Kennung; zum Dateinamen und Stellendatensatz abgleichen. |
| `name` | Name der Stelle; offizielles Profil und gegebenenfalls Namensänderung prüfen. |
| `zustaendigkeit` | Zuständigkeit laut Behördenverzeichnis; nicht aus dem Namen oder Sitz ableiten. |
| `fragdenstaat_id` | Numerische Profil-ID, keine URL. Numerische FragDenStaat-ID; Profil öffnen und Identität prüfen. |
| `wikidata_id` | Wikidata-Q-ID, keine URL. Wikidata-Q-ID; Organisation statt gleichnamigem Ort, Gebäude oder Vorgänger prüfen. |
| `wikidata_kandidaten` | Mögliche Wikidata-Zuordnungen; nicht als bestätigt behandeln. |
| `ist_eine` | Liste direkter Wikidata-Q-IDs (P31). Direkte Wikidata-P31-Werte; am verknüpften Item prüfen, keine Oberklassen ergänzen. |
| `zuordnung` | Ergebnis des Identitätsabgleichs; anhand der übereinstimmenden Merkmale nachvollziehen. |
| `zuletzt_abgeglichen` | Datum des dokumentierten Abgleichs; kein Datum einer Namensänderung. |
| `kontakt_url` | Offizielle Kontakt- oder Tarifauskunftsseite; Zuordnung zur Stelle verifizieren. |
| `tarif_gewerkschaften.stellen_id` | Interne bs-Kennung der belegten gewerkschaftlichen Anlaufstelle. |
| `tarif_gewerkschaften.bereich` | Belegter Zuständigkeitsbereich der Gewerkschaft; keine Mitgliedschaft ableiten. |
| `tarif_gewerkschaften.quelle` | Öffentlicher Beleg für die Gewerkschaft und ihren Bereich. |
| `tarif_gewerkschaften.stand` | Datum/Stand der Zuordnung, sofern aus der Quelle nachvollziehbar. |
| `hat_regeltypen.regeltyp` | Regeltyp der Stelle; Existenz oder nachvollziehbaren Hinweis prüfen. |
| `hat_regeltypen.regeltyp_sicherheit` | `sicher` oder `unsicher`; `sicher` nur mit öffentlicher Beleg-URL. Sicherheit dieses Regeltyps; sicher nur mit eindeutiger Quelle. |
| `hat_regeltypen.quelle` | Quelle für den Regeltyp bei genau dieser Stelle. |
| `hat_regeltypen.bemerkung` | Erläuterung zur Einordnung oder verbleibenden Unsicherheit. |
| `namenslisten.*.regeltypen` | Liste mit mindestens einem Regeltyp; jeder Typ steht höchstens in einem Bündel. Regeltypen des Bündels; prüfen, was die Liste abdeckt oder anfragt. |
| `namenslisten.*.anfrage_url` | Aktuell geführte öffentliche Anfrage für das Bündel. |
| `namenslisten.*.alte_anfragen` | Liste früherer öffentlicher URLs, ohne Datumsfelder oder Objekte. Frühere öffentliche Anfragelinks als Liste ohne Datum; keine Duplikate. |
| `namenslisten.*.nachweise.*.alle_titel_bekannt` | `true` = vollständig belegt, `false` = nachweislich unvollständig, `null` = unbekannt. Vollständigkeit je Typ; nur true, wenn die Auskunft wirklich alle Titel abdeckt. |
| `namenslisten.*.nachweise.*.bekannt_seit` | Datum der belegten Auskunft oder Veröffentlichung für diesen Typ. |
| `namenslisten.*.nachweise.*.quelle` | Öffentliche Fundstelle des typbezogenen Nachweises. |
| `namenslisten.*.nachweise.*.bemerkung` | Erläuterung zu Umfang, Ausnahmen oder offenen Teilen des Nachweises. |
| `anfrage_reaktionen.anfrage_url` | Kanonischer Link zur öffentlichen Anfrage, auf die sich die Reaktion bezieht. |
| `anfrage_reaktionen.reaktionen` | Reaktionstags aus der öffentlich belegten Antwort; keinen Nachrichtentext übernehmen. |
| `transparenzvorschriften.quelle` | FragDenStaat-Profil, von dem die Transparenzzuordnung stammt. |
| `transparenzvorschriften.abgerufen_am` | Tatsächliches Abrufdatum der Transparenzdaten. |
| `transparenzvorschriften.vorschriften.fragdenstaat_gesetz_id` | ID der konkreten Vorschrift im FragDenStaat-Profil. |
| `transparenzvorschriften.vorschriften.tag` | Bezeichnung des Gesetzestags bei FragDenStaat. |
| `transparenzvorschriften.vorschriften.art` | Kategorie der Vorschrift; nicht aus der Zuständigkeit ableiten. |
| `transparenzvorschriften.vorschriften.quelle` | Link zur konkreten FragDenStaat-Gesetzesseite. |

### Gruppe

| Feldpfad | Was darf hinein? |
| --- | --- |
| `feldbelege.felder` | Liste konkreter Feldpfade; Listenpositionen ab 1, keine Platzhalter. Betroffene konkrete YAML-Pfade; jeder Pfad muss auf den belegten Wert zeigen. |
| `feldbelege.fundstelle` | Öffentliche HTTP(S)-URL. Öffentlicher Link zur genauen Fundstelle, möglichst mit Seite oder Nachricht. |
| `feldbelege.abrufdatum` | Tatsächliches Abrufdatum als Text `JJJJ-MM-TT`. Tatsächlicher Abruf der Fundstelle, nicht Datum ihrer Veröffentlichung. |
| `feldbelege.bemerkung` | Kurze, nicht leere Erklärung, wie die Fundstelle den Wert stützt. |
| `gruppen_id` | Text: interne Kennung `g…`; bei Gruppenregeln Verweis auf eine vorhandene Gruppe. Interne g-Kennung; mit Dateinamen abgleichen. |
| `name` | Belegter Gruppenname; bei Geltungsgruppen den erfassten Personenkreis nicht ausweiten. |
| `art` | Gruppenart; mit Rolle oder Funktion im Beleg abgleichen. |
| `quellen` | Liste öffentlicher URLs. Öffentliche Quellen für Gruppe und Rolle. |
| `stellen_ids` | Liste eindeutiger `bs…`-IDs; jede direkte Gruppen-Stellen-Zuordnung einzeln belegen. |
| `teilgruppe_von` | Optionale einzelne `g…`-ID der belegten Obergruppe. Verweis muss auf eine andere vorhandene Gruppe zeigen. Die Kette muss kreisfrei bleiben. |

### Gruppenregel

| Feldpfad | Was darf hinein? |
| --- | --- |
| `dokument_id` | Text: `r…` bei Betriebsregeln, `gr…` bei Gruppenregeln. Pflicht; muss dem Ordnernamen entsprechen. Interne gr-Kennung; mit Verzeichnis und Eindeutigkeit abgleichen. |
| `titel` | Originaltitel der Gruppenregel. |
| `regeltyp` | `vereinssatzung` oder `verhaltenskodex`. Typ der Gruppenregel; Satzung und Verhaltenskodex am Original unterscheiden. |
| `gruppen_id` | Text: interne Kennung `g…`; bei Gruppenregeln Verweis auf eine vorhandene Gruppe. Interne g-Kennung der herausgebenden Gruppe; nicht als Geltungsbereich lesen. |
| `original` | Öffentliche Originalseite der Gruppenregel; konkrete Fassung prüfen. |
| `original_status` | Bei Betriebsregeln `nur_verlinkt` oder `nur_vorgang`; bei Gruppenregeln `nur_verlinkt`. Verlinkungsstatus; nicht als heutige Geltung lesen. |
| `feldbelege.felder` | Liste konkreter Feldpfade; Listenpositionen ab 1, keine Platzhalter. Betroffene konkrete YAML-Pfade; jeder Pfad muss auf den belegten Wert zeigen. |
| `feldbelege.fundstelle` | Öffentliche HTTP(S)-URL. Öffentlicher Link zur genauen Fundstelle, möglichst mit Seite oder Nachricht. |
| `feldbelege.abrufdatum` | Tatsächliches Abrufdatum als Text `JJJJ-MM-TT`. Tatsächlicher Abruf der Fundstelle, nicht Datum ihrer Veröffentlichung. |
| `feldbelege.bemerkung` | Kurze, nicht leere Erklärung, wie die Fundstelle den Wert stützt. |

### JSON-Hülle

| Feldpfad | Was darf hinein? |
| --- | --- |
| `schema_version` | Version des technischen JSON-Formats; gegen den Exporter prüfen. |
| `metadaten` | Generiertes Objekt; enthält die YAML-Felder der Regel. Aus Markdown-YAML erzeugte Metadaten; mit der Quelle vergleichen. |
| `text_markdown` | Generierter Text; bleibt ohne Transkription leer, soweit das betreffende Format keine redaktionellen Hinweise vorsieht. Aus Markdown übernommener Text; mit dem Bereich nach YAML vergleichen. |
| `bilder` | Generierte Liste relativer Dateipfade. Relative Bildpfade des Exports; zugehörige Dateien und Referenzen prüfen. |

## Erlaubte Feldpfade für den Import

**Diese Tabellen sind die Erlaubnisliste für die GitHub Action.** Sie prüft neue und bearbeitete Datensätze von Regeln, Stellen und Gruppen. Neue oder geänderte Felder müssen hier mit ihrem vollständigen Feldpfad stehen, auch innerhalb von Listen. Ein Feld, das im Altbestand bereits vorhanden war, darf bei Regeln und Stellen unverändert bleiben. Neue oder geänderte Alt-Felder werden abgelehnt. Bei Gruppendateien gibt es diese Ausnahme nicht.

Ein Punkt trennt verschachtelte Felder. `*` steht in den Namenslisten für einen Listenschlüssel oder den Regeltyp unter `nachweise`, nicht für beliebige zusätzliche Felder. Die Prüfung verwendet immer die Erlaubnisliste aus `main`. Soll ein neues Feld eingeführt werden, zuerst die Freigabe in einem eigenen Doku-PR übernehmen, danach die Daten ändern.

### Belegpflicht je Datenfeld

Jeder neue oder geänderte inhaltliche YAML-Wert in einer Betriebsregel, Stelle, Gruppe oder Gruppenregel braucht eine öffentlich zugängliche **Fundstelle**, das tatsächliche **Abrufdatum** (`JJJJ-MM-TT`) und eine **Bemerkung**, die erklärt, wie der Wert belegt ist. Ein Beleg kann mehrere Felder abdecken, aber nur, wenn die Fundstelle jede dieser Angaben tatsächlich stützt. Pro Feld sind mehrere Belege möglich. Die Action prüft Zuordnung, URL-Format und Datum; ob die Quelle den Inhalt tatsächlich belegt, prüft die Redaktion.

```yaml
ist_eine:
  - Q896375
feldbelege:
  - felder: ['ist_eine[1]']
    fundstelle: https://www.wikidata.org/wiki/Q498251#P31
    abrufdatum: '2026-12-10'
    bemerkung: "Der verlinkte Wikidata-Eintrag nennt diese Klasse unter P31."
```

- Feldpfade sind konkret: verschachtelte Felder mit Punkt, Listenpositionen ab 1, beispielsweise `gilt_fuer[1]`. Nach einer Umsortierung prüfen, dass die Belege noch zum richtigen Eintrag zeigen.
- Fehlende oder unbekannte Werte nicht erfinden. `null`, leere Listen und leere Objekte sind keine Aussagen. `false` und `0` sind dagegen Werte und brauchen einen Beleg.
- Interne Kennungen (`dokument_id` bei Regeln, `stellen_id` bei Stellen, `gruppen_id` bei Gruppen, jeweils nur auf oberster Ebene), das bei Regeln erzeugte `art`, automatisch erzeugte Werte der Action und die Belege selbst brauchen keinen zusätzlichen Beleg. Externe IDs, verlinkte interne IDs und die Gruppenart sind inhaltliche Angaben.
- Unveränderte Altwerte werden nicht auf Vorrat nachbelegt. Ein bereits belegter Wert darf nicht durch Entfernen seines letzten Belegs unbelegt werden. Bisherige fachspezifische Belegfelder bleiben vorerst erhalten: Die Belegpflicht ändert ihre Bedeutung nicht und fehlende Abrufdaten werden nicht ergänzt, ohne die Quelle tatsächlich zu prüfen.
- Bei Wikidata übernimmt der Import direkte P31-Werte, keine aus Oberklassen abgeleiteten Typen. Die Klassifikation belegt weder einen Regeltyp noch die Geltung einer Regel. Der [P31-Importer](skripte/wikidata_p31_import.py) liest den Abgleich `ist-eine.json`, zeigt standardmäßig nur vorgeschlagene Dateien an und verändert sie erst lokal mit `--schreiben`. Er überspringt mehrdeutige Wikidata-Zuordnungen und überschreibt keine vorhandene Klassifikation.

### Feldpfade: Betriebsregel

| Feldpfade | Bedeutung |
| --- | --- |
| `feldbelege.felder`, `feldbelege.fundstelle`, `feldbelege.abrufdatum`, `feldbelege.bemerkung` | Fundstelle, Abrufdatum und Bemerkung für konkret benannte Datenfelder. |
| `dokument_id`, `titel`, `sprache`, `art`, `website_dokument_id` | Kennung, Anzeige und Ablage; `art` wird bei neuen Regeln erzeugt. |
| `regeltyp`, `regeltyp_sicherheit`, `regeltyp_beleg.quelle`, `regeltyp_beleg.art`, `regeltyp_beleg.rechtsgrundlage` | Typ und Beleg. |
| `bereitgestellt_von`, `gruppen_id`, `titelquelle.url`, `titelquelle.art`, `titelquelle.bezeichnung`, `titelquelle.fragdenstaat_id`, `titelquelle.fundstelle`, `titelquelle.listenposition`, `titelquelle.stand`, `titelquelle.stelle` | Bereitstellende Stelle oder herausgebende Gruppe und Fundstelle zum Titel. |
| `gilt_fuer`, `gilt_nicht_fuer` | Belegte Ein- und Ausschlüsse von Gruppen. |
| `haupttext_status`, `original`, `original_status`, `original_abrufdatum`, `freigabequelle`, `online_recherche_am` | Verfügbarkeit, verlinktes Original und Recherchezeitpunkt. |
| `quellenkandidaten.titel`, `quellenkandidaten.url`, `hinweis_zur_quelle` | Mögliche Fundstellen und Hinweise. |
| `quellenmetadaten.portal`, `quellenmetadaten.externe_dokument_id`, `quellenmetadaten.normgeber`, `quellenmetadaten.aktenzeichen`, `quellenmetadaten.fundstelle`, `quellenmetadaten.fassung_vom`, `quellenmetadaten.fassung_gueltig_ab`, `quellenmetadaten.fassung_gueltig_bis` | Metadaten der amtlichen Fundstelle. |
| `anlagen.nummer`, `anlagen.name`, `anlagen.status`, `anlagen.quelle`, `anlagen.abrufdatum`, `anlagen.art` | Formelle Anlagen. |
| `bestandteile.titel`, `bestandteile.quelle`, `bestandteile.listenposition` | Abschnitte im selben Original. |
| `begleitmaterial.titel`, `begleitmaterial.art`, `begleitmaterial.status`, `begleitmaterial.titelquelle.listenposition`, `begleitmaterial.titelquelle.url`, `begleitmaterial.beleg_zur_einordnung` | Zusätzliches Material und sein Beleg. |
| `anfragen.url`, `anfragen.gestellt_am`, `anfragen.geprueft_am`, `anfragen.fundstelle`, `anfragen.ziele.ziel`, `anfragen.ziele.ergebnis`, `anfragen.ziele.geprueft_am`, `anfragen.ziele.fundstelle` | Anfrageverlauf je Hauptdokument oder Anlage; siehe [IMPORT.md](IMPORT.md#3-wie-verlinke-ich-anfragen). |
| `fassung`, `unterzeichnet_am`, `inkrafttreten`, `gueltig_bis`, `geltung_bestaetigt_am`, `geltung_bestaetigt_quelle`, `fundstelle_inkrafttreten`, `heutige_geltung` | Belegte Fassung und zeitliche Geltung. |
| `evaluationen.gegenstand`, `evaluationen.nach_monaten`, `evaluationen.fristbeginn`, `evaluationen.rhythmus`, `evaluationen.fundstelle`, `evaluationen.durchführung` | Geplante und durchgeführte Evaluationen getrennt erfassen. |
| `transkription.zuletzt_geprueft_am` | Optionales ISO-Datum `JJJJ-MM-TT`: Letzter vollständiger Abgleich des transkribierten Haupttexts mit der konkret verlinkten Originalfassung. Nur bei `haupttext_status: transkribiert`, vorhandenem Text und Originallink. Anlagen separat prüfen; Import, OCR oder ein bloßer Abruf setzen das Datum nicht. |
| `transkription.hinweis`, `transkription.redaktionelle_hinweise`, `themen` | Hinweise zur Transkription und Schlagwörter für die Themensuche. |

### Feldpfade: Stelle

| Feldpfade | Bedeutung |
| --- | --- |
| `feldbelege.felder`, `feldbelege.fundstelle`, `feldbelege.abrufdatum`, `feldbelege.bemerkung` | Fundstelle, Abrufdatum und Bemerkung für konkret benannte Datenfelder. |
| `stellen_id`, `name`, `zustaendigkeit`, `fragdenstaat_id`, `wikidata_id`, `wikidata_kandidaten`, `ist_eine`, `zuordnung`, `zuletzt_abgeglichen` | Identität und Wikidata-Abgleich. |
| `kontakt_url`, `tarif_gewerkschaften.stellen_id`, `tarif_gewerkschaften.bereich`, `tarif_gewerkschaften.quelle`, `tarif_gewerkschaften.stand` | Offizieller Kontakt und belegte Gewerkschaftszuordnung für Tarifauskünfte. |
| `hat_regeltypen.regeltyp`, `hat_regeltypen.regeltyp_sicherheit`, `hat_regeltypen.quelle`, `hat_regeltypen.bemerkung` | Erfasste Regeltypen und ihre Belege. |
| `namenslisten.*.regeltypen`, `namenslisten.*.anfrage_url`, `namenslisten.*.alte_anfragen`, `namenslisten.*.nachweise.*.alle_titel_bekannt`, `namenslisten.*.nachweise.*.bekannt_seit`, `namenslisten.*.nachweise.*.quelle`, `namenslisten.*.nachweise.*.bemerkung` | Namenslisten und Belege je Typ. |
| `anfrage_reaktionen.anfrage_url`, `anfrage_reaktionen.reaktionen` | Öffentliche Reaktion zur jeweiligen Anfrage. |
| `transparenzvorschriften.quelle`, `transparenzvorschriften.abgerufen_am`, `transparenzvorschriften.vorschriften.fragdenstaat_gesetz_id`, `transparenzvorschriften.vorschriften.tag`, `transparenzvorschriften.vorschriften.art`, `transparenzvorschriften.vorschriften.quelle` | Transparenzvorschriften laut FragDenStaat. |

### Feldpfade: Gruppe

| Feldpfade | Bedeutung |
| --- | --- |
| `feldbelege.felder`, `feldbelege.fundstelle`, `feldbelege.abrufdatum`, `feldbelege.bemerkung` | Fundstelle, Abrufdatum und Bemerkung für konkret benannte Datenfelder. |
| `gruppen_id`, `name`, `art`, `quellen`, `stellen_ids`, `teilgruppe_von` | Kennung, Bezeichnung, Art, Belege und optionale direkte Stellenzuordnung oder Teilgruppenbeziehung. |

### Feldpfade: Gruppenregel

| Feldpfade | Bedeutung |
| --- | --- |
| `dokument_id`, `titel`, `regeltyp`, `gruppen_id`, `original`, `original_status` | Kennung, Typ, Herausgeber und öffentliches Original. |
| `feldbelege.felder`, `feldbelege.fundstelle`, `feldbelege.abrufdatum`, `feldbelege.bemerkung` | Belege der inhaltlichen Felder. |

### Feldpfade: JSON-Hülle

| Feldpfade | Bedeutung |
| --- | --- |
| `schema_version`, `metadaten`, `text_markdown`, `bilder` | Technische Hülle der erzeugten Regel-JSON. Unter `metadaten` gelten die Feldpfade der Betriebsregel. |
