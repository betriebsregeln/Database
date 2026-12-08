# Betriebsregeln importieren

Dieser Leitfaden beschreibt das Format im Repository. Die Website importiert daraus noch nicht automatisch.

## 1. Was liegt vor?

Suche zuerst auf offiziellen Seiten und bei FragDenStaat nach dem Volltext und bereits gestellten Anfragen. Prüfe, ob Quelle, Stelle und Fassung zusammenpassen.

| Was du hast | Was du einträgst | Beispiel |
| --- | --- | --- |
| Nur den Titel | `haupttext_status: nur_titel`, `titelquelle` und `online_recherche_am`. Markdown enthält nur YAML, `text_markdown` in JSON bleibt leer. Kein Originalordner und keine erfundene Transkription. | [br3: Protokollkleidung](Vereinbarungen/br3/dokument.md) |
| Das Original, aber keinen abgeglichenen Text | `haupttext_status: nur_original` und die Originalquelle erfassen. Den Textbereich leer lassen. | Eine verlinkte PDF ist kein Transkript. |
| Einen geprüften Lesetext | Wortgetreuen Text unter dem YAML eintragen. `haupttext_status: transkribiert` oder `teilweise_transkribiert` setzen. Anlagen haben eigene Statuswerte. | [br1: Ortsflexibles Arbeiten](Vereinbarungen/br1/dokument.md) |

## 2. Wo kommt es hin?

- **Ein Ordner pro Regel:** `Vereinbarungen/br1/` oder `Weisungen/<dokument_id>/`. Die `dokument_id` entspricht dem Ordnernamen, ist repo-weit eindeutig und bleibt gleich, wenn ein Volltext oder eine neue Fassung hinzukommt. Gesetze und Verordnungen von gesetze-im-internet.de sind Rechtsgrundlagen, keine Weisungen. Tarifverträge haben noch keinen eigenen Import.
- **Zwei Dateien:** In `dokument.md` steht oben YAML zwischen zwei Zeilen mit `---`. `dokument.json` daraus erzeugen: `schema_version`, `metadaten` (das YAML), `text_markdown` (der Text unter dem YAML) und `bilder` (Liste relativer Bildpfade). Nicht unabhängig voneinander pflegen. Die [Dokumentvorlage](Vorlagen/dokument.md) zeigt die Grundstruktur.
- **Originale und Anlagen:** In `Originaldokumente/` gehören öffentliche Originaldateien von offiziellen Stellen oder FragDenStaat, sofern ihre Nachnutzung vertretbar ist. Andernfalls eine Markdown-Verweisdatei anlegen. Ein PDF bytegleich ablegen und per SHA-256 prüfen. Eine bearbeitete Datei nicht als unverändertes Original bezeichnen. Externe FragDenStaat-Dateilinks führen nur zur **Dokumentvorschau**, nie zum Direktdownload. Fehlt eine verifizierte Vorschau, nur den öffentlichen Vorgang als solchen verlinken. Beim Haupttext und jeder Leseanlage steht ein anklickbarer Quellenverweis, getrennt vom Originalwortlaut.
- **Anlagen im Text:** Nach dem Haupttext in Originalreihenfolge, jeweils etwa als `## Anlage 2`. Vordrucke nur mit ihrem Namen zur Datei oder Verweisdatei in `Originaldokumente/` verlinken. Leseanlagen und Glossar wortgetreu im selben Markdown und JSON übernehmen. Anlagen im Haupt-PDF über die PDF-Seiten referenzieren statt die Datei zu kopieren. [Beispiel mit Anlagen: br2](Vereinbarungen/br2/dokument.md).
- **Text und Bilder:** Wortlaut, Überschriften, Nummerierung und Reihenfolge erhalten; Inhaltsverzeichnisse auslassen, auch bei Anlagen. GitHub erzeugt die Gliederung aus den Überschriften. Logos und Unterschriften nicht transkribieren oder als einzelne Bilder ablegen. Freigegebene Abbildungen mit Beleg und Alternativtext relativ aus `bilder/` verlinken. Keine Daten unter Schwärzungen oder privaten Sicherungen übernehmen. Bei sichtbaren Unterschriften im Original einen Markdown-Hinweis in der Verweisdatei setzen: amtliche Quelle `[!NOTE]`, FragDenStaat `[!WARNING]`. Bei FragDenStaat zuerst eine öffentlich geschwärzte Fassung suchen. Ein Hinweis ersetzt keine Prüfung für die Weiterveröffentlichung.

