# Betriebsregeln importieren

Dieser Leitfaden beschreibt das Format im Repository. Die Website importiert daraus noch nicht automatisch.

## Quellen prüfen

Suche zuerst auf offiziellen Seiten und bei FragDenStaat nach dem Volltext und bereits gestellten Anfragen. Prüfe, ob Quelle, Stelle und Fassung zusammenpassen.

## Ablage

- **Ein Ordner pro Regel:** `Vereinbarungen/r1/` oder `Weisungen/<dokument_id>/`. Die `dokument_id` entspricht dem Ordnernamen, ist repo-weit eindeutig und bleibt gleich, wenn ein Volltext oder eine neue Fassung hinzukommt. Gesetze und Verordnungen von gesetze-im-internet.de sind Rechtsgrundlagen, keine Weisungen.
- **Zwei Dateien:** In `dokument.md` steht oben YAML zwischen zwei Zeilen mit `---`. Bei neuen Regeln reicht diese Datei für den Pull Request. Die Action erzeugt oder aktualisiert bei einer Änderung im Pull Request `dokument.json` daraus: `schema_version`, `metadaten` (das YAML), `text_markdown` (der Text unter dem YAML) und `bilder` (Liste relativer Bildpfade). Nur Markdown bearbeiten; die JSON ist abgeleitet. Bereits erfasste Zusatzdaten werden erhalten. Widersprechen sich die Ausgangsdateien, stoppt die Action, statt Daten aus dem Altbestand zu überschreiben.
- **Anlagen im Text:** Nach dem Haupttext in Originalreihenfolge, jeweils etwa als `## Anlage 2`. Vordrucke nur mit ihrem Namen direkt zur öffentlichen Quelle verlinken. Leseanlagen und Glossar wortgetreu im selben Markdown und JSON übernehmen und die Fundstelle direkt verlinken. Gehört eine Anlage zum selben PDF, deren Seite verlinken. [Beispiel mit Anlagen: r2](Vereinbarungen/r2/dokument.md).
- **Text und Bilder:** Wortlaut, Überschriften, Nummerierung und Reihenfolge erhalten; Inhaltsverzeichnisse auslassen, auch bei Anlagen. GitHub erzeugt die Gliederung aus den Überschriften. Logos und Unterschriften nicht transkribieren oder als einzelne Bilder ablegen. Freigegebene Abbildungen mit Beleg und Alternativtext relativ aus `bilder/` verlinken. Keine Daten unter Schwärzungen oder privaten Sicherungen übernehmen. Bei sichtbaren Unterschriften im Original einen Markdown-Hinweis beim Quellenlink setzen: amtliche Quelle `[!NOTE]`, FragDenStaat `[!WARNING]`. Bei FragDenStaat zuerst eine öffentlich geschwärzte Fassung suchen. Der Hinweis gehört nicht zum Originalwortlaut.

### Datenfelder zum Nachschlagen

Die [Datenfelder](DATENFELDER.md) erklären die Ablagekategorie, den konkreten Regeltyp und die übrigen Felder.

Bestand nur prüfen: `python skripte/datenfelder_bestand.py --csv /tmp/datenfelder.csv`.
Der Bericht enthält auch unveränderte Altfelder. Exitcode 1 bedeutet Befunde;
die Prüfung ändert keine Datensätze.

## Vor dem Import prüfen

- ID, YAML und JSON stimmen überein; alle relativen Pfade und Quellenlinks funktionieren.
- Titel ohne Volltext zählen nicht als öffentlich lesbare Betriebsregeln oder Transkriptionen. Haupttext- und Anlagenstatus getrennt auswerten.

Wenn ein Commit die Geltung ändert, bei eindeutig zuordenbaren Stellen nach Möglichkeit die betroffenen Stellendateien auf GitHub verlinken. Diese Links helfen bei der Prüfung, ersetzen aber keine Quellen im Datensatz.

## Positivliste bei Stellen umbenennen

Sobald Redaktion und Website `hat_regeltypen` lesen können, führe die Umstellung
auf einem eigenen Branch mit sauberem `Stellen/`-Ordner aus:

```sh
python3 skripte/stellen_regeltypen_migrieren.py
python3 skripte/stellen_regeltypen_migrieren.py --schreiben
git diff -- Stellen
```

