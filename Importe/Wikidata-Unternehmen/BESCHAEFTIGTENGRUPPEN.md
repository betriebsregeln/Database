# Beschäftigtengruppen vorschlagen

Der Abgleich prüft alle eindeutig zugeordneten Wikidata-IDs aus den Stellendateien. Er berücksichtigt nur direkte „ist ein“-Werte (P31) aus der gepflegten Liste im Skript. Er leitet Unternehmen weder aus dem Namen noch aus Rechtsformen oder der Klassenhierarchie ab.

```bash
python3 skripte/beschaeftigtengruppen.py --root . \
  --revision "$(git rev-parse HEAD)" --out /tmp/gruppe-vorschlaege
```

Der Lauf erzeugt höchstens einen Vorschlag pro Stelle als CSV/JSON: „Beschäftigte von …“, `art: geltungsgruppe` und `uebergeordnet_stellen_id: bs…`. Dazu kommen P31-Klasse, Fundstelle und Abrufdatum. Mehrdeutige Zuordnungen, bereits erfasste allgemeine Gruppen und Unternehmensobjekte mit erfasster Auflösung bleiben außen vor. Keine Aussage zu einzelnen Mitarbeitenden, Konzernbelegschaften oder zur Geltung einer Regel. Der P31-Beleg weist nur die vorgeschlagene Klassifikation nach; vor der Übernahme die genaue Stelle und die Beschäftigtengruppe prüfen.

Das Skript schreibt **keine** Stellen, Gruppen, GitHub-Commits oder Geltungszuordnungen. Quelldateien: [Gruppenverzeichnis](../../Gruppen/README.md), [Datenfelder](../../DATENFELDER.md).
