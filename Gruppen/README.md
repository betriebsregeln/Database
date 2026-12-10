# Gruppenverzeichnis

Das Verzeichnis ergänzt [Stellen](../Stellen), ersetzt sie aber nicht. Bereits erfasste Behörden, Unternehmen oder andere eigenständige Organisationen behalten ihre `bs…`-ID. `g…`-IDs stehen für Gruppen oder Einheiten, für die kein passender eigener Stelleneintrag existiert, zum Beispiel Referate, Personalräte, regionale Verbände oder ausdrücklich beschriebene Beschäftigtengruppen. Keine einzelnen Beschäftigten erfassen.

## IDs und Beziehungen

- Pro Gruppe eine Datei `Gruppen/gN.md`; `gruppen_id` ist dauerhaft und entspricht dem Dateinamen. Namen können sich ändern, die ID bleibt.
- Erforderlich sind `gruppen_id`, `name` und `art`. Die inhaltlichen Werte und jede Beziehung erhalten ihren Nachweis unter `feldbelege` (Quelle, Abrufdatum, Bemerkung). Für den Pilot verwendete Arten: `arbeitgeber`, `gewerkschaftsgliederung`, `geltungsgruppe`. Für weitere Einträge: `organisationseinheit` (etwa ein Referat) und `personalvertretung` (etwa der Personalrat einer Stelle).
- `stellen_ids` verknüpft eine Gruppe belegt mit vorhandenen `bs…`-IDs. `teilgruppe_von` verweist auf eine belegte Obergruppe. Die Zugehörigkeit zur Stelle ersetzt keinen Geltungsbeleg. [Felder und Beispiel](../DATENFELDER.md#geltung-über-gruppen).
- Im Dokument Verhandlungspartner und Geltungsbereich getrennt verlinken. Vertretung durch eine Stelle bedeutet nicht, dass die Stelle selbst Vertragspartei ist oder dass die Vereinbarung für ihre gesamte Belegschaft gilt. Maßgeblich ist die belegte Fassung. Ein- und Ausschlüsse werden an der Regel, nicht an der Gruppe erfasst.

## Pilot: BACom II

| Beziehung | Eintrag | Beleg |
| --- | --- | --- |
| Vertragspartei | [g1 · Freie und Hansestadt Hamburg als Arbeitgeberin](g1.md) | [Verhandlungspartner](../Vereinbarungen/r1709/dokument.md#verhandlungspartner) |
| Vertretung der Vertragspartei | [bs2161 · Personalamt Hamburg](../Stellen/02001-02400/bs2161.md), im Original beim Senat genannt | [Verhandlungspartner](../Vereinbarungen/r1709/dokument.md#verhandlungspartner) |
| Vertragspartei | [g2 · dbb hamburg](g2.md) | [Verhandlungspartner](../Vereinbarungen/r1709/dokument.md#verhandlungspartner) |
| Vertragspartei | [g3 · DGB Bezirk Nord](g3.md) | [Verhandlungspartner](../Vereinbarungen/r1709/dokument.md#verhandlungspartner) |
| Geltungsgruppe laut Original | [g4 · Beschäftigte im Anwendungsbereich von BACom II](g4.md) | [Abschnitt 2: Geltungsbereich](../Vereinbarungen/r1709/dokument.md#2-geltungsbereich) |

Der historische Pilot ist ein Beispiel für die Trennung von Verhandlung und Geltung. Er wird nicht automatisch in neue Zuordnungen umgedeutet.
