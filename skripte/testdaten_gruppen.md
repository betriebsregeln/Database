# Historisches Gruppenmodell für Tests (Stand 04f6a1fca)

### Werte für den Regeltyp

| `art` | Zulässige Werte für `regeltyp` (wenn belegt) |
| --- | --- |
| `vereinbarung` | `dienstvereinbarung`, `rahmendienstvereinbarung`, `einzelrahmendienstvereinbarung`, `betriebsvereinbarung`, `gesamtbetriebsvereinbarung`, `konzernbetriebsvereinbarung`, `integrationsvereinbarung`, `inklusionsvereinbarung`, `hamburger_regelung_paragraf_93`, `satzung`, `verhaltenskodex`, `leitbild` |
| `weisung` | `dienstanweisung`, `geschaeftsanweisung`, `dienstvorschrift`, `organisationsverfuegung`, `richtlinie`, `erlass`, `leitlinie`, `verwaltungsvorschrift`, `hausordnung`, `schulordnung` |

### Feldpfade: Betriebsregel

| Pfad | Testfeld |
| --- | --- |
| `dokument_id` | |
| `titel` | |
| `sprache` | |
| `art` | |
| `regeltyp` | |
| `regeltyp_sicherheit` | |
| `bereitgestellt_von` | |
| `gruppen_id` | |
| `gilt_fuer` | |
| `gilt_nicht_fuer` | |
| `fassung` | |
| `unterzeichnet_am` | |
| `inkrafttreten` | |
| `gueltig_bis` | |
| `geltung_bestaetigt_am` | |
| `heutige_geltung` | |
| `rechtsgrundlage` | |
| `evaluationen.gegenstand` | |
| `evaluationen.nach_monaten` | |
| `evaluationen.fristbeginn` | |
| `evaluationen.rhythmus` | |
| `evaluationen.durchführung` | |
| `original` | |
| `original_status` | |
| `freigabequelle` | |
| `online_recherche_am` | |
| `quellenkandidaten.titel` | |
| `quellenkandidaten.url` | |
| `hinweis_zur_quelle` | |
| `quellenmetadaten.portal` | |
| `quellenmetadaten.externe_dokument_id` | |
| `quellenmetadaten.normgeber` | |
| `quellenmetadaten.aktenzeichen` | |
| `quellenmetadaten.fundstelle` | |
| `quellenmetadaten.fassung_vom` | |
| `quellenmetadaten.fassung_gueltig_ab` | |
| `quellenmetadaten.fassung_gueltig_bis` | |
| `haupttext_status` | |
| `transkription.zuletzt_geprueft_am` | |
| `transkription.hinweis` | |
| `transkription.redaktionelle_hinweise` | |
| `themen` | |
| `anlagen.nummer` | |
| `anlagen.name` | |
| `anlagen.status` | |
| `anlagen.quelle` | |
| `anlagen.art` | |
| `bestandteile.titel` | |
| `bestandteile.quelle` | |
| `bestandteile.listenposition` | |
| `begleitmaterial.titel` | |
| `begleitmaterial.art` | |
| `begleitmaterial.status` | |
| `anfragen.url` | |
| `anfragen.gestellt_am` | |
| `anfragen.geprueft_am` | |
| `anfragen.ziele.ziel` | |
| `anfragen.ziele.ergebnis` | |
| `anfragen.ziele.geprueft_am` | |
| `feldbelege.felder` | |
| `feldbelege.fundstelle` | |
| `feldbelege.abrufdatum` | |
| `feldbelege.bemerkung` | |

### Feldpfade: JSON-Hülle

| Pfad | Testfeld |
| --- | --- |
| `schema_version` | |
| `metadaten` | |
| `text_markdown` | |
| `bilder` | |

### Feldpfade: Gruppenregel

| Pfad | Testfeld |
| --- | --- |
| `dokument_id` | |
| `titel` | |
| `regeltyp` | |
| `gruppen_id` | |
| `original` | |
| `original_status` | |
| `feldbelege.felder` | |
| `feldbelege.fundstelle` | |
| `feldbelege.abrufdatum` | |
| `feldbelege.bemerkung` | |

### Werte für den Gruppenregeltyp

| Gruppenregeltyp | Bedeutung |
| --- | --- |
| `vereinssatzung` | Satzung eines Vereins. |
| `verhaltenskodex` | Code of Conduct. |

### Feldpfade: Stelle

| Pfad | Testfeld |
| --- | --- |
| `stellen_id` | |
| `name` | |
| `zustaendigkeit` | |
| `fragdenstaat_id` | |
| `wikidata_id` | |
| `wikidata_kandidaten` | |
| `ist_eine` | |
| `zuordnung` | |
| `zuletzt_abgeglichen` | |
| `kontakt_url` | |
| `tarif_gewerkschaften.stellen_id` | |
| `tarif_gewerkschaften.bereich` | |
| `tarif_gewerkschaften.stand` | |
| `transparenzvorschriften.vorschriften.fragdenstaat_gesetz_id` | |
| `transparenzvorschriften.vorschriften.tag` | |
| `transparenzvorschriften.vorschriften.art` | |
| `transparenzvorschriften.vorschriften.quelle` | |
| `hat_regeltypen.regeltyp` | |
| `hat_regeltypen.regeltyp_sicherheit` | |
| `namenslisten.*.regeltypen` | |
| `namenslisten.*.anfrage_url` | |
| `namenslisten.*.alte_anfragen` | |
| `namenslisten.*.nachweise.*.alle_titel_bekannt` | |
| `namenslisten.*.nachweise.*.bekannt_seit` | |
| `anfrage_reaktionen.anfrage_url` | |
| `anfrage_reaktionen.reaktionen` | |
| `feldbelege.felder` | |
| `feldbelege.fundstelle` | |
| `feldbelege.abrufdatum` | |
| `feldbelege.bemerkung` | |

### Feldpfade: Gruppe

| Pfad | Testfeld |
| --- | --- |
| `gruppen_id` | |
| `name` | |
| `art` | |
| `stellen_ids` | |
| `teilgruppe_von` | |
| `feldbelege.felder` | |
| `feldbelege.fundstelle` | |
| `feldbelege.abrufdatum` | |
| `feldbelege.bemerkung` | |
