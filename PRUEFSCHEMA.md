# Technisches Prüfschema

Vorübergehend liest der Pflichtcheck diese Datei statt der Lesefassung `DATENFELDER.md`. Ausgangspunkt ist die unveränderte Feldliste aus `main`. Änderungen am Prüfschema bitte separat prüfen.

### Werte für den Regeltyp

| `art` | Zulässige Werte für `regeltyp` (wenn belegt) |
| --- | --- |
| `vereinbarung` | `dienstvereinbarung`, `rahmendienstvereinbarung`, `einzelrahmendienstvereinbarung`, `betriebsvereinbarung`, `gesamtbetriebsvereinbarung`, `konzernbetriebsvereinbarung`, `integrationsvereinbarung`, `inklusionsvereinbarung`, `hamburger_regelung_paragraf_93`, `satzung`, `verhaltenskodex`, `leitbild` |
| `weisung` | `dienstanweisung`, `geschaeftsanweisung`, `dienstvorschrift`, `organisationsverfuegung`, `richtlinie`, `erlass`, `leitlinie`, `verwaltungsvorschrift`, `hausordnung`, `schulordnung` |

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

#### Geltung, Fassung und Evaluation

| Feld | Inhalt |
| --- | --- |
| `gilt_fuer` | Pflicht: Liste mit mindestens einer belegten, vorhandenen `bs…`-ID. Jede direkte Zuordnung einzeln belegen. |
| `gilt_nicht_fuer` | Optionale Liste mit vorhandenen `bs…`-IDs. Nur belegte vollständige Ausnahmen aus der sonst geltenden Stellenliste. |
| `geltung_einschraenkungen.stellen_id` | Optionale Einschränkung für eine Stelle, bei der die Regel grundsätzlich gilt. Vorhandene `bs…`-ID. |
| `geltung_einschraenkungen.beschreibung` | Belegter Hinweis zum Personenkreis oder zur Einschränkung, z. B. „Auszubildende ausgenommen“. Die Regel bleibt bei der Stelle sichtbar. |
| `fassung` | Fassungsbezeichnung; mit Datum oder Versionsangabe auf der Quelle abgleichen. |
| `unterzeichnet_am` | Unterzeichnungsdatum; nicht mit Inkrafttreten gleichsetzen. |
| `inkrafttreten` | Belegter Beginn der Geltung; Inkrafttretensklausel oder ausdrückliche Bestätigung prüfen. |
| `gueltig_bis` | Belegtes Ende der Geltung; Befristung, Ablösung oder Aufhebung direkt prüfen. |
| `geltung_bestaetigt_am` | Datum einer ausdrücklichen Bestätigung genau dieser Fassung. Der Bestätigungslink steht in `feldbelege`. |
| `heutige_geltung` | Belegter aktueller Status. Ohne Beleg weglassen; die Anzeige lautet „Nicht geprüft“. |
| `rechtsgrundlage` | Optionale kurze Rechtsgrundlagenangabe als Text, so wie sie für diese Regel belegt ist. Keine Beleg-URL und keine aus dem Regeltyp geratene Vorschrift. |
| `evaluationen.gegenstand` | Gegenstand der Evaluation; im Wortlaut der Evaluationsklausel prüfen. |
| `evaluationen.nach_monaten` | Zahl der Monate bis zur Evaluation; nicht ohne belegten Fristbeginn in ein Datum umrechnen. |
| `evaluationen.fristbeginn` | Belegter Auslöser bzw. Beginn der Evaluationsfrist. |
| `evaluationen.rhythmus` | Vorgesehener Wiederholungsrhythmus laut Klausel. |
| `evaluationen.durchführung` | Erfasste tatsächliche Durchführung; nicht allein aus einer Soll-Klausel ableiten. |

#### Original, Recherche und amtliche Fundstelle

| Feld | Inhalt |
| --- | --- |
| `original` | Öffentliches Original; konkrete Fassung öffnen, bei FragDenStaat Vorschau statt Download. |
| `original_status` | `nur_verlinkt` oder `nur_vorgang`. Status des Originallinks; konkrete Fassung und bloßen Vorgang unterscheiden. |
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

<a id="haupttext-transkription-und-anlagen"></a>

#### Volltext, Transkription und Themen

| Feld | Inhalt |
| --- | --- |
| `haupttext_status` | `nur_titel`, `nur_original`, `teilweise_transkribiert` oder `transkribiert`. Verfügbarkeit des Haupttexts; Titel, Original, Teil- und Volltranskription auseinanderhalten. |
| `transkription.zuletzt_geprueft_am` | Datum des vollständigen Haupttextabgleichs; kein OCR-, Import- oder Abrufdatum. |
| `transkription.hinweis` | Hinweis zur Transkription; vom Originalwortlaut getrennt lesen. |
| `transkription.redaktionelle_hinweise` | Redaktionelle Hinweise zum Text; nicht als Inhalt des Originals ausgeben. |
| `themen` | Themenzuordnung; prüfen, ob der Titel oder Originaltext das Thema trägt. |

