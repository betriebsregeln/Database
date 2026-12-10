# Datenbank prüfen

Diese Anleitung ergänzt [DATENFELDER.md](DATENFELDER.md). Deren Erlaubnisliste bleibt die maßgebliche technische Referenz.

## So gehst du vor

1. Einen Stand wählen und dessen Commit-SHA notieren. Über `br…`, `bs…`, `g…` oder `gr…` die passende Markdown-Datei finden. YAML und Text in Markdown sind die Quelle im Repo; Regel-JSON ist daraus erzeugt.
2. Struktur prüfen: eindeutige ID, passender Datei- oder Ordnername, gültige Verweise und dokumentierte Feldpfade. Bei alten Datensätzen können Felder oder Belege fehlen, auch wenn ein PR-Check grün ist.
3. Inhalt prüfen: Für jeden gesetzten inhaltlichen Wert den konkreten `feldbelege`-Eintrag (Fundstelle und Abrufdatum) oder vorhandenen Fachbeleg nachschlagen. Quelle tatsächlich öffnen und Identität, konkrete Fassung und Aussage prüfen. Ein erreichbarer Link allein zählt nicht als Beleg. Für technische und erzeugte Werte stattdessen Dateipfad, Index oder Export vergleichen.
4. Je Feld `bestätigt`, `abweichend`, `nicht belegt`, `Quelle nicht erreichbar` oder `nicht anwendbar` festhalten. Fehlt bei Altwerten nur das Abrufdatum, nicht rückdatieren. Ein fehlender optionaler Wert ist keine Negativaussage. Nicht jede Zeile im Bestand ist damit bereits geprüft.
5. Korrektur als `[Datenvorschlag]` einreichen: ID, Feldpfad, aktueller und vorgeschlagener Wert, Begründung und öffentliche Fundstelle. Keine privaten Daten übernehmen. Änderungen erst nach redaktioneller Freigabe.

**Beispiel:** `bereitgestellt_von` anhand des Absenders prüfen. Für `gilt_fuer[1].stellen_id` dagegen den Wortlaut des Geltungsbereichs dieser Fassung öffnen. Derselbe Link kann beide Felder belegen, aber nur, wenn beide Aussagen daraus hervorgehen.

## Betriebsregel

