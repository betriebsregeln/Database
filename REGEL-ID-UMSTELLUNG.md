# Regel-IDs von br… auf r… umstellen

Ziel: `br123` wird `r123`, die Nummer und die Kategorie bleiben gleich. `bs…`, `g…`, `gr…` sowie externe FragDenStaat-, Wikidata- und Website-IDs bleiben unverändert.

## 1. Nur r für neue Regeln

Neue Regeln müssen `r…` heißen. Der alte Präfix wird vorübergehend nur gelesen, um vorhandene Datensätze zu migrieren. `br123` und `r123` dürfen nicht gleichzeitig existieren; es gibt keine gespeicherten Alias-Regeln. Der Prüfplan schreibt nichts:

```sh
python3 skripte/regel_ids_migrationsplan.py
```

In einer isolierten lokalen Kopie: `python3 skripte/regel_ids_migrieren.py --schreiben`. Der Befehl überprüft vorab alle Zielpfade und ändert die ID im Ordner, Markdown-YAML und JSON, ohne Text oder andere Metadaten zu verändern. `--nur-r` lehnt jeden übrig gebliebenen Altordner ab. Der Ablauf wurde auf allen 1.767 Regeln einer Kopie getestet. Nach Freigabe des Werkzeug-PRs führt der vertrauenswürdige Check die Migration aus der Basis erneut in einer temporären Kopie aus. Nur wenn der gesamte PR-Baum damit übereinstimmt, gilt der Wechsel als reine Umbenennung. Fachliche Änderungen gehören in eigene PRs.

## 2. Umstellung vorbereiten und prüfen

- Betriebsregeln 3.0 und Redaktion vor dem Datenwechsel mit beiden Schreibweisen testen. Alte externe Links gelten nicht als neue IDs. Falls alte Links unterstützt werden sollen, darf eine Umleitung keine Alias-Datensätze anlegen.
- Offene Vorschläge und Drafts, Zuordnungen, Indizes, zählende Jobs und Importer überprüfen. Browserlokale Entwürfe mit ihrer bisherigen Git-Basis nicht still überschreiben; Konflikte anzeigen.
- Die eigentliche Migration in einem eigenen PR vorbereiten. Ordner, `dokument_id` in Markdown und JSON, interne Verweise und ggf. Bildpfade gemeinsam wechseln. Quell-URLs und Originalwortlaut erhalten. Vorher und nachher dieselben Regeln und Belege nachweisen. Altbestand nur als Migration behandeln, wenn der Datenvergleich außer ID und internen Verweisen keine Inhaltsänderung zeigt.
- Alte direkte GitHub-Dateilinks auf `main` kann die Website nicht umleiten. Bei Bedarf alte GitHub-Links über eine Zuordnung oder einen vor der Migration fixierten Commit auflösen; keine doppelt indizierten Regeldateien als Platzhalter anlegen.

## 3. Umschalten

Erst nach Prüfung und Freigabe den Daten-PR übernehmen, den Katalog neu bauen und auf `r…` als kanonische Schreibweise umstellen. Nach der Umstellung Stichproben über Suche, direkten Link, Vorschlag, Quellenanzeige und GitHub-Check durchführen. Keine neue `br…`-Nummer mehr vergeben.
