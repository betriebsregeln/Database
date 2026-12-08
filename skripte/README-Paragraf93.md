# Hamburger §-93-Zuordnung prüfen

Das Skript gleicht den Regeltyp `hamburger_regelung_paragraf_93` mit `hat_regeltypen` der Hamburger Stellen ab. Das ist zunächst nur eine Kandidatenliste. Der Entwurf enthält `gilt_fuer` je Regel als Prüfliste. Die Datenbank, Git und die Website werden nicht verändert.

**Nicht blind übernehmen:** Die ePob-Pilotfassung nennt vier Stellen. Der allgemeine Tag einer Stelle gilt nicht als Beleg. Die heutige Geltung, die genaue Fassung und Ausnahmen (z. B. Beschäftigtengruppen) separat prüfen. Bestehende Zuordnungen bleiben erhalten; derselbe FragDenStaat-Identifier wird je Regel nicht erneut ergänzt.

## Debian

Python 3 und PyYAML werden benötigt. Wenn `import yaml` lokal nicht funktioniert und `venv` installiert ist, geht es ohne sudo:

```sh
python3 -m venv ~/s93-venv
~/s93-venv/bin/python -m pip install PyYAML
```

Aus dem Repository-Stamm, mit neuem Ausgabepfad **außerhalb** des Checkouts:

```sh
python3 skripte/zuordnung_paragraf93.py . --entwurf ../Paragraf93-Zuordnungsentwurf.json
```

Ohne `--entwurf` wird nur gezählt. Wenn die virtuelle Umgebung nötig war, `python3` durch `~/s93-venv/bin/python` ersetzen.

## Belegte Zuordnungen exportieren

Die Belege manuell aus dem Geltungsbereich der konkreten Fassung auswählen. Mindestens eine HTTPS-Fundstelle pro Stelle ist Pflicht. Weitere Quellen bei Bedarf in `weitere_fundstellen` als Liste ergänzen, etwa wenn Geltungsbereich und konkrete Anwendung aus verschiedenen Quellen hervorgehen. Beispiel mit Platzhaltern:

```json
[
  {
    "dokument_id": "br99999",
    "fragdenstaat_id": 99999,
    "fundstelle": "https://example.org/original.pdf#page=2",
    "weitere_fundstellen": ["https://example.org/anwendung#abschnitt-2"],
    "begruendung": "Genaue Aussage des Originals zur Stelle und betroffenen Gruppe.",
    "geltung_geprueft": true
  }
]
```

```sh
python3 skripte/zuordnung_paragraf93.py . --belege ../belege.json --export ../paragraf93-geprueft
```

Der Export enthält nur geänderte Markdown-/JSON-Paare und keine Änderungen am Git-Checkout. Den Diff vor einer Übernahme prüfen. `geltung_geprueft` ist die Bestätigung der prüfenden Person; das Skript bewertet keine PDF-Texte und ruft keine Webseiten ab. Als aufgehoben oder historisch gekennzeichnete Regeln werden nicht als aktuell exportiert.