| Feldpfad | Was bedeutet er und wie wird er geprüft? |
| --- | --- |
| `feldbelege.felder` | Betroffene konkrete YAML-Pfade; jeder Pfad muss auf den belegten Wert zeigen. |
| `feldbelege.fundstelle` | Öffentlicher Link zur genauen Fundstelle, möglichst mit Seite oder Nachricht. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Fundstelle, nicht Datum ihrer Veröffentlichung. |
| `dokument_id` | Interne br-Kennung; mit Ordnernamen und repo-weitem Index abgleichen. |
| `titel` | Wortlaut des Titels; am Dokumentkopf oder an der konkreten Namensliste prüfen. |
| `sprache` | Sprachcode; aus der Sprache des Dokuments, nicht aus der Website-Sprache bestimmen. |
| `art` | Erzeugte Ablagekategorie; Zuordnung des Regeltyps und Verzeichnis prüfen. |
| `website_dokument_id` | Historische Webseiten-ID; gegen die frühere Seite oder den Importbeleg prüfen. |
| `regeltyp` | Konkrete Dokumentart; Selbstbezeichnung im Original oder amtliche Auskunft prüfen. |
| `regeltyp_sicherheit` | Sicherheit der Typzuordnung; sicher nur bei eindeutigem Beleg. |
| `regeltyp_beleg.quelle` | Öffentlichen Nachweis für die Dokumentart öffnen und konkrete Fassung abgleichen. |
| `regeltyp_beleg.art` | Art des Typbelegs; etwa Originaldokument von einer Auskunft unterscheiden. |
| `regeltyp_beleg.rechtsgrundlage` | Genannte Rechtsgrundlage; die einschlägige, ggf. historische Fassung prüfen. |
| `bereitgestellt_von` | Interne ID der bereitstellenden Stelle; Absender bzw. Veröffentlichende prüfen, keine Geltung ableiten. |
| `titelquelle.url` | Öffentliche Fundstelle zum Titel; exakten Eintrag suchen. |
| `titelquelle.art` | Gattung der Titelquelle; Art der geöffneten Quelle überprüfen. |
| `titelquelle.bezeichnung` | Bezeichnung der Titelquelle; am Kopf oder an der Überschrift prüfen. |
| `titelquelle.fragdenstaat_id` | FragDenStaat-ID im Kontext der Titelquelle; mit dem referenzierten Profil abgleichen. |
| `titelquelle.fundstelle` | Genauere Fundstelle innerhalb der Titelquelle; etwa Nachricht, Seite oder Abschnitt. |
| `titelquelle.listenposition` | Position des Eintrags; die Nummer in der ursprünglichen Namensliste prüfen. |
| `titelquelle.stand` | Stand der Titelquelle; aus der Liste oder Veröffentlichung, nicht vom Abrufdatum übernehmen. |
| `titelquelle.stelle` | Stelle laut Titelquelle; den dort genannten Bezug prüfen. |
| `gilt_fuer.stellen_id` | Interne ID der betroffenen Stelle; Geltungswortlaut und Identität gemeinsam prüfen. |
| `gilt_fuer.begruendung` | Begründung des belegten Umfangs; Bedingungen und Ausnahmen erhalten. |
| `gilt_fuer.fundstelle` | Erster verpflichtender Link zum Geltungsbeleg; nicht bloß zur Bereitstellung. |
| `gilt_fuer.weitere_fundstellen` | Weitere Geltungsbelege; anzeigen, welche Teilbehauptung jede Quelle stützt. |
| `haupttext_status` | Verfügbarkeit des Haupttexts; Titel, Original, Teil- und Volltranskription auseinanderhalten. |
| `original` | Öffentliches Original; konkrete Fassung öffnen, bei FragDenStaat Vorschau statt Download. |
| `original_status` | Status des Originallinks; konkrete Fassung und bloßen Vorgang unterscheiden. |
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
| `anlagen.nummer` | Anlagennummer als Zeichenkette; mit Originalverzeichnis oder Anlagenkopf abgleichen. |
| `anlagen.name` | Name der Anlage; Überschrift der konkreten Anlage prüfen. |
| `anlagen.status` | Verfügbarkeit der einzelnen Anlage; getrennt vom Haupttext prüfen. |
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

## Stelle

| Feldpfad | Was bedeutet er und wie wird er geprüft? |
| --- | --- |
| `feldbelege.felder` | Betroffene konkrete YAML-Pfade; jeder Pfad muss auf den belegten Wert zeigen. |
| `feldbelege.fundstelle` | Öffentlicher Link zur genauen Fundstelle, möglichst mit Seite oder Nachricht. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Fundstelle, nicht Datum ihrer Veröffentlichung. |
| `stellen_id` | Interne bs-Kennung; zum Dateinamen und Stellendatensatz abgleichen. |
| `name` | Name der Stelle; offizielles Profil und gegebenenfalls Namensänderung prüfen. |
| `zustaendigkeit` | Zuständigkeit laut Behördenverzeichnis; nicht aus dem Namen oder Sitz ableiten. |
| `fragdenstaat_id` | Numerische FragDenStaat-ID; Profil öffnen und Identität prüfen. |
| `wikidata_id` | Wikidata-Q-ID; Organisation statt gleichnamigem Ort, Gebäude oder Vorgänger prüfen. |
| `wikidata_kandidaten` | Mögliche Wikidata-Zuordnungen; nicht als bestätigt behandeln. |
| `ist_eine` | Direkte Wikidata-P31-Werte; am verknüpften Item prüfen, keine Oberklassen ergänzen. |
| `zuordnung` | Ergebnis des Identitätsabgleichs; anhand der übereinstimmenden Merkmale nachvollziehen. |
| `zuletzt_abgeglichen` | Datum des dokumentierten Abgleichs; kein Datum einer Namensänderung. |
| `kontakt_url` | Offizielle Kontakt- oder Tarifauskunftsseite; Zuordnung zur Stelle verifizieren. |
| `tarif_gewerkschaften.stellen_id` | Interne bs-Kennung der belegten gewerkschaftlichen Anlaufstelle. |
| `tarif_gewerkschaften.bereich` | Belegter Zuständigkeitsbereich der Gewerkschaft; keine Mitgliedschaft ableiten. |
| `tarif_gewerkschaften.quelle` | Öffentlicher Beleg für die Gewerkschaft und ihren Bereich. |
| `tarif_gewerkschaften.stand` | Datum/Stand der Zuordnung, sofern aus der Quelle nachvollziehbar. |
| `hat_regeltypen.regeltyp` | Regeltyp der Stelle; Existenz oder nachvollziehbaren Hinweis prüfen. |
| `hat_regeltypen.regeltyp_sicherheit` | Sicherheit dieses Regeltyps; sicher nur mit eindeutiger Quelle. |
| `hat_regeltypen.quelle` | Quelle für den Regeltyp bei genau dieser Stelle. |
| `hat_regeltypen.bemerkung` | Erläuterung zur Einordnung oder verbleibenden Unsicherheit. |
| `namenslisten.*.regeltypen` | Regeltypen des Bündels; prüfen, was die Liste abdeckt oder anfragt. |
| `namenslisten.*.anfrage_url` | Aktuell geführte öffentliche Anfrage für das Bündel. |
| `namenslisten.*.alte_anfragen` | Frühere öffentliche Anfragelinks als Liste ohne Datum; keine Duplikate. |
| `namenslisten.*.nachweise.*.alle_titel_bekannt` | Vollständigkeit je Typ; nur true, wenn die Auskunft wirklich alle Titel abdeckt. |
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