#### Anlagen, Bestandteile und Begleitmaterial

| Feld | Inhalt |
| --- | --- |
| `anlagen.nummer` | Text, auch bei einer rein numerischen Nummer (z. B. `"1"`). Anlagennummer als Zeichenkette; mit Originalverzeichnis oder Anlagenkopf abgleichen. |
| `anlagen.name` | Name der Anlage; Überschrift der konkreten Anlage prüfen. |
| `anlagen.status` | `transkribiert`, `teilweise_transkribiert`, `nur_verlinkt` oder `fehlt`. Verfügbarkeit der einzelnen Anlage; getrennt vom Haupttext prüfen. |
| `anlagen.quelle` | Öffentlicher Link zur Anlage oder ihrer Seite im Original. |
| `anlagen.art` | Art der Anlage; etwa Vordruck von Lesetext unterscheiden. |
| `bestandteile.titel` | Titel eines Abschnitts im selben Original; nicht automatisch als eigene Regel behandeln. |
| `bestandteile.quelle` | Fundstelle des Abschnitts, möglichst mit Seitenangabe. |
| `bestandteile.listenposition` | Position des Bestandteils in der ursprünglichen Namensliste. |
| `begleitmaterial.titel` | Titel des ergänzenden Materials; im Material oder der öffentlichen Liste prüfen. |
| `begleitmaterial.art` | Art des Materials; etwa FAQ, nicht ohne Nachweis als formelle Anlage einstufen. |
| `begleitmaterial.status` | Verfügbarkeit des Materials; Titelbeleg und Volltext unterscheiden. |

#### Anfragen und Ergebnisse

| Feld | Inhalt |
| --- | --- |
| `anfragen.url` | Kanonische öffentliche URL der Anfrage; Identität und Empfänger prüfen. |
| `anfragen.gestellt_am` | Datum der Antragstellung; anhand der öffentlichen Chronologie prüfen. |
| `anfragen.geprueft_am` | Datum der tatsächlich erfolgten Prüfung des Anfrageverlaufs. |
| `anfragen.ziele.ziel` | Angefragtes Ziel; Hauptdokument bzw. konkrete Anlage anhand der Anfrage identifizieren. |
| `anfragen.ziele.ergebnis` | Ergebnis je Ziel; tatsächliche Antwort oder bereitgestelltes Dokument prüfen. |
| `anfragen.ziele.geprueft_am` | Datum der Prüfung dieses einzelnen Ziels. |

#### Belege je Feld

| Feld | Inhalt |
| --- | --- |
| `feldbelege.felder` | Welche Werte belegt werden. Konkrete Feldpfade angeben, bei Listen ab 1, z. B. `gilt_fuer[1]`. |
| `feldbelege.fundstelle` | Öffentliche URL zur konkreten Quelle, möglichst mit Seite oder Absatz. Bei FragDenStaat die Vorschau verlinken. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Quelle (`JJJJ-MM-TT`), nicht das Datum des Dokuments. |
| `feldbelege.bemerkung` | Kurz erklären, wie die Quelle den Wert belegt, z. B. „Titel laut Namensliste, Nr. 12“. |

### Feldpfade: JSON-Hülle

#### Automatisch erzeugte JSON-Felder

| Feld | Inhalt |
| --- | --- |
| `schema_version` | Version des technischen JSON-Formats; gegen den Exporter prüfen. |
| `metadaten` | Generiertes Objekt; enthält die YAML-Felder der Regel. Aus Markdown-YAML erzeugte Metadaten; mit der Quelle vergleichen. |
| `text_markdown` | Generierter Text; bleibt ohne Transkription leer, soweit das betreffende Format keine redaktionellen Hinweise vorsieht. Aus Markdown übernommener Text; mit dem Bereich nach YAML vergleichen. |
| `bilder` | Generierte Liste relativer Dateipfade. Relative Bildpfade des Exports; zugehörige Dateien und Referenzen prüfen. |

### Feldpfade: Stelle

#### Identität und Abgleich

| Feld | Inhalt |
| --- | --- |
| `stellen_id` | Text: interne Kennung `bs…`; keine externe ID. Interne bs-Kennung; zum Dateinamen und Stellendatensatz abgleichen. |
| `name` | Name der Stelle; offizielles Profil und gegebenenfalls Namensänderung prüfen. |
| `zustaendigkeit` | Zuständigkeit laut Behördenverzeichnis; nicht aus dem Namen oder Sitz ableiten. |
| `fragdenstaat_id` | Numerische Profil-ID, keine URL. Numerische FragDenStaat-ID; Profil öffnen und Identität prüfen. |
| `wikidata_id` | Wikidata-Q-ID, keine URL. Wikidata-Q-ID; Organisation statt gleichnamigem Ort, Gebäude oder Vorgänger prüfen. |
| `wikidata_kandidaten` | Mögliche Wikidata-Zuordnungen; nicht als bestätigt behandeln. |
| `ist_eine` | Direkte Wikidata-Klassen (P31) als Q-IDs. Als Filter nutzbar, aber kein Regeltyp oder Beleg der Geltung. |
| `zuordnung` | Ergebnis des Identitätsabgleichs; anhand der übereinstimmenden Merkmale nachvollziehen. |
| `zuletzt_abgeglichen` | Datum des dokumentierten Abgleichs; kein Datum einer Namensänderung. |