Der erste Aufruf zeigt nur die betroffenen Dateien. Das Skript benennt ausschließlich
den obersten YAML-Schlüssel `regeltypen` in `hat_regeltypen` um. Belege, Namenslisten,
Weitergeltung und der Markdown-Text bleiben unverändert. Bestehende
Auswahlpfade und `hat_regeltypen_nicht` fasst es nicht an. Stehen beide Schlüssel
oder derselbe Schlüssel mehrfach in einer Datei, bricht die Vorprüfung ab.
Aus der Migration entsteht ein separater Daten-PR; nicht direkt auf `main` schreiben.

## Bestehende Regeln auf Beleglisten umstellen

`python3 skripte/regeln_migrieren.py` prüft alle versionierten Regeln ohne Schreibzugriff auf die Daten. Einzelne Regeln lassen sich mit `python3 skripte/regeln_migrieren.py r1 r2` auswählen. Mit `--schreiben` werden nur die geprüften YAML-Köpfe in `dokument.md` ersetzt. Der Markdown-Text bleibt erhalten. Das Skript benötigt Python und PyYAML.

Der Lauf nennt offene Fälle mit Pfad und Grund. Exitcode 1 bedeutet, dass mindestens eine Regel offen bleibt. Andere Regeln können dann schon geschrieben sein. Exitcode 2 meldet einen Aufruffehler. Lokale Änderungen an einer zu migrierenden Regel, nicht zugelassene Quelldomains, gemischte Belegformen oder unklare Geltungsangaben verhindern die Umstellung dieser Datei.

Einzelbelege werden zu Listen. Fehlende Abrufdaten, Belegarten und Bestätigungsdaten werden nicht ergänzt. Belegte Volltexte und Anlagen erhalten fortlaufende Dokument-IDs innerhalb der Regel. Der transkribierte Text bleibt im Markdown. Statusangaben ohne Quelle und lokale PDF-Verweise bleiben in den bisherigen Feldern erhalten. Bei einer unvollständig belegten Anlagenliste bleibt die ganze Liste in ihrer ursprünglichen Reihenfolge unter `anlagen`.

Vor dem Commit mit `git diff` und `python3 skripte/neue_regeln.py --basis HEAD` prüfen. Die zugehörigen JSON-Dateien erzeugt die bestehende PR-Prüfung. Das Migrationsskript erstellt keinen Commit.

### Zulässige Webseiten für Beleglisten und Dokumentenlinks

Die Prüfung kombiniert die Extraliste `quellendomains` in `PRUEFSCHEMA-V2.json` mit den Websites aus `fragdenstaat.url` der gespeicherten Stellenprofile mit FragDenStaat-ID. Der PR-Check liest beide aus dem Basiscommit. Das Migrationsskript liest die Stellen aus dem lokalen Git-Stand `HEAD` und die Extraliste aus der lokalen Schemadatei. Neue FragDenStaat-Websites werden nach Übernahme der aktualisierten Stellenprofile automatisch berücksichtigt.

Pro Eintrag gilt der genaue Hostname für alle Pfade und beliebig tiefe Subdomains. Bei `amt.example.org` ist etwa `archiv.alt.amt.example.org` zugelassen. Für `example.org` und `stadt.example.org` braucht es eine eigene Freigabe. Bei beiden Listen wird ein führendes `www.` für den Vergleich ignoriert. So erlaubt `www.uni-hamburg.de` auch `uni-hamburg.de` und `www.tvpr.uni-hamburg.de`. Die gespeicherten URLs bleiben unverändert. Die Sperren für FragDenStaat-Direktdownloads und die Prüfung auf Tracking-Parameter gelten weiter.

### Behördentyp aus FragDenStaat

`python skripte/fragdenstaat_typen.py profile/*.json` prüft lokal gespeicherte Einzelprofile oder Ergebnisseiten der [Behörden-API](https://fragdenstaat.de/api/v1/publicbody/). Nur die Behörden-ID verbindet ein Profil mit einer Stelle. Fehlende Typen in der Quelle bleiben offen. Konflikte stoppen den Lauf vor dem Schreiben. Mit `--schreiben` werden die Vorschläge im Arbeitsbaum ergänzt. Abrufstand und Profilquelle für die Prüfung im Daten-PR dokumentieren. Eine Weitergeltung braucht einen eigenen Nachweis.
