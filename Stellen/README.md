# Stellen

Die [Datenfelder](../DATENFELDER.md#stellen-und-namenslisten) definieren die Feldinhalte und Regeltypen.

Eine Markdown-Datei pro Stelle, mit maschinenlesbaren YAML-Metadaten. Die **42.247** Stellen aus dem bisherigen Verzeichnis sind nach interner Stellen-ID abgelegt. Beispiel: [bs1](00001-00400/bs1.md).

## IDs und Ablage

- `stellen_id` ist die dauerhafte Projekt-ID (`bs1`, `bs2`, …). Für den Erstimport wurden die Stellen nach FragDenStaat-ID sortiert und durchnummeriert.
- Neue Stellen bekommen die nächste freie ID. Bestehende IDs nicht umnummerieren oder wiederverwenden.
- Die Unterordner fassen jeweils 400 fortlaufende IDs zusammen, damit die Dateien auf GitHub erreichbar bleiben. `bs401.md` liegt beispielsweise in `00401-00800/`.
- `fragdenstaat_id` ist die ID bei FragDenStaat und bleibt separat. Das Profil öffnet sich unter `https://fragdenstaat.de/behoerde/<fragdenstaat_id>/`. Ohne belegtes Profil bleibt das Feld bei Wikidata-Unternehmen weg; daraus entsteht kein Anfrage-Link. Siehe [Unternehmensimport](https://github.com/betriebsregeln/Database/blob/57ebf4406f87a8de1c2478b53446dc4825ead2b6/Importe/Wikidata-Unternehmen/README.md).

## Wikidata-Abgleich

- `wikidata_id` enthält die eindeutige Wikidata-Q-ID oder `null`.
- `zuordnung` unterscheidet `zugeordnet`, `kein_p6744_treffer` und `mehrdeutig`. Bei mehrdeutigen Treffern stehen die Q-IDs unter `wikidata_kandidaten`.
- `zuletzt_abgeglichen` ist das Datum des automatischen Abgleichs mit Wikidata, keine manuelle Prüfung jeder Stelle.

Vollständiger [FragDenStaat-Abruf](https://fragdenstaat.de/api/v1/publicbody/) am 7. Dezember 2026. Abgleich mit [Wikidata P6744](https://www.wikidata.org/wiki/Property:P6744) am 8. Dezember 2026: 3.405 eindeutige Treffer, 38.840 ohne direkten Treffer, zwei mehrdeutig.

## Namenslisten

Unter `namenslisten` gibt es getrennte Einträge für Dienstvorschriften, Dienstanweisungen, Dienstvereinbarungen und Betriebsvereinbarungen. Weitere Dokumentarten können dieselben Felder verwenden:

- `alle_titel_bekannt`: `true` für eine belegte vollständige Liste zum angegebenen Stand und Umfang, `false` für eine nachweislich unvollständige Liste, `null` für unbekannt. Ein fehlender Abschnitt bedeutet ebenfalls unbekannt.
- `bekannt_seit`: Datum der Auskunft bzw. der dokumentierten Veröffentlichung, nicht das Inkrafttreten.
- `quelle`: Link zur Auskunft oder Liste.
- `bemerkung`: Umfang, Begründung und Einschränkungen. Einzelne Titel bleiben außerhalb der Stellendatei.

## Regeltypen in der Anzeige

Bei **neuen oder bearbeiteten Stellen** verlangt der PR-Check mindestens einen Eintrag in `hat_regeltypen`. Nicht bearbeitete Stellen bleiben unverändert. Fehlt für einen erfassten Typ eine Namensliste, legt die Action sie im PR mit unbekanntem Status an. Wird ein bestehender Regeltyp oder seine zugehörige Namensliste entfernt, entfernt die Action das passende Gegenstück. Nicht zugeordnete alte Namenslisten bleiben erhalten; der letzte Typ darf nicht ersatzlos wegfallen.

`hat_regeltypen` erfasst Typen, die sich für eine Stelle aus einer Quelle ergeben, auch wenn noch keine einzelne Regel zugeordnet ist. Die Einstufung kann `unsicher` sein. Das Frontend kann diese Typen mit den belegten Typen aus `gilt_fuer` zusammenführen, ohne sie doppelt anzuzeigen. Der Geltungsbereich einzelner Regeln und die Angaben unter `namenslisten` bleiben getrennt. Siehe [Test bei der Hamburger Wissenschaftsbehörde](02001-02400/bs2137.md).
