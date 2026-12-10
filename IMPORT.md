# Betriebsregeln importieren

Dieser Leitfaden beschreibt das Format im Repository. Die Website importiert daraus noch nicht automatisch.

## 1. Was liegt vor?

Suche zuerst auf offiziellen Seiten und bei FragDenStaat nach dem Volltext und bereits gestellten Anfragen. Prüfe, ob Quelle, Stelle und Fassung zusammenpassen.

| Was du hast | Was du einträgst | Beispiel |
| --- | --- | --- |
| Nur den Titel | `haupttext_status: nur_titel`, `feldbelege` zum `titel` und `online_recherche_am`. Markdown enthält nur YAML, `text_markdown` in JSON bleibt leer. Kein Quellenlink auf ein nicht verfügbares Original und keine erfundene Transkription. | [r3: Protokollkleidung](Vereinbarungen/r3/dokument.md) |
| Das Original, aber keinen abgeglichenen Text | `haupttext_status: nur_original` und die Originalquelle erfassen. Den Textbereich leer lassen. | Eine verlinkte PDF ist kein Transkript. |
| Einen geprüften Lesetext | Wortgetreuen Text unter dem YAML eintragen. `haupttext_status: transkribiert` oder `teilweise_transkribiert` setzen. Anlagen haben eigene Statuswerte. | [r1: Ortsflexibles Arbeiten](Vereinbarungen/r1/dokument.md) |

## 2. Wo kommt es hin?

- **Ein Ordner pro Regel:** `Vereinbarungen/r1/` oder `Weisungen/<dokument_id>/`. Die `dokument_id` entspricht dem Ordnernamen, ist repo-weit eindeutig und bleibt gleich, wenn ein Volltext oder eine neue Fassung hinzukommt. Gesetze und Verordnungen von gesetze-im-internet.de sind Rechtsgrundlagen, keine Weisungen. Tarifverträge haben noch keinen eigenen Import.
- **Zwei Dateien:** In `dokument.md` steht oben YAML zwischen zwei Zeilen mit `---`. Bei neuen Regeln reicht diese Datei für den Pull Request. Die Action erzeugt oder aktualisiert bei einer Änderung im Pull Request `dokument.json` daraus: `schema_version`, `metadaten` (das YAML), `text_markdown` (der Text unter dem YAML) und `bilder` (Liste relativer Bildpfade). Nur Markdown bearbeiten; die JSON ist abgeleitet. Bereits erfasste Zusatzdaten werden erhalten. Widersprechen sich die Ausgangsdateien, stoppt die Action, statt Daten aus dem Altbestand zu überschreiben. Die [Dokumentvorlage](Vorlagen/dokument.md) zeigt die Grundstruktur.
- **Originale und Anlagen:** Keine PDF-Kopien und keine Verweisordner im Repository. Beim Haupttext und jeder Anlage direkt die öffentliche Quelle verlinken: amtliches Dokument oder bei FragDenStaat ausschließlich die **Dokumentvorschau** (ggf. mit Seitenangabe). Nie einen FragDenStaat-Direktdownload verlinken. Fehlt eine verifizierte Vorschau, den öffentlichen Vorgang als solchen verlinken. Den Quellenlink vom Originalwortlaut trennen.
- **Anlagen im Text:** Nach dem Haupttext in Originalreihenfolge, jeweils etwa als `## Anlage 2`. Vordrucke nur mit ihrem Namen direkt zur öffentlichen Quelle verlinken. Leseanlagen und Glossar wortgetreu im selben Markdown und JSON übernehmen und die Fundstelle direkt verlinken. Gehört eine Anlage zum selben PDF, deren Seite verlinken. [Beispiel mit Anlagen: r2](Vereinbarungen/r2/dokument.md).
- **Text und Bilder:** Wortlaut, Überschriften, Nummerierung und Reihenfolge erhalten; Inhaltsverzeichnisse auslassen, auch bei Anlagen. GitHub erzeugt die Gliederung aus den Überschriften. Logos und Unterschriften nicht transkribieren oder als einzelne Bilder ablegen. Freigegebene Abbildungen mit Beleg und Alternativtext relativ aus `bilder/` verlinken. Keine Daten unter Schwärzungen oder privaten Sicherungen übernehmen. Bei sichtbaren Unterschriften im Original einen Markdown-Hinweis beim Quellenlink setzen: amtliche Quelle `[!NOTE]`, FragDenStaat `[!WARNING]`. Bei FragDenStaat zuerst eine öffentlich geschwärzte Fassung suchen. Der Hinweis gehört nicht zum Originalwortlaut.

