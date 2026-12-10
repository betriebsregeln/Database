# Betriebsregeln importieren

Dieser Leitfaden beschreibt das Format im Repository. Die Website importiert daraus noch nicht automatisch.

## 1. Was liegt vor?

Suche zuerst auf offiziellen Seiten und bei FragDenStaat nach dem Volltext und bereits gestellten Anfragen. Prüfe, ob Quelle, Stelle und Fassung zusammenpassen.

| Was du hast | Was du einträgst | Beispiel |
| --- | --- | --- |
| Nur den Titel | `haupttext_status: nur_titel`, `titelquelle` und `online_recherche_am`. Markdown enthält nur YAML, `text_markdown` in JSON bleibt leer. Kein Quellenlink auf ein nicht verfügbares Original und keine erfundene Transkription. | [r3: Protokollkleidung](Vereinbarungen/r3/dokument.md) |
| Das Original, aber keinen abgeglichenen Text | `haupttext_status: nur_original` und die Originalquelle erfassen. Den Textbereich leer lassen. | Eine verlinkte PDF ist kein Transkript. |
| Einen geprüften Lesetext | Wortgetreuen Text unter dem YAML eintragen. `haupttext_status: transkribiert` oder `teilweise_transkribiert` setzen. Anlagen haben eigene Statuswerte. | [r1: Ortsflexibles Arbeiten](Vereinbarungen/r1/dokument.md) |

## 2. Wo kommt es hin?

