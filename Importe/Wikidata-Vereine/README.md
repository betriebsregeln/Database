# Wikidata: Vereine und Mitgliedergruppen

Diese Importprobe erfasst 25 bisher nicht geführte deutsche eingetragene Vereine und pro Verein eine abstrakte Gruppe „Vereinsmitglieder“. Der Gruppenverweis zeigt auf die zugehörige `bs`-ID. Weder Namen einzelner Mitglieder noch bestehende Regeln oder Geltungszuordnungen werden importiert.

- Wikidata unterscheidet den allgemeinen Typ [Verein (P31: Q48204)](https://www.wikidata.org/wiki/Q48204) von der deutschen [Rechtsform eingetragener Verein (P1454: Q9299236)](https://www.wikidata.org/wiki/Q9299236).
- Die [Abfrage](abfrage.rq) wurde am 10. Dezember 2026 über den Wikidata-Index von [QLever](https://qlever.dev/wikidata) ausgeführt. Nur der eindeutig belegte e. V. wird hier neu angelegt. Deutschlandbezug ist Land oder Sitz in einem Bundesland; widersprüchliche Länderangaben und erfasste Auflösungen werden nicht übernommen.
- Existierende Q-IDs werden nicht noch einmal als Stellen angelegt. In der Probe werden vorhandene Stellen nicht verändert. Namenskonflikte, mehrere Rechtsformen und nicht abgeglichene FragDenStaat-IDs werden zur Prüfung zurückgestellt.
- [§ 57 BGB](https://www.gesetze-im-internet.de/bgb/__57.html) belegt den Regeltyp Vereinssatzung bei einem eingetragenen Verein, nicht eine konkrete Fassung oder das Vorliegen eines Volltexts. Die technische Namensliste hat keine Nachweise und startet keine Anfrage.
- Die Gruppe bildet nur die Kategorie Vereinsmitglieder ab (vgl. [§ 32 BGB](https://www.gesetze-im-internet.de/bgb/__32.html)), nicht individuelle Mitgliedschaften. Aus Rechtsform und Gruppenzugehörigkeit folgen weder Gemeinnützigkeit noch eine Transparenzpflicht.
- Die Nummer g8 ist für den getrennten chaos.jetzt-PR reserviert.

[Importmanifest der Probe](importprobe.json). Das [Skript](../../skripte/wikidata_vereine_import.py) erstellt standardmäßig nur eine Prüfliste. Nur bei `--schreiben N` erzeugt es lokal bis zu N Datensätze beziehungsweise Gruppen. Vor einem Folgelauf den aktuellen Hauptstand und bereits reservierte IDs verwenden.
