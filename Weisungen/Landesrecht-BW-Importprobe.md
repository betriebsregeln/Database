# Importprobe: Landesrecht BW

Stand: 2026-12-08. Fünf Verwaltungsvorschriften, keine Gesetze und keine Dienstvereinbarungen.

| Eintrag | Original |
| --- | --- |
| [Verwaltungsvorschrift des Justizministeriums für die Bewertung von Dienstposten bei den Gerichten und Staatsanwaltschaften (VwV Dienstpostenbewertung)](br1668/dokument.md) | [Landesrecht BW](https://www.landesrecht-bw.de/bsbw/document/VVBW-VVBW000046465) |
| [Verwaltungsvorschrift des Sozialministeriums zur Durchführung von Teilzeitbeschäftigung in Form des Freistellungsjahres (VwV-Freistellungsjahr Sozialministerium)](br1669/dokument.md) | [Landesrecht BW](https://www.landesrecht-bw.de/bsbw/document/VVBW-VVBW000045250) |
| [Verwaltungsvorschrift des Staatsministeriums zur Durchführung von Teilzeitbeschäftigung in Form eines Freistellungsjahres (VwV-Freistellungsjahr)](br1670/dokument.md) | [Landesrecht BW](https://www.landesrecht-bw.de/bsbw/document/VVBW-VVBW000035779) |
| [Verwaltungsvorschrift des Kultusministeriums über den Referenzrahmen Schulqualität Baden-Württemberg](br1671/dokument.md) | [Landesrecht BW](https://www.landesrecht-bw.de/bsbw/document/VVBW-VVBW000038297) |
| [Verwaltungsvorschrift des Kultusministeriums Anrechnungsstunden und Freistellungen für Lehrkräfte an öffentlichen Schulen (VwV Anrechnungsstunden und Freistellungen)](br1672/dokument.md) | [Landesrecht BW](https://www.landesrecht-bw.de/bsbw/document/VVBW-VVBW000039969) |

## Was funktioniert

- Die fünf Dokumentansichten enthalten eine versionsbezogene Dokument-ID, Normgeber, Aktenzeichen, Fundstelle und Gültigkeitsangaben. Diese Felder sind im Markdown und im JSON gespeichert. Das Gültigkeitsdatum der angezeigten Fassung ist nicht notwendigerweise das ursprüngliche Inkrafttretensdatum.
- Beim Beispiel zur Dienstpostenbewertung sind sieben Anlagen als einzelne Dokumente verlinkt. Sie hängen im Katalog an der Hauptvorschrift und zählen nicht als eigene Weisungen.
- Für diesen Test sind die amtlichen Originale verlinkt. PDF-Dateien und Volltexte wurden nicht ins Repository kopiert.

## Schnittstelle und Grenzen

- Die öffentlich verlinkte Dokumentansicht ist eine JavaScript-Anwendung. Ein einfacher HTTP-Abruf lieferte bei den getesteten Dokumentadressen das HTML-Grundgerüst statt der Dokument-Metadaten.
- Die Oberfläche bietet einen PDF-Export. Alle fünf sichtbaren Exportlinks lieferten ohne Portalsitzung keinen PDF-Inhalt, sondern eine Meldung zur abgelaufenen Sitzung. Das ist kein nachgewiesener, stabiler Maschinenabruf.
- Eine öffentlich dokumentierte API für automatisierte Dokument- oder Massenabrufe habe ich nicht gefunden. Deshalb keine Automatisierung gegen interne Endpunkte oder über Sitzungscookies. Vor einem größeren Import nach einem freigegebenen Export und dessen Nutzungsbedingungen fragen.

Amtliche Beschreibung: [Rechts- und Verwaltungsvorschriften Baden-Württemberg](https://www.landesrecht-bw.de/jportal/portal/page/fshelp.psml?cmsuri=%2Ftechnik%2Fde%2Fbsbw%2Frechts_und_verwaltungsvorschriften_bw.jsp).