## Gruppe

| Feldpfad | Was bedeutet er und wie wird er geprüft? |
| --- | --- |
| `feldbelege.felder` | Betroffene konkrete YAML-Pfade; jeder Pfad muss auf den belegten Wert zeigen. |
| `feldbelege.fundstelle` | Öffentlicher Link zur genauen Fundstelle, möglichst mit Seite oder Nachricht. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Fundstelle, nicht Datum ihrer Veröffentlichung. |
| `gruppen_id` | Interne g-Kennung; mit Dateinamen abgleichen. |
| `name` | Belegter Gruppenname; bei Geltungsgruppen den erfassten Personenkreis nicht ausweiten. |
| `art` | Gruppenart; mit Rolle oder Funktion im Beleg abgleichen. |
| `quellen` | Öffentliche Quellen für Gruppe und Rolle. |
| `uebergeordnet_stellen_id` | Belegte Zugehörigkeit zu einer vorhandenen Stelle; keine Geltung ableiten. |

## Gruppenregel

| Feldpfad | Was bedeutet er und wie wird er geprüft? |
| --- | --- |
| `dokument_id` | Interne gr-Kennung; mit Verzeichnis und Eindeutigkeit abgleichen. |
| `titel` | Originaltitel der Gruppenregel. |
| `regeltyp` | Typ der Gruppenregel; Satzung und Verhaltenskodex am Original unterscheiden. |
| `gruppen_id` | Interne g-Kennung der herausgebenden Gruppe; nicht als Geltungsbereich lesen. |
| `original` | Öffentliche Originalseite der Gruppenregel; konkrete Fassung prüfen. |
| `original_status` | Verlinkungsstatus; nicht als heutige Geltung lesen. |
| `feldbelege.felder` | Betroffene konkrete YAML-Pfade; jeder Pfad muss auf den belegten Wert zeigen. |
| `feldbelege.fundstelle` | Öffentlicher Link zur genauen Fundstelle, möglichst mit Seite oder Nachricht. |
| `feldbelege.abrufdatum` | Tatsächlicher Abruf der Fundstelle, nicht Datum ihrer Veröffentlichung. |

## JSON-Hülle

| Feldpfad | Was bedeutet er und wie wird er geprüft? |
| --- | --- |
| `schema_version` | Version des technischen JSON-Formats; gegen den Exporter prüfen. |
| `metadaten` | Aus Markdown-YAML erzeugte Metadaten; mit der Quelle vergleichen. |
| `text_markdown` | Aus Markdown übernommener Text; mit dem Bereich nach YAML vergleichen. |
| `bilder` | Relative Bildpfade des Exports; zugehörige Dateien und Referenzen prüfen. |