- **Ein Ordner pro Regel:** `Vereinbarungen/r1/` oder `Weisungen/<dokument_id>/`. Die `dokument_id` entspricht dem Ordnernamen, ist repo-weit eindeutig und bleibt gleich, wenn ein Volltext oder eine neue Fassung hinzukommt. Gesetze und Verordnungen von gesetze-im-internet.de sind Rechtsgrundlagen, keine Weisungen. Tarifverträge haben noch keinen eigenen Import.
- **Zwei Dateien:** In `dokument.md` steht oben YAML zwischen zwei Zeilen mit `---`. Bei neuen Regeln reicht diese Datei für den Pull Request. Die Action erzeugt oder aktualisiert bei einer Änderung im Pull Request `dokument.json` daraus: `schema_version`, `metadaten` (das YAML), `text_markdown` (der Text unter dem YAML) und `bilder` (Liste relativer Bildpfade). Nur Markdown bearbeiten; die JSON ist abgeleitet. Bereits erfasste Zusatzdaten werden erhalten. Widersprechen sich die Ausgangsdateien, stoppt die Action, statt Daten aus dem Altbestand zu überschreiben. Die [Dokumentvorlage](Vorlagen/dokument.md) zeigt die Grundstruktur.
- **Originale und Anlagen:** Standardmäßig nur verlinken. Für öffentlich weiterveröffentlichbare Kopien gilt die [optionale PDF-Ablage](#optionale-pdf-kopien). Beim Haupttext und jeder Anlage direkt die öffentliche Quelle verlinken: amtliches Dokument oder bei FragDenStaat ausschließlich die **Dokumentvorschau** (ggf. mit Seitenangabe). Nie einen FragDenStaat-Direktdownload verlinken. Fehlt eine verifizierte Vorschau, den öffentlichen Vorgang als solchen verlinken. Den Quellenlink vom Originalwortlaut trennen.
- **Anlagen im Text:** Nach dem Haupttext in Originalreihenfolge, jeweils etwa als `## Anlage 2`. Vordrucke nur mit ihrem Namen direkt zur öffentlichen Quelle verlinken. Leseanlagen und Glossar wortgetreu im selben Markdown und JSON übernehmen und die Fundstelle direkt verlinken. Gehört eine Anlage zum selben PDF, deren Seite verlinken. [Beispiel mit Anlagen: r2](Vereinbarungen/r2/dokument.md).
- **Text und Bilder:** Wortlaut, Überschriften, Nummerierung und Reihenfolge erhalten; Inhaltsverzeichnisse auslassen, auch bei Anlagen. GitHub erzeugt die Gliederung aus den Überschriften. Logos und Unterschriften nicht transkribieren oder als einzelne Bilder ablegen. Freigegebene Abbildungen mit Beleg und Alternativtext relativ aus `bilder/` verlinken. Keine Daten unter Schwärzungen oder privaten Sicherungen übernehmen. Bei sichtbaren Unterschriften im Original einen Markdown-Hinweis beim Quellenlink setzen: amtliche Quelle `[!NOTE]`, FragDenStaat `[!WARNING]`. Bei FragDenStaat zuerst eine öffentlich geschwärzte Fassung suchen. Der Hinweis gehört nicht zum Originalwortlaut.

### GitHub-Prüfung für neue Regeln

In einer neuen Regel müssen `dokument_id`, `titel`, `regeltyp`, `regeltyp_sicherheit` und entweder `bereitgestellt_von` oder `gruppen_id` stehen. Für `bereitgestellt_von` die interne BS-ID einer vorhandenen Stelle verwenden, z. B. `bs62`, nicht ihre FragDenStaat-ID. Für Regeln einer herausgebenden Gruppe stattdessen eine belegte `gruppen_id` aus `Gruppen/` angeben. Ohne eigenständigen Beleg keine Stelle oder Gruppe als Geltungsbereich eintragen. Die r-ID darf nur einmal im Repository vorkommen und muss zum Ordnernamen passen. `art` im Pull Request in **beiden** Formaten weglassen; die Action ergänzt das Feld vor dem Merge auf deinem PR-Branch anhand der Regeltyp-Tabelle in [DATENFELDER.md](DATENFELDER.md#werte-für-den-regeltyp). Bestehende Regeln ohne Änderung bleiben unangetastet.

Ein fehlgeschlagener Check blockiert einen Merge erst, wenn in GitHub **Neue Regeln prüfen** als erforderlicher Statuscheck für `main` eingerichtet ist. Die Action schreibt nicht auf `main`. Neue Regeln bitte auf einem separaten Branch in diesem Repository anlegen. PRs aus Forks werden nicht automatisch beschrieben. Bei weiteren Änderungen nach einem Bot-Commit nur die Markdown-Datei bearbeiten. Das vom Bot erzeugte `art` darf stehen bleiben.

### Was der PR-Check bei einer belegten Zuordnung macht

1. **Regel prüfen:** Bei einer neuen oder geänderten `gilt_fuer`-Zuordnung prüft die Action, ob der Regeltyp `sicher` und belegt ist. Die Zuordnung braucht eine interne Stellen-ID (`bs…`), eine Begründung und mindestens einen HTTP(S)-Link in `fundstelle`. Weitere Belege gehören nach `weitere_fundstellen`. Wird ein Typ neu auf `sicher` gesetzt, werden auch seine schon belegten Zuordnungen berücksichtigt.
2. **Stelle ergänzen:** Die FragDenStaat-ID muss zu genau einer Datei unter `Stellen/` passen. Fehlt der Regeltyp in `hat_regeltypen`, ergänzt die Action ihn als `sicher` mit der Fundstelle und einem Verweis auf die Betriebsregel. Eine vorhandene Einstufung oder Quelle wird nicht überschrieben. Fehlt der Namenslisten-Eintrag, ergänzt die Action den Typ im passenden Bündel bzw. legt die Liste an. Das ist **kein** Nachweis, dass alle Titel bekannt sind, und löst keine Anfrage aus.
3. **Ergebnis erneut prüfen:** Die erzeugte Stellen-Datei durchläuft denselben Stellen-Check wie eine von Hand geänderte Datei. Erst danach schreibt der Bot die Änderungen zusammen mit den abgeleiteten Regeldateien auf den PR-Branch. Mehrdeutige Ziele oder ein gleichzeitiges Entfernen desselben Typs bzw. Namenslisten-Eintrags blockieren den Check. Der Bot schreibt nicht auf `main`.

Der Check beurteilt das Datenformat, nicht den Inhalt eines Belegs. Die Redaktion prüft weiterhin, ob die Fundstellen die Geltung wirklich belegen. Unveränderte Altzuordnungen werden nicht nachträglich aufgefüllt; beim Entfernen einer Zuordnung werden keine Regeltypen automatisch gelöscht.

Technisch: [PR-Workflow](.github/workflows/neue-regeln.yml) → [PR-Verarbeitung](skripte/regeln_im_pr.py) → [Regel- und Stellenprüfung](skripte/neue_regeln.py). Der schreibende Workflow verwendet nur den geprüften Code auf `main`, keine Skripte aus dem Pull Request. Diese Erweiterung greift deshalb erst, nachdem ihr eigener PR übernommen wurde.

### Datenfelder zum Nachschlagen

Die [Datenfelder](DATENFELDER.md) erklären die Ablagekategorie, den konkreten Regeltyp und die übrigen Felder.

Für neue oder geänderte Felder in Regeln und Stellen prüft der PR-Check die
[Feldpfade in DATENFELDER.md](DATENFELDER.md#erlaubte-feldpfade-für-den-import).
Unbekannte Felder blockieren den Check; Datei und Feld stehen im Actions-Log.
Unveränderte unbekannte Altfelder werden nicht gelöscht und blockieren andere
Korrekturen nicht. Der Check liest die Feldpfade aus der PR-Basis auf `main`:
Ein neues Feld zuerst dort dokumentieren, dann in einem Daten-PR verwenden.
Die Prüfung kontrolliert Feldnamen, nicht die fachliche Richtigkeit ihres Inhalts.

Bestand nur prüfen: `python skripte/datenfelder_bestand.py --csv /tmp/datenfelder.csv`.
Der Bericht enthält auch unveränderte Altfelder. Exitcode 1 bedeutet Befunde;
die Prüfung ändert keine Datensätze.

## 3. Wie verlinke ich Anfragen?

**Eine Anfrage einmal erfassen, Ergebnisse je Ziel.** Unter `anfragen` steht jede öffentliche FragDenStaat-Anfrage mit Vorgangslink und, wenn bekannt, `gestellt_am`. `ziele` nennt das `hauptdokument` und/oder einzelne Anlagen, z. B. `anlage-2` oder `anlage-2a`. Die Nummer entspricht der Anlage in `anlagen` oder einer eindeutig belegten, fehlenden Anlage.

- Pro Ziel das Ergebnis festhalten: `offen`, `geliefert`, `teilweise_geliefert`, `nicht_mitgeliefert`, `abgelehnt` oder `ungeklaert`. Bei einer Antwort erst prüfen, welche Teile wirklich enthalten sind. Eine reine Empfangsbestätigung lässt das Ziel offen. Ohne klare Zuordnung nichts raten.
- `geprueft_am` und `fundstelle` einmal auf Anfrageebene angeben, wenn sie für alle Ziele gleich sind. Nur bei Abweichungen direkt am Ziel notieren; der Wert am Ziel hat Vorrang. `fundstelle` kann zur konkreten Antwort oder Dokumentvorschau führen. Gekürzte Vorgangslinks und Weiterleitungen nicht doppelt erfassen. Eine Namensliste bleibt `titelquelle`, nicht Volltextanfrage.
- **Verfügbarkeit und Antwort sind getrennt.** Eine Ablehnung oder eine laufende Anfrage nimmt einem anderswo öffentlich verfügbaren Original nicht seinen Status. Eine Lieferung allein ist noch kein öffentlich lesbarer Volltext: Erst die verifizierte, öffentlich zugängliche Fassung als Original verlinken. Keine private Anfrage oder nichtöffentliche Antwort importieren. Beim Import nichts absenden.

### Beispiel: Zwei Anfragen, unterschiedliche Ergebnisse

Fiktive Vorgänge: Erst wird nur das Hauptdokument mitgeschickt, später auch Anlage 2.

```yaml
anfragen:
- url: https://example.invalid/anfrage/1/
  gestellt_am: '2026-01-10'
  geprueft_am: '2026-02-20'
  fundstelle: https://example.invalid/anfrage/1/#antwort
  ziele:
  - ziel: hauptdokument
    ergebnis: geliefert
  - ziel: anlage-2
    ergebnis: nicht_mitgeliefert
- url: https://example.invalid/anfrage/2/
  gestellt_am: '2026-02-10'
  ziele:
  - ziel: anlage-2
    ergebnis: geliefert
```

[Realer Eintrag mit offener Anfrage: r3](Vereinbarungen/r3/dokument.md). Das alte Feld `volltext_anfrage` durch einen Eintrag unter `anfragen` mit Ziel `hauptdokument` ersetzen. Unbekannte Ergebnisse als `ungeklaert` behandeln.

## Vor dem Import prüfen

- ID, YAML und JSON stimmen überein; alle relativen Pfade und Quellenlinks funktionieren.
- Titel ohne Volltext zählen nicht als öffentlich lesbare Betriebsregeln oder Transkriptionen. Haupttext- und Anlagenstatus getrennt auswerten. [r4](Vereinbarungen/r4/dokument.md) zeigt einen transkribierten Haupttext, drei transkribierte Anlagen, einen verlinkten Vordruck und eine fehlende Anlage.
- Für die spätere Website gilt: Originalvorschau zuerst, Anfragen je Hauptdokument oder Anlage standardmäßig eingeklappt. Bestehende URLs erhalten. Bei einem Fehler den letzten gültigen Stand nicht überschreiben.

## Geltung je Stelle belegen

Neue Regeln brauchen mindestens eine belegte Stelle unter `gilt_fuer`. Die Stelle muss über ihre interne `stellen_id` im Repository eindeutig vorhanden sein. Ein FragDenStaat-Profil ist dafür nicht nötig. `bereitgestellt_von` allein genügt nicht. Bei einer offenen Zuordnung bleibt der Fund ein entsprechend gekennzeichneter Vorschlag. Jeder Eintrag unter `gilt_fuer` braucht mindestens eine konkrete Fundstelle. Wenn z. B. das Original den Geltungsbereich beschreibt und eine zweite Quelle die Nutzung durch die Stelle belegt, beide URLs an derselben Zuordnung hinterlegen. Ohne ausreichenden Beleg keine Zuordnung eintragen. Das Format steht in [DATENFELDER.md](DATENFELDER.md).

Wenn ein Commit `gilt_fuer` ergänzt oder korrigiert, sollen in der Commit-Nachricht die betroffenen Stellendateien auf GitHub verlinkt werden, soweit die Zuordnung zur `bs`-ID eindeutig ist. Bei mehreren Zuordnungen je Regel die Stellen gesammelt auflisten. Diese Links helfen bei der Prüfung, ersetzen aber keine Quellen im Datensatz.

## Prüfdatum für Transkriptionen

Nach vollständigem Seitenabgleich mit der Originalfassung optional `transkription.zuletzt_geprueft_am: JJJJ-MM-TT` setzen. Das Datum gilt für den Haupttext, nicht automatisch für Anlagen. Bei ungeprüfter Änderung des Wortlauts oder Austausch der Originalfassung das bisherige Datum entfernen. Markdown ist maßgeblich; die Action erzeugt die JSON-Fassung. Alte Transkriptionen nicht rückwirkend ohne belegten Abgleich datieren.

## Optionale PDF-Kopien

`Originaldokumente/` enthält Dateien, nicht erst die fachliche Zuordnung. Das Hauptdokument bleibt Hauptdokument. Nur eine in der Quelle als solche ausgewiesene Anlage kommt zusätzlich in `anlagen`; identische Vertragsnummern begründen keine Anlagenbeziehung.

```text
Vereinbarungen/r123/
  dokument.md
  Originaldokumente/
    hauptdokument.pdf
    anlage-01.pdf
```

Dasselbe gilt in `Weisungen/`. Bei Anlagen mit nicht numerischer Nummer vorerst nur die Quelle verlinken. Steht die Anlage im Haupt-PDF, das PDF nicht duplizieren; `anlagen[].quelle` soll auf die passende Seite zeigen. `dokument.json` erzeugt die Action wie bisher.

1. Im PR **vor Upload** prüfen: PDF und konkrete Fassung sind öffentlich zugänglich, die Weiterveröffentlichung ist durch eine offene Lizenz oder ausdrückliche Freigabe belegt, und die Fassung ist datenschutzrechtlich für die öffentliche Ablage geprüft. Bei ungeklärten Rechten, unklarer Schwärzung, interner oder mitgliedergeschützter Quelle bleibt die PDF privat; keine IG-Metall-Mitglieder-PDFs hochladen. Auch ein öffentlicher GitHub-PR veröffentlicht seinen Inhalt.
2. Externe Fundstellen bleiben in `original` bzw. `anlagen[].quelle`. Für FragDenStaat die öffentliche PDF-Vorschau verlinken, nicht den Direktdownload.
3. Je PDF unter `originaldokumente` einschreiben: `datei`, `rolle`, bei einer Anlage `anlagen_nummer` (identisch zum Eintrag in `anlagen`), `sha256` (z. B. mit `sha256sum`) und `freigabequelle`. Die vorhandene Feldbelegpflicht gilt auch hier. Die GitHub-Prüfung prüft Struktur, vorhandene Dateien und Fingerabdruck; die Lizenz, Datenschutzprüfung und inhaltliche Zuordnung müssen Menschen vor dem Upload prüfen.