### YAML-Felder zum Nachschlagen

| Feld | Inhalt |
| --- | --- |
| `dokument_id`, `art`, `titel`, `sprache` | Ordner-ID, `vereinbarung` oder `weisung`, Originaltitel und Sprachcode (z. B. `de`). |
| `gilt_fuer` | Mindestens die Stelle, von der die Regel oder ihre Namenslistennennung stammt. Je Stelle: `fragdenstaat_id`, `begruendung`, `fundstelle`, ggf. `hinweis` zum ungeprüften Geltungsumfang. Weitere Stellen nur mit ausdrücklichem Beleg; keine Vererbung aus dem Organisationsbaum. |
| `bereitgestellt_von` | Optional: FragDenStaat-ID der Stelle, die diese Fassung bereitgestellt hat. Kein Nachweis der heutigen Geltung. |
| `titelquelle` | Bei einem bloßen Titel: `url`, `art`, `stelle`, `fragdenstaat_id`, ggf. `stand`. |
| `original`, `originaldatei` | Quellenlink zur exakten Fassung. Der Dateieintrag enthält `status: abgelegt` (Kopie im Repo), `nur_verlinkt` (Original oder Vorschau direkt verlinkt) oder `nur_vorgang` (nur öffentlicher Vorgang) sowie das tatsächliche `abrufdatum`. Bei Ablage kommen `datei` (relativ) und `sha256` hinzu. Bei einer Verweisdatei `verweisdatei` angeben. Bei `nur_vorgang` kein Originalfeld mit Ersatzlink füllen; der Vorgang steht in `freigabequelle` und der Verweisdatei. `freigabequelle` kann die Herausgabe belegen, ist aber keine automatische Lizenz. |
| `anlagen` | Je Anlage: `nummer` als Zeichenkette und `name`. Erlaubte Statuswerte: `transkribiert`, `teilweise_transkribiert`, `abgelegt`, `nur_verlinkt`, `fehlt`. Bei vorliegenden Anlagen auch `quelle`, `abrufdatum`, `art` und relativen Pfad `datei` erfassen. Bei `fehlt` kein erfundenes Abrufdatum und kein Dateipfad. Eine leere oder fehlende Liste bedeutet nur, dass keine Anlagen erfasst sind. |
| `haupttext_status` | Immer setzen: `nur_titel`, `nur_original`, `teilweise_transkribiert` oder `transkribiert`. Gilt nur für den Haupttext. Unter `transkription` stehen bei Bedarf Hinweise zum Abgleich, kein zweiter Status. |
| Weitere Felder | `website_dokument_id` erhält eine alte Website-Zuordnung. Unterzeichnung, Inkrafttreten, Fundstelle und Evaluationen nur mit Beleg eintragen; Planung und Durchführung trennen. `heutige_geltung` sonst `ungeprüft`. Datumswerte als Zeichenketten im Format `'JJJJ-MM-TT'`. |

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

[Realer Eintrag mit offener Anfrage: br3](Vereinbarungen/br3/dokument.md). Das alte Feld `volltext_anfrage` durch einen Eintrag unter `anfragen` mit Ziel `hauptdokument` ersetzen. Unbekannte Ergebnisse als `ungeklaert` behandeln.

## Vor dem Import prüfen

- ID, YAML und JSON stimmen überein; alle relativen Pfade und Quellenlinks funktionieren.
- Titel ohne Volltext zählen nicht als öffentlich lesbare Betriebsregeln oder Transkriptionen. Haupttext- und Anlagenstatus getrennt auswerten. [br4](Vereinbarungen/br4/dokument.md) zeigt einen transkribierten Haupttext, drei transkribierte Anlagen, einen verlinkten Vordruck und eine fehlende Anlage.
- Für die spätere Website gilt: Originalvorschau zuerst, Anfragen je Hauptdokument oder Anlage standardmäßig eingeklappt. Bestehende URLs erhalten. Bei einem Fehler den letzten gültigen Stand nicht überschreiben.
