# Bestehende Regeln auf das neue Markdown-Format vorbereiten

Voraussetzung: Python 3 mit PyYAML und ein vollständiger Repository-Checkout, einschließlich `Stellen/`, `PRUEFSCHEMA.md` und `PRUEFSCHEMA-V2.json`.

```sh
# Nur auswerten: kein Schreiben in den Checkout
python3 skripte/regel_format_v2_migrieren.py > /tmp/regel-migration-bericht.json

# Zwei geprüfte Beispiele separat ablegen; Ziel muss neu oder leer sein
python3 skripte/regel_format_v2_migrieren.py --id r1 --id r2 --ausgabe /tmp/regel-migration-probe
```

Ohne `--id` werden alle Regeln unter `Vereinbarungen/` und `Weisungen/` geprüft. Es werden weder Stellen noch bestehende Dateien überschrieben, keine Quellen extern abgerufen, keine Dateien heruntergeladen und keine Commits angelegt. Markdown unterhalb der YAML-Kopfdaten bleibt bytegenau erhalten. JSON erzeugt erst der reguläre GitHub-Check bei einer übernommenen Änderung.

- **migrierbar:** Ergebnis besteht das V2-Prüfschema. Das ist keine neue inhaltliche Prüfung des Originals.
- **bereits_konform:** Datei ist schon umgestellt und besteht die Prüfung; keine Kopie.
- **offen:** Keine automatische Ausgabe; der Bericht nennt das Hindernis. Typen werden nur aus vorhandenen Nachweisen oder einer ausdrücklichen Dokumentart im belegten Titel übernommen. Geltung, die sich nicht eindeutig auf Stellen mit Beleg abbilden lässt, bleibt offen. Eine reine Namensliste wird nicht als Geltungsnachweis verwendet.

Der Bericht nennt auch Altfelder, die nicht 1:1 übernommen wurden. Das umfasst sowohl umbenannte Angaben als auch Felder, die im neuen Schema fehlen. Eine fehlende historische Abrufangabe wird nicht durch das Datum des Skriptlaufs ersetzt. Erst eine kleine Auswahl prüfen; anschließend ausschließlich geprüfte Änderungen über einen Pull Request übernehmen.
