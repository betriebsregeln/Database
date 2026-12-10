# Gruppenverzeichnis

Das Verzeichnis ergänzt [Stellen](../Stellen), ersetzt sie aber nicht. Bereits erfasste Behörden, Unternehmen oder andere eigenständige Organisationen behalten ihre `bs…`-ID. `bg…`-IDs stehen für Gruppen oder Einheiten, für die kein passender eigener Stelleneintrag existiert, zum Beispiel Referate, Personalräte, regionale Verbände oder ausdrücklich beschriebene Beschäftigtengruppen. Keine einzelnen Beschäftigten erfassen.

## IDs und Beziehungen

- Pro Gruppe eine Datei `Gruppen/bgN.md`; `gruppen_id` ist dauerhaft und entspricht dem Dateinamen. Namen können sich ändern, die ID bleibt.
- Erforderlich sind `gruppen_id`, `name`, `art` und mindestens eine öffentliche URL in `quellen`. Für den Pilot verwendete Arten: `arbeitgeber`, `gewerkschaftsgliederung`, `geltungsgruppe`. Für weitere Einträge: `organisationseinheit` (etwa ein Referat) und `personalvertretung` (etwa der Personalrat einer Stelle).
- Bei belegter Zugehörigkeit kann `uebergeordnet_stellen_id` auf eine vorhandene `bs…`-ID verweisen. Zugehörigkeit sagt nichts über die Geltung einer Regel aus.
- Im Dokument Verhandlungspartner und Geltungsbereich getrennt verlinken. Vertretung durch eine Stelle bedeutet nicht, dass die Stelle selbst Vertragspartei ist oder dass die Vereinbarung für ihre gesamte Belegschaft gilt. Maßgeblich ist die belegte Fassung. Der Pilot verlinkt im Wortlaut und befüllt keine zusätzlichen `gilt_fuer`-Zuordnungen.

## Pilot: BACom II

| Beziehung | Eintrag | Beleg |
| --- | --- | --- |
| Vertragspartei | [bg1 · Freie und Hansestadt Hamburg als Arbeitgeberin](bg1.md) | [Verhandlungspartner](../Vereinbarungen/br1709/dokument.md#verhandlungspartner) |
| Vertretung der Vertragspartei | [bs2161 · Personalamt Hamburg](../Stellen/02001-02400/bs2161.md), im Original beim Senat genannt | [Verhandlungspartner](../Vereinbarungen/br1709/dokument.md#verhandlungspartner) |
| Vertragspartei | [bg2 · dbb hamburg](bg2.md) | [Verhandlungspartner](../Vereinbarungen/br1709/dokument.md#verhandlungspartner) |
| Vertragspartei | [bg3 · DGB Bezirk Nord](bg3.md) | [Verhandlungspartner](../Vereinbarungen/br1709/dokument.md#verhandlungspartner) |
| Geltungsgruppe laut Original | [bg4 · Beschäftigte im Anwendungsbereich von BACom II](bg4.md) | [Abschnitt 2: Geltungsbereich](../Vereinbarungen/br1709/dokument.md#2-geltungsbereich) |

Noch keine automatische Auswertung in Redaktion oder Website. Aus der Regel wird weder heutige Geltung noch eine Liste einzelner Dienststellen abgeleitet.
