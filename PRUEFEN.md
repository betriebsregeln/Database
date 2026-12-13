# Datenbank prüfen

Die verbindliche Beschreibung, was in jedes Feld gehört, steht in [DATENFELDER.md](DATENFELDER.md). Für die technische Prüfung gilt [PRUEFSCHEMA-V2.json](PRUEFSCHEMA-V2.json) aus dem Basiscommit. Ein Eintrag im Bestand allein belegt keine redaktionelle Bestätigung.

## So gehst du vor

1. Einen Stand wählen und dessen Commit-SHA notieren. Über `r…`, `bs…` oder `g…` die passende Markdown-Datei finden; `gr…` nur für Altbestände. YAML und Text in Markdown sind die Quelle im Repo; Regel-JSON ist daraus erzeugt.
2. Struktur prüfen: eindeutige ID, passender Datei- oder Ordnername, gültige Verweise und Feldpfade, Formate, Pflichtfelder sowie erlaubte Werte nach [DATENFELDER.md](DATENFELDER.md). Bei alten Datensätzen können Felder oder Belege fehlen, auch wenn ein PR-Check grün ist.
3. Inhalt prüfen: Für jeden gesetzten inhaltlichen Wert gemäß [Belegpflicht](DATENFELDER.md#zulässige-quellen) alle zugehörigen Belege prüfen (Fundstelle, Abrufdatum und Bemerkung). Bei Einzelwerten stehen sie z. B. in `titel.belege`, bei Listeneinträgen in `belege` direkt am Eintrag. Bestehende Einzelbelege bleiben lesbar. Quelle tatsächlich öffnen und Identität, konkrete Fassung und Aussage prüfen. Ein erreichbarer Link allein zählt nicht als Beleg. Historische Fachbelege bleiben lesbar, sind aber kein Grund, dieselbe Quelle zusätzlich in einem separaten Feld zu speichern. Für technische und erzeugte Werte stattdessen Dateipfad, Index oder Export vergleichen.
4. Je Feld `bestätigt`, `abweichend`, `nicht belegt`, `Quelle nicht erreichbar` oder `nicht anwendbar` festhalten. Fehlt bei Altwerten nur das Abrufdatum, nicht rückdatieren. Ein fehlender optionaler Wert ist keine Negativaussage. Nicht jede Zeile im Bestand ist damit bereits geprüft.
5. Korrektur als `[Datenvorschlag]` einreichen: ID, Feldpfad, aktueller und vorgeschlagener Wert, Begründung und öffentliche Fundstelle. Keine privaten Daten übernehmen. Änderungen erst nach redaktioneller Freigabe.

**Beispiel:** `bereitgestellt_von` anhand des Absenders prüfen. Für `gilt_fuer[1]` und `gilt_nicht_fuer[1]` dagegen den Geltungswortlaut dieser Fassung öffnen. Die Stellenzuordnung und das Teilgruppenverhältnis werden separat bei der Gruppe geprüft. Derselbe Link kann mehrere Felder belegen, aber nur, wenn er alle Aussagen stützt.