#### Kontakt und Tarifauskünfte

| Feld | Inhalt |
| --- | --- |
| `kontakt_url` | Offizielle Kontakt- oder Tarifauskunftsseite; Zuordnung zur Stelle verifizieren. |
| `tarif_gewerkschaften.stellen_id` | Interne bs-Kennung der belegten gewerkschaftlichen Anlaufstelle. |
| `tarif_gewerkschaften.bereich` | Belegter Zuständigkeitsbereich der Gewerkschaft; keine Mitgliedschaft ableiten. |
| `tarif_gewerkschaften.stand` | Datum/Stand der Zuordnung, sofern aus der Quelle nachvollziehbar. |

#### Transparenzvorschriften

| Feld | Inhalt |
| --- | --- |
| `transparenzvorschriften.vorschriften.fragdenstaat_gesetz_id` | ID der konkreten Vorschrift im FragDenStaat-Profil. |
| `transparenzvorschriften.vorschriften.tag` | Bezeichnung des Gesetzestags bei FragDenStaat. |
| `transparenzvorschriften.vorschriften.art` | Kategorie der Vorschrift; nicht aus der Zuständigkeit ableiten. |
| `transparenzvorschriften.vorschriften.quelle` | Link zur konkreten FragDenStaat-Gesetzesseite. |

#### Regeltypen der Stelle

| Feld | Inhalt |
| --- | --- |
| `hat_regeltypen.regeltyp` | Regeltyp der Stelle; Existenz oder nachvollziehbaren Hinweis prüfen. |
| `hat_regeltypen.regeltyp_sicherheit` | `sicher` nur mit eindeutigem Beleg zum konkreten Eintrag, andernfalls `unsicher`. Fundstelle und Erklärung im Standardbeleg hinterlegen. |

#### Geltung bei weiteren Stellen

| Feld | Inhalt |
| --- | --- |
| `geltung_auch_fuer.regeltyp` | Regeltyp aus der Liste unter [Regeln](#werte-für-den-regeltyp). Nur verwenden, wenn die Fundstelle die Weitergeltung für diesen Typ trägt. |
| `geltung_auch_fuer.stellen_id` | Vorhandene `bs…`-ID der weiteren Stelle. Ein Eintrag je Kombination aus Regeltyp und Zielstelle. Keine Selbstverweise. |

Die Zuordnung steht bei der Ausgangsstelle, etwa dem Innenministerium. Belege in `feldbelege` referenzieren beide Werte, z. B. `geltung_auch_fuer[1].regeltyp` und `geltung_auch_fuer[1].stellen_id`. Eine Zuordnung, die nur für eine bestimmte Vereinbarung belegt ist, gehört direkt in deren `gilt_fuer`, nicht in die allgemeine Liste der Stelle.

#### Namenslisten und Nachweise

| Feld | Inhalt |
| --- | --- |
| `namenslisten.*.regeltypen` | Mindestens ein Regeltyp pro Bündel. Jeder Regeltyp darf höchstens in einem Bündel stehen. |
| `namenslisten.*.anfrage_url` | Aktuell geführte öffentliche Anfrage für das Bündel. |
| `namenslisten.*.alte_anfragen` | Frühere öffentliche Anfragelinks als Liste, ohne Datum und ohne Duplikate. |
| `namenslisten.*.nachweise.*.alle_titel_bekannt` | `true`: alle Titel belegt; `false`: nachweislich unvollständig; `null`: unbekannt. Gilt nur für diesen Typ im Bündel. |
| `namenslisten.*.nachweise.*.bekannt_seit` | Datum der belegten Auskunft oder Veröffentlichung für diesen Typ. |

#### Reaktionen auf Anfragen

| Feld | Inhalt |
| --- | --- |
| `anfrage_reaktionen.anfrage_url` | Kanonischer Link zur öffentlichen Anfrage, auf die sich die Reaktion bezieht. |
| `anfrage_reaktionen.reaktionen` | Nur öffentlich belegte Tags. Kein Nachrichtentext; die Website zeigt die Tags nicht an. |

#### Belege je Feld

| Feld | Inhalt |
| --- | --- |
| `feldbelege.felder` | Welche Werte belegt werden. Konkrete Feldpfade angeben, bei Listen ab 1, z. B. `gilt_fuer[1]`. |
| `feldbelege.fundstelle` | Öffentliche URL zur konkreten Quelle, möglichst mit Seite oder Absatz. Bei FragDenStaat die Vorschau verlinken. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Quelle (`JJJJ-MM-TT`), nicht das Datum des Dokuments. |
| `feldbelege.bemerkung` | Kurz und konkret: Wie stützt die Quelle den Wert? Beispiel: „Titel laut Deckblatt“. |
