# Datenfelder

[Regeln](#regeln) · [Stellen](#stellen) · [Gruppen](#gruppen)  
[Importanleitung](IMPORT.md) · [Prüfanleitung](PRUEFEN.md)

## Regeln

Vereinbarungen, Weisungen und Regeln mit einer Gruppe als Herausgeberin verwenden `r…`-IDs. `dokument.md` ist maßgeblich; die Action erzeugt `dokument.json` und leitet `art` aus `regeltyp` ab. Neue Satzungen, CoCs, Leitbilder, Haus- und Schulordnungen gehören in dieselbe Ablage. Eine bereitstellende Stelle oder eine herausgebende Gruppe ist nicht automatisch das Ziel der Regel.

### Belegpflicht je Datenfeld

Jeder neue oder geänderte **inhaltliche Wert** braucht eine öffentliche Quelle, das tatsächliche Abrufdatum und eine kurze Bemerkung. Die Belege stehen in `feldbelege`. Dieselbe Quelle kann mehrere Werte belegen, wenn sie alle Aussagen stützt. Die eigenen Projekt-IDs und automatisch erzeugte Werte wie `art` brauchen keinen eigenen Beleg. Eine ID, die auf einen anderen Datensatz verweist, ist dagegen zu belegen.

Unbekannte Werte nicht erfinden. Leere Listen, leere Objekte und `null` behaupten nichts; `false` oder `0` sind Werte. Daten als `JJJJ-MM-TT` schreiben. Punkte in Feldpfaden stehen für verschachtelte Felder, `*` für den jeweiligen Schlüssel in einer Namensliste; in `feldbelege.felder` immer den konkreten Pfad verwenden. Unveränderte Altdaten nicht ohne Prüfung nachbelegen.

Die Tabellen unter **Feldpfade** sind zugleich die Erlaubnisliste für die GitHub Action. Sie liest dafür den geschützten Basisbranch; ein Daten-PR kann neue Felder nicht selbst freigeben. Die Redaktion prüft den Inhalt der Quellen.

### Werte für den Regeltyp

| `art` | Zulässige Werte für `regeltyp` (wenn belegt) |
| --- | --- |
| `vereinbarung` | `dienstvereinbarung`, `rahmendienstvereinbarung`, `einzelrahmendienstvereinbarung`, `betriebsvereinbarung`, `gesamtbetriebsvereinbarung`, `konzernbetriebsvereinbarung`, `integrationsvereinbarung`, `inklusionsvereinbarung`, `hamburger_regelung_paragraf_93`, `satzung`, `verhaltenskodex`, `leitbild` |
| `weisung` | `dienstanweisung`, `geschaeftsanweisung`, `dienstvorschrift`, `organisationsverfuegung`, `richtlinie`, `erlass`, `leitlinie`, `verwaltungsvorschrift`, `hausordnung`, `schulordnung` |

### Geltung über Gruppen

`gilt_fuer` und `gilt_nicht_fuer` sind zwei getrennte Listen. Beispiel: `gilt_fuer: [g1]` und `gilt_nicht_fuer: [g2]`. Die Ausnahme ist nur zulässig, wenn `g2` über `teilgruppe_von` direkt oder indirekt zu einer eingeschlossenen Gruppe gehört. Der Ausschluss erfasst deren Untergruppen. Keine Duplikate, fehlenden IDs oder ausdrückliche Wiedereinschlüsse unterhalb eines Ausschlusses. Bei geänderten Gruppenbeziehungen werden betroffene Regeln erneut geprüft. Die Website zeigt nur belegbar zugeordnete Stellen an, nicht automatisch die gesamte Belegschaft oder Tochterunternehmen.

<a id="betriebsregeln-ablage-und-regeltyp"></a>

### Feldpfade: Betriebsregel

#### Titel, ID und Regeltyp

| Feld | Inhalt |
| --- | --- |
| `dokument_id` | Repositoryweit eindeutige `r…`-ID, passend zum Ordnernamen. Interne Kennung; braucht keine externe Fundstelle. |
| `titel` | Wortlaut des Titels; am Dokumentkopf oder an der konkreten Namensliste prüfen. |
| `sprache` | Sprachcode; aus der Sprache des Dokuments, nicht aus der Website-Sprache bestimmen. |
| `art` | Ablagekategorie oder Gruppenart. Bei Regeln erzeugt die Action sie aus `regeltyp`; nicht von Hand setzen. |
| `website_dokument_id` | Historische Webseiten-ID; gegen die frühere Seite oder den Importbeleg prüfen. |
| `regeltyp` | Pflicht bei neuen Betriebsregeln; nur Werte aus [Werte für den Regeltyp](#werte-für-den-regeltyp). Konkrete Dokumentart; Selbstbezeichnung im Original oder amtliche Auskunft prüfen. |
| `regeltyp_sicherheit` | Pflicht: `sicher` nur mit eindeutiger Quelle; andernfalls `unsicher`. |
| `regeltyp_beleg.quelle` | Spezifischer Altbeleg oder Zusatzkontext zum Regeltyp. Maßgeblich für neue Werte ist der Beleg zu `regeltyp` in `feldbelege`. |
| `regeltyp_beleg.art` | Art des Typbelegs; etwa Originaldokument von einer Auskunft unterscheiden. |
| `regeltyp_beleg.rechtsgrundlage` | Genannte Rechtsgrundlage; die einschlägige, ggf. historische Fassung prüfen. |

<a id="quelle-und-bereitstellung"></a>

#### Herausgabe und Namenslistenkontext

| Feld | Inhalt |
| --- | --- |
| `bereitgestellt_von` | Text: genau eine vorhandene `bs…`-ID. Pflicht bei neuen Regeln ohne `gruppen_id`. Interne ID der bereitstellenden Stelle; Absender bzw. Veröffentlichende prüfen, keine Geltung ableiten. |
| `gruppen_id` | Text: `g…` einer vorhandenen herausgebenden Gruppe, statt `bereitgestellt_von`. Nachweis bei der Originalquelle prüfen; nicht als Geltungsbereich behandeln. |
| `titelquelle.art` | Gattung der Namensliste oder Titelnennung. Die Titel-URL selbst steht nur in `feldbelege`. |
| `titelquelle.bezeichnung` | Bezeichnung der Titelquelle; am Kopf oder an der Überschrift prüfen. |
| `titelquelle.fragdenstaat_id` | FragDenStaat-ID im Kontext der Titelquelle; mit dem referenzierten Profil abgleichen. |
| `titelquelle.listenposition` | Position des Eintrags; die Nummer in der ursprünglichen Namensliste prüfen. |
| `titelquelle.stand` | Stand der Titelquelle; aus der Liste oder Veröffentlichung, nicht vom Abrufdatum übernehmen. |
| `titelquelle.stelle` | Stelle laut Titelquelle; den dort genannten Bezug prüfen. |

<a id="geltungsbereich-und-fassungsstand"></a>

#### Geltung, Fassung und Evaluation

| Feld | Inhalt |
| --- | --- |
| `gilt_fuer` | Pflicht: mindestens eine belegte, vorhandene `g…`-ID. Keine Stellen-IDs. |
| `gilt_nicht_fuer` | Optionale Liste belegter Ausnahmen. Jede ID muss eine echte Teilgruppe einer in `gilt_fuer` genannten Gruppe sein. |
| `fassung` | Fassungsbezeichnung; mit Datum oder Versionsangabe auf der Quelle abgleichen. |
| `unterzeichnet_am` | Unterzeichnungsdatum; nicht mit Inkrafttreten gleichsetzen. |
| `inkrafttreten` | Belegter Beginn der Geltung; Inkrafttretensklausel oder ausdrückliche Bestätigung prüfen. |
| `gueltig_bis` | Belegtes Ende der Geltung; Befristung, Ablösung oder Aufhebung direkt prüfen. |
| `geltung_bestaetigt_am` | Datum einer ausdrücklichen Bestätigung genau dieser Fassung. Der Bestätigungslink steht in `feldbelege`. |
| `heutige_geltung` | Belegter aktueller Status. Ohne Beleg weglassen; die Anzeige lautet „Nicht geprüft“. |
| `evaluationen.gegenstand` | Gegenstand der Evaluation; im Wortlaut der Evaluationsklausel prüfen. |
| `evaluationen.nach_monaten` | Zahl der Monate bis zur Evaluation; nicht ohne belegten Fristbeginn in ein Datum umrechnen. |
| `evaluationen.fristbeginn` | Belegter Auslöser bzw. Beginn der Evaluationsfrist. |
| `evaluationen.rhythmus` | Vorgesehener Wiederholungsrhythmus laut Klausel. |
| `evaluationen.fundstelle` | Öffentlicher Beleg für Planung oder Durchführung. |
| `evaluationen.durchführung` | Erfasste tatsächliche Durchführung; nicht allein aus einer Soll-Klausel ableiten. |

#### Original, Recherche und amtliche Fundstelle

| Feld | Inhalt |
| --- | --- |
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

#### Anfragen und Ergebnisse

| Feld | Inhalt |
| --- | --- |
| `anfragen.url` | Kanonische öffentliche URL der Anfrage; Identität und Empfänger prüfen. |
| `anfragen.gestellt_am` | Datum der Antragstellung; anhand der öffentlichen Chronologie prüfen. |
| `anfragen.geprueft_am` | Datum der tatsächlich erfolgten Prüfung des Anfrageverlaufs. |
| `anfragen.fundstelle` | Öffentliche Fundstelle für den erfassten Anfrageverlauf. |
| `anfragen.ziele.ziel` | Angefragtes Ziel; Hauptdokument bzw. konkrete Anlage anhand der Anfrage identifizieren. |
| `anfragen.ziele.ergebnis` | Ergebnis je Ziel; tatsächliche Antwort oder bereitgestelltes Dokument prüfen. |
| `anfragen.ziele.geprueft_am` | Datum der Prüfung dieses einzelnen Ziels. |
| `anfragen.ziele.fundstelle` | Öffentliche Nachricht oder Anlage, die das Ergebnis des Ziels belegt. |

#### Belege je Feld

| Feld | Inhalt |
| --- | --- |
| `feldbelege.felder` | Welche Werte belegt werden. Konkrete Feldpfade angeben, bei Listen ab 1, z. B. `gilt_fuer[1]`. |
| `feldbelege.fundstelle` | Öffentliche URL zur konkreten Quelle, möglichst mit Seite oder Absatz. Bei FragDenStaat die Vorschau verlinken. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Quelle (`JJJJ-MM-TT`), nicht das Datum des Dokuments. |
| `feldbelege.bemerkung` | Kurz und konkret: Wie stützt die Quelle den Wert? Beispiel: „Titel laut Deckblatt“. |

### Feldpfade: JSON-Hülle

#### Automatisch erzeugte JSON-Felder

| Feld | Inhalt |
| --- | --- |
| `schema_version` | Version des technischen JSON-Formats; gegen den Exporter prüfen. |
| `metadaten` | Generiertes Objekt; enthält die YAML-Felder der Regel. Aus Markdown-YAML erzeugte Metadaten; mit der Quelle vergleichen. |
| `text_markdown` | Generierter Text; bleibt ohne Transkription leer, soweit das betreffende Format keine redaktionellen Hinweise vorsieht. Aus Markdown übernommener Text; mit dem Bereich nach YAML vergleichen. |
| `bilder` | Generierte Liste relativer Dateipfade. Relative Bildpfade des Exports; zugehörige Dateien und Referenzen prüfen. |

<a id="gruppenregeln"></a>

### Feldpfade: Gruppenregel

Die folgenden Felder gelten nur für vorhandene Dokumente unter `Gruppenregeln/gr…`. Keine neuen `gr…`-IDs.

#### Nur für vorhandene `gr…`-Datensätze

| Feld | Inhalt |
| --- | --- |
| `dokument_id` | Vorhandene `gr…`-ID, passend zum Ordnernamen im Altbestand. |
| `titel` | Originaltitel der Gruppenregel. |
| `regeltyp` | `vereinssatzung` oder `verhaltenskodex`. Typ der Gruppenregel; Satzung und Verhaltenskodex am Original unterscheiden. |
| `gruppen_id` | Text: interne Kennung `g…`; bei Gruppenregeln Verweis auf eine vorhandene Gruppe. Interne g-Kennung der herausgebenden Gruppe; nicht als Geltungsbereich lesen. |
| `original` | Öffentliche Originalseite der Gruppenregel; konkrete Fassung prüfen. |
| `original_status` | Bei Betriebsregeln `nur_verlinkt` oder `nur_vorgang`; bei Gruppenregeln `nur_verlinkt`. Verlinkungsstatus; nicht als heutige Geltung lesen. |
| `feldbelege.felder` | Welche Werte belegt werden. Konkrete Feldpfade angeben, bei Listen ab 1, z. B. `gilt_fuer[1]`. |
| `feldbelege.fundstelle` | Öffentliche URL zur konkreten Quelle, möglichst mit Seite oder Absatz. Bei FragDenStaat die Vorschau verlinken. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Quelle (`JJJJ-MM-TT`), nicht das Datum des Dokuments. |
| `feldbelege.bemerkung` | Kurz und konkret: Wie stützt die Quelle den Wert? Beispiel: „Titel laut Deckblatt“. |

### Werte für den Gruppenregeltyp

| Gruppenregeltyp | Bedeutung |
| --- | --- |
| `vereinssatzung` | Satzung eines Vereins. |
| `verhaltenskodex` | Code of Conduct. |

<a id="stellen-und-namenslisten"></a>

## Stellen

Eine Stelle ist eine Behörde, ein Unternehmen oder eine andere eigenständige Organisation. Sie hat eine interne `bs…`-ID. Eine Wikidata-Klasse oder FragDenStaat-ID hilft beim Abgleich, ersetzt aber keinen Geltungsnachweis.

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
| `tarif_gewerkschaften.quelle` | Öffentlicher Beleg für die Gewerkschaft und ihren Bereich. |
| `tarif_gewerkschaften.stand` | Datum/Stand der Zuordnung, sofern aus der Quelle nachvollziehbar. |

#### Transparenzvorschriften

| Feld | Inhalt |
| --- | --- |
| `transparenzvorschriften.quelle` | FragDenStaat-Profil, von dem die Transparenzzuordnung stammt. |
| `transparenzvorschriften.abgerufen_am` | Tatsächliches Abrufdatum der Transparenzdaten. |
| `transparenzvorschriften.vorschriften.fragdenstaat_gesetz_id` | ID der konkreten Vorschrift im FragDenStaat-Profil. |
| `transparenzvorschriften.vorschriften.tag` | Bezeichnung des Gesetzestags bei FragDenStaat. |
| `transparenzvorschriften.vorschriften.art` | Kategorie der Vorschrift; nicht aus der Zuständigkeit ableiten. |
| `transparenzvorschriften.vorschriften.quelle` | Link zur konkreten FragDenStaat-Gesetzesseite. |

#### Regeltypen der Stelle

| Feld | Inhalt |
| --- | --- |
| `hat_regeltypen.regeltyp` | Regeltyp der Stelle; Existenz oder nachvollziehbaren Hinweis prüfen. |
| `hat_regeltypen.regeltyp_sicherheit` | `sicher` oder `unsicher`; `sicher` nur mit öffentlicher Beleg-URL. Sicherheit dieses Regeltyps; sicher nur mit eindeutiger Quelle. |
| `hat_regeltypen.quelle` | Quelle für den Regeltyp bei genau dieser Stelle. |
| `hat_regeltypen.bemerkung` | Erläuterung zur Einordnung oder verbleibenden Unsicherheit. |

#### Namenslisten und Nachweise

| Feld | Inhalt |
| --- | --- |
| `namenslisten.*.regeltypen` | Mindestens ein Regeltyp pro Bündel. Jeder Regeltyp darf höchstens in einem Bündel stehen. |
| `namenslisten.*.anfrage_url` | Aktuell geführte öffentliche Anfrage für das Bündel. |
| `namenslisten.*.alte_anfragen` | Frühere öffentliche Anfragelinks als Liste, ohne Datum und ohne Duplikate. |
| `namenslisten.*.nachweise.*.alle_titel_bekannt` | `true`: alle Titel belegt; `false`: nachweislich unvollständig; `null`: unbekannt. Gilt nur für diesen Typ im Bündel. |
| `namenslisten.*.nachweise.*.bekannt_seit` | Datum der belegten Auskunft oder Veröffentlichung für diesen Typ. |
| `namenslisten.*.nachweise.*.quelle` | Öffentliche Fundstelle des typbezogenen Nachweises. |
| `namenslisten.*.nachweise.*.bemerkung` | Erläuterung zu Umfang, Ausnahmen oder offenen Teilen des Nachweises. |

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

### Namenslisten bündeln

Standardbündel: Dienst-, Rahmendienst- und Einzelrahmendienstvereinbarungen; Betriebs-, Gesamtbetriebs- und Konzernbetriebsvereinbarungen; Dienstanweisungen und Organisationsverfügungen. Andere erfasste Typen behalten eigene Listen. `nachweise: {}` bedeutet, dass die Typen noch nicht einzeln bestätigt sind. Nur Nachweise für **alle** Typen machen ein Bündel vollständig. Eine Anfrage, eine Ablehnung oder eine Gebührenforderung belegt keine Vollständigkeit. Es werden hier keine einzelnen Dokumenttitel gespeichert.

### Reaktionen auf FragDenStaat-Anfragen

Nur öffentliche Reaktionen zur kanonischen Anfrage-URL erfassen. Keine persönlichen Kontaktdaten oder privaten Notizen. Im Markdown sind die Tags sichtbar, auf der öffentlichen Website nicht.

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

## Gruppen

Eine Gruppe ist ein wiederverwendbarer Personenkreis oder eine Einheit. Sie hat eine `g…`-ID. Beispiel: **Beschäftigte** ist der Name der Gruppe, **BMW AG** ihre Stelle. **Auszubildende** kann eine Teilgruppe der Beschäftigten sein. Nur die jeweilige Regel entscheidet, ob die Teilgruppe eingeschlossen oder ausdrücklich ausgenommen ist.

`art` ist hier die Rolle der Gruppe: `arbeitgeber`, `gewerkschaftsgliederung`, `geltungsgruppe`, `organisationseinheit`, `personalvertretung` oder `gemeinschaft`. Eine Gruppe kann mehrere belegte Stellen haben. Eine Teilgruppe ohne eigene Stellenliste übernimmt nur eine eindeutig zuordenbare einzelne Stelle der Obergruppe. Bei mehreren möglichen Stellen braucht sie eine eigene belegte Zuordnung. Verhandlungspartner und Zielgruppe getrennt erfassen.

### Feldpfade: Gruppe

#### Name und Art

| Feld | Inhalt |
| --- | --- |
| `gruppen_id` | Dauerhafte interne `g…`-ID. Entspricht dem Dateinamen und bleibt bei Umbenennung gleich. |
| `name` | Belegter Gruppenname; bei Geltungsgruppen den erfassten Personenkreis nicht ausweiten. |
| `art` | Gruppenart. Die möglichen Werte stehen oberhalb dieser Tabelle. |
| `quellen` | Liste öffentlicher URLs. Öffentliche Quellen für Gruppe und Rolle. |

#### Stellen und Obergruppe

| Feld | Inhalt |
| --- | --- |
| `stellen_ids` | Liste eindeutiger vorhandener `bs…`-IDs. Jede direkte Gruppen-Stellen-Zuordnung einzeln belegen. |
| `teilgruppe_von` | Optionale `g…`-ID genau einer belegten Obergruppe. Die Kette darf weder auf sich selbst zurückführen noch einen Kreis bilden. |

#### Belege je Feld

| Feld | Inhalt |
| --- | --- |
| `feldbelege.felder` | Welche Werte belegt werden. Konkrete Feldpfade angeben, bei Listen ab 1, z. B. `gilt_fuer[1]`. |
| `feldbelege.fundstelle` | Öffentliche URL zur konkreten Quelle, möglichst mit Seite oder Absatz. Bei FragDenStaat die Vorschau verlinken. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Quelle (`JJJJ-MM-TT`), nicht das Datum des Dokuments. |
| `feldbelege.bemerkung` | Kurz und konkret: Wie stützt die Quelle den Wert? Beispiel: „Titel laut Deckblatt“. |