### GitHub-Prüfung für neue Regeln

In einer neuen Regel müssen `dokument_id`, `titel`, `regeltyp`, `regeltyp_sicherheit` und entweder `bereitgestellt_von` oder `gruppen_id` stehen. Für `bereitgestellt_von` die interne BS-ID einer vorhandenen Stelle verwenden, z. B. `bs62`, nicht ihre FragDenStaat-ID. Für Regeln einer herausgebenden Gruppe stattdessen eine belegte `gruppen_id` aus `Gruppen/` angeben. Unter `gilt_fuer` muss mindestens eine belegte Gruppen-ID stehen; weder Herausgeberschaft noch Bereitstellung ersetzen diesen Beleg. Die r-ID darf nur einmal im Repository vorkommen und muss zum Ordnernamen passen. `art` im Pull Request in **beiden** Formaten weglassen; die Action ergänzt das Feld vor dem Merge auf deinem PR-Branch anhand der Regeltyp-Tabelle in [DATENFELDER.md](DATENFELDER.md#werte-für-den-regeltyp). Bestehende Regeln ohne Änderung bleiben unangetastet.

Ein fehlgeschlagener Check blockiert einen Merge erst, wenn in GitHub **Neue Regeln prüfen** als erforderlicher Statuscheck für `main` eingerichtet ist. Die Action schreibt nicht auf `main`. Neue Regeln bitte auf einem separaten Branch in diesem Repository anlegen. PRs aus Forks werden nicht automatisch beschrieben. Bei weiteren Änderungen nach einem Bot-Commit nur die Markdown-Datei bearbeiten. Das vom Bot erzeugte `art` darf stehen bleiben.

### Was der PR-Check bei einer belegten Zuordnung macht

1. **Geltung prüfen:** Die Action prüft Gruppen-IDs und die Belege zum Ein- und Ausschluss. Eine ausgenommene Gruppe muss eine Teilgruppe mindestens einer eingeschlossenen Gruppe sein. Sie darf nicht gleichzeitig ausdrücklich eingeschlossen sein.
2. **Stellen ableiten:** Eine Gruppen-Stellen-Zuordnung steht nur an der Gruppe. Eine zugeordnete Stelle beweist nicht, dass die Regel für ihre gesamte Belegschaft gilt. Ein vorhandener Regeltyp oder Namenslistenstand wird durch die bloße Anzeige einer Regel nicht überschrieben.
3. **Prüfergebnis festhalten:** Dokumentation und Prüfcode bestimmen die erlaubte Struktur. Die Redaktion prüft, ob die Belege den konkreten Geltungsumfang tatsächlich zeigen.

Der Check beurteilt das Datenformat, nicht den Inhalt eines Belegs. Die Redaktion prüft weiterhin, ob die Fundstellen die Geltung wirklich belegen. Unveränderte Altzuordnungen werden nicht nachträglich aufgefüllt; beim Entfernen einer Zuordnung werden keine Regeltypen automatisch gelöscht.

Technisch: [PR-Workflow](.github/workflows/neue-regeln.yml) → [PR-Verarbeitung](skripte/regeln_im_pr.py) → [Regel- und Stellenprüfung](skripte/neue_regeln.py). Der schreibende Workflow verwendet nur den geprüften Code auf `main`, keine Skripte aus dem Pull Request. Diese Erweiterung greift deshalb erst, nachdem ihr eigener PR übernommen wurde.

### Datenfelder zum Nachschlagen

Die [Datenfelder](DATENFELDER.md) erklären die Ablagekategorie, den konkreten Regeltyp und die übrigen Felder.

Für neue oder geänderte Felder in Regeln und Stellen prüft der PR-Check die
[Feldpfade in DATENFELDER.md](DATENFELDER.md#belegpflicht-je-datenfeld).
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
- `geprueft_am` einmal auf Anfrageebene angeben, wenn es für alle Ziele gleich ist. Nur bei Abweichungen direkt am Ziel notieren. Die konkrete Antwort oder Dokumentvorschau, Abrufdatum und Erklärung zum Ergebnis kommen in `feldbelege`, z. B. für `anfragen[1].ziele[1].ergebnis`. Eine Namensliste belegt den Titel, gilt aber nicht als Volltextanfrage.
- **Verfügbarkeit und Antwort sind getrennt.** Eine Ablehnung oder eine laufende Anfrage nimmt einem anderswo öffentlich verfügbaren Original nicht seinen Status. Eine Lieferung allein ist noch kein öffentlich lesbarer Volltext: Erst die verifizierte, öffentlich zugängliche Fassung als Original verlinken. Keine private Anfrage oder nichtöffentliche Antwort importieren. Beim Import nichts absenden.

### Beispiel: Zwei Anfragen, unterschiedliche Ergebnisse

Fiktiver Ausschnitt: Erst wird nur das Hauptdokument mitgeschickt, später auch Anlage 2. Die Belege für weitere Angaben sind hier nicht ausgeschrieben.

```yaml
anfragen:
- url: https://example.invalid/anfrage/1/
  gestellt_am: '2026-01-10'
  geprueft_am: '2026-02-20'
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
feldbelege:
- felder: ['anfragen[1].ziele[1].ergebnis', 'anfragen[1].ziele[2].ergebnis']
  fundstelle: https://example.invalid/anfrage/1/#antwort
  abrufdatum: '2026-02-20'
  bemerkung: "Die erste Antwort enthält das Hauptdokument, aber nicht Anlage 2."
- felder: ['anfragen[2].ziele[1].ergebnis']
  fundstelle: https://example.invalid/anfrage/2/#antwort
  abrufdatum: '2026-02-20'
  bemerkung: "Die zweite Antwort enthält Anlage 2."
```

[Realer Eintrag mit offener Anfrage: r3](Vereinbarungen/r3/dokument.md). Das alte Feld `volltext_anfrage` durch einen Eintrag unter `anfragen` mit Ziel `hauptdokument` ersetzen. Unbekannte Ergebnisse als `ungeklaert` behandeln.

## Vor dem Import prüfen

- ID, YAML und JSON stimmen überein; alle relativen Pfade und Quellenlinks funktionieren.
- Titel ohne Volltext zählen nicht als öffentlich lesbare Betriebsregeln oder Transkriptionen. Haupttext- und Anlagenstatus getrennt auswerten. [r4](Vereinbarungen/r4/dokument.md) zeigt einen transkribierten Haupttext, drei transkribierte Anlagen, einen verlinkten Vordruck und eine fehlende Anlage.
- Für die spätere Website gilt: Originalvorschau zuerst, Anfragen je Hauptdokument oder Anlage standardmäßig eingeklappt. Bestehende URLs erhalten. Bei einem Fehler den letzten gültigen Stand nicht überschreiben.

## Geltung über Gruppen belegen

In `gilt_fuer` und dem optionalen `gilt_nicht_fuer` stehen nur Gruppen-IDs. Belege gehören zu den einzelnen Einträgen in `feldbelege`: Fundstelle, Abrufdatum und Bemerkung. Die Zuordnung einer Gruppe zu Stellen oder zu ihrer Obergruppe wird getrennt im Gruppendatensatz belegt. Ohne ausreichend belegte Geltung bleibt der Fund ein Vorschlag. Das genaue Format und ein Beispiel stehen in [DATENFELDER.md](DATENFELDER.md#geltung-über-gruppen).

Wenn ein Commit die Geltung ändert, bei eindeutig zuordenbaren Stellen nach Möglichkeit die betroffenen Stellendateien auf GitHub verlinken. Diese Links helfen bei der Prüfung, ersetzen aber keine Quellen im Datensatz.

## Prüfdatum für Transkriptionen

Nach vollständigem Seitenabgleich mit der Originalfassung optional `transkription.zuletzt_geprueft_am: JJJJ-MM-TT` setzen. Das Datum gilt für den Haupttext, nicht automatisch für Anlagen. Bei ungeprüfter Änderung des Wortlauts oder Austausch der Originalfassung das bisherige Datum entfernen. Markdown ist maßgeblich; die Action erzeugt die JSON-Fassung. Alte Transkriptionen nicht rückwirkend ohne belegten Abgleich datieren.
