# Regel-IDs von br… auf r… umstellen

Ziel: `br123` wird `r123`, die Nummer und die Kategorie bleiben gleich. `bs…`, `g…`, `gr…` sowie externe FragDenStaat-, Wikidata- und Website-IDs bleiben unverändert.

## 1. Beide Schreibweisen erkennen

Dieser Vorbereitungsschritt passt die GitHub-Prüfung und das §-93-Skript an. `br123` und `r123` sind dieselbe reservierte Nummer, auch über beide Kategorien hinweg. Der Prüfplan schreibt nichts:

```sh
python3 skripte/regel_ids_migrationsplan.py
```

Der Schritt verschiebt keine Regeln und lässt noch keine Umbenennung bestehender Ordner durch die reguläre Neuanlagenprüfung zu. Ein Altbestand würde dabei fälschlich als Neuanlage behandelt.

## 2. Umstellung vorbereiten und prüfen

- Betriebsregeln 3.0 und Redaktion vor dem Datenwechsel mit beiden Schreibweisen testen. Alte Chat- und Website-Links über einen Alias auf die neue ID führen.
- Offene Vorschläge und Drafts, Zuordnungen, Indizes, zählende Jobs und Importer überprüfen. Browserlokale Entwürfe mit ihrer bisherigen Git-Basis nicht still überschreiben; Konflikte anzeigen.
- Die eigentliche Migration in einem eigenen PR vorbereiten. Ordner, `dokument_id` in Markdown und JSON, interne Verweise und ggf. Bildpfade gemeinsam wechseln. Quell-URLs und Originalwortlaut erhalten. Vorher und nachher dieselben Regeln und Belege nachweisen. Altbestand nur als Migration behandeln, wenn der Datenvergleich außer ID und internen Verweisen keine Inhaltsänderung zeigt.
- Alte direkte GitHub-Dateilinks auf `main` kann die Website nicht umleiten. Bei Bedarf alte GitHub-Links über eine Zuordnung oder einen vor der Migration fixierten Commit auflösen; keine doppelt indizierten Regeldateien als Platzhalter anlegen.

## 3. Umschalten

Erst nach Prüfung und Freigabe den Daten-PR übernehmen, den Katalog neu bauen und auf `r…` als kanonische Schreibweise umstellen. Alte Website-Links als Alias behalten. Nach der Umstellung Stichproben über Suche, direkten Link, Vorschlag, Quellenanzeige und GitHub-Check durchführen. Keine neue `br…`-Nummer mehr vergeben.
