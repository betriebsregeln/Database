# Für später

Offene Ideen für Betriebsregeln. Die Liste ist keine Zusage, dass eine Zuordnung bereits geprüft oder umgesetzt ist.

## Mitmachen: Stellen und Regeln prüfen

Fällt dir ein Fehler oder eine Lücke auf? Melde sie als [GitHub-Issue](https://github.com/betriebsregeln/Database/issues/new) oder schlage die Änderung als Pull Request vor.

- **Stelle prüfen:** Stimmt die Zuordnung zu FragDenStaat und Wikidata? Sind Rechtsform, Stellenart oder Überordnung belegt?
- **Regel prüfen:** Stimmen Titel, Regeltyp, Fassung, Anlagen und Geltungsbereich mit der Fundstelle überein?
- Nenne die **`bs…`- oder `r…`-ID**, das betroffene Feld und einen **öffentlichen Beleg**. Sag dazu, was offen oder unsicher ist. Bitte keine privaten Schreiben, Zugangslinks oder personenbezogenen Daten hochladen.

Änderungen werden vor der Übernahme geprüft. Siehe [Datenfelder](DATENFELDER.md) und [Importregeln](IMPORT.md).

## Offene Vorhaben

- [ ] **Hausanordnungen bei fünf nachgeordneten Stellen prüfen.** [`bs1`](Stellen/00001-00400/bs1.md), [`bs2`](Stellen/00001-00400/bs2.md), [`bs97`](Stellen/00001-00400/bs97.md), [`bs183`](Stellen/00001-00400/bs183.md), [`bs195`](Stellen/00001-00400/bs195.md). Der alte Prüfhinweis war bei allen gleich: „Hausanordnungen gelten im Ministerium, dem die Stelle untersteht, deshalb ist die Wahrscheinlichkeit hoch, dass sie hier auch gelten.“ Das ist kein Beleg für die Geltung bei einer dieser Stellen. Bis zu einem konkreten Beleg bleibt der Regeltyp dort unbekannt.

- [ ] **Änderungsvorschläge über Betriebsregeln.org noch einmal prüfen.** Sobald die Website öffentlich erreichbar ist, den Weg von einer Stelle oder Regel über den Editor bis zum GitHub-Issue unter dem eigenen Konto durchspielen. Prüfen, wie die Redaktion diese Issues als bearbeitbare Vorschläge anzeigen kann, statt sie nur separat aufzulisten. Vorschläge sollen mit Datensatz-ID, betroffenem Feld, Begründung und öffentlicher Fundstelle zur Prüfung vorliegen. Die Datenbank erst nach redaktioneller Freigabe ändern (Vier-Augen-Prinzip).

- [ ] **Münchner Stadtgesellschaften bei FragDenStaat ergänzen.** Für alle 19 [direkt vollständig städtischen GmbHs und gGmbHs](https://stadt.muenchen.de/infos/unternehmensbeteiligungen.html) soll es ein eigenes Profil geben. [Stadtwerke München](https://fragdenstaat.de/behoerde/17414/stadtwerke-munchen-swm/) und [Münchner Wohnen](https://fragdenstaat.de/behoerde/52062/muenchener-wohnen/) haben eins; für die München Klinik sind bisher nur Standortprofile bestätigt. MGH und die Betriebsgesellschaft des Deutschen Theaters sind schon vorgeschlagen.

- [ ] **Münchner Informationsfreiheitssatzung in Betriebsregeln zuordnen.** Stadtverwaltung, Eigenbetriebe und GmbHs bzw. gGmbHs mit der Stadt als direkter Alleingesellschafterin prüfen. Die [Münchner Satzung](https://stadt.muenchen.de/rathaus/stadtrecht/vorschrift/38/version1/0.html) als eigene Transparenzvorschrift führen, nicht als Bundes-IFG.

- [ ] **Rechtsformen erkennen und Wikidata-Vorschläge machen.** Ein Skript soll Namenszusätze wie GmbH, gGmbH, AG, eG und GmbH & Co. KG erkennen und als Kandidaten behandeln. Testfall: [radio.de GmbH (bs61603)](Stellen/61601-62000/bs61603.md) / [Wikidata Q140518410](https://www.wikidata.org/wiki/Q140518410). Vor einem Vorschlag für [Rechtsform (P1454)](https://www.wikidata.org/wiki/Property:P1454) die juristische Person anhand des offiziellen Impressums und, wenn nötig, eines Registerbelegs bestätigen. Vorschlag mit Quelle, Abrufdatum und Unsicherheit in die Redaktion geben. Nicht automatisch auf Wikidata schreiben; Namenszusätze sind kein Beleg für Eigentum oder Stellenart.

- [ ] **Stellenart, Organisation und Beteiligungen getrennt speichern.** Stellenart ([P31](https://www.wikidata.org/wiki/Property:P31)) beantwortet „Was ist das?“, etwa Behörde, Eigenbetrieb oder öffentliches Unternehmen. Rechtsform ([P1454](https://www.wikidata.org/wiki/Property:P1454)) beantwortet „Wie ist es rechtlich organisiert?“, etwa GmbH oder AöR. Organisatorische Überordnung ([P749](https://www.wikidata.org/wiki/Property:P749)) und Aufsicht ([P797](https://www.wikidata.org/wiki/Property:P797)) sind eigene Beziehungen. Eigentum ([P127](https://www.wikidata.org/wiki/Property:P127)) als Liste direkter Beteiligungen führen: Eigentümer-ID, Kapitalanteil in Prozent, ggf. abweichender Stimmrechtsanteil, Stand oder Gültigkeitszeitraum und Fundstelle. Unbekannte Anteile offenlassen. Indirekte Beteiligungen als Kette oder ausdrücklich als berechneten Wert anzeigen, nicht als direkte Beteiligung speichern. Für Prozentwerte eignen sich amtliche Beteiligungsberichte, Gesellschafterlisten oder Jahresberichte; das Impressum belegt vor allem Identität und Rechtsform. Transparenzpflicht und `gilt_fuer` bleiben separat und werden nicht aus Beteiligungen abgeleitet.

- [ ] **Kostenlose, aktuelle Unternehmensdaten prüfen.** Sobald das Projekt öffentlich erreichbar ist, bei der [Servicestelle Registerportal](https://www.handelsregister.de/rp_web/information/welcome.xhtml), [North Data](https://www.northdata.de/_data) und [OpenCorporates](https://opencorporates.com/contact/) nach einem kostenlosen Gesamtexport der aktiven HRA- und HRB-Einträge aus allen 16 Ländern fragen. Benötigt werden Firmenname, Sitz, Registergericht, Registerart, Registernummer und Datenstand, keine Personenangaben oder Registerdokumente. Vor dem Import Abdeckung, Aktualisierung und Erlaubnis zur Veröffentlichung auf der Website und gegebenenfalls im öffentlichen GitHub-Repo schriftlich klären. Der [offene Altbestand](https://offeneregister.de/daten/) ersetzt keinen aktuellen Gesamtexport. Kein Kauf und kein Scraping auf Verdacht. Die geplante Domain nicht als bereits erreichbar angeben.

- [ ] **§ 93 Hamburgisches Beamtengesetz prüfen.** [Landesrecht Hamburg: § 93 HmbBG – Beteiligung der Spitzenorganisationen der Gewerkschaften und Berufsverbände](https://www.landesrecht-hamburg.de/bsha/document/jlr-NNLHH00006378NN00000000221#/search). Prüfen, welche veröffentlichten Regelungen oder Unterlagen daraus für Betriebsregeln relevant sind. Nicht mit § 93 HmbPersVG gleichsetzen.

- [ ] **Hamburger Dienstvereinbarungen beim dbb abgleichen.** Die [Übersicht zu §§ 93/94 beim dbb hamburg](https://www.dbb-hamburg.de/service-leistungen/93/94-dienstvereinbarungen) mit dem Bestand vergleichen. Fehlende Vereinbarungen und neuere Fassungen anhand der Originale prüfen; die historische Rechtsgrundlage und heutige Geltung getrennt erfassen.

- [ ] **TV-L und veröffentlichte Änderungen bei der TdL abgleichen.** Die [TV-L-Sammlung der Tarifgemeinschaft deutscher Länder](https://www.tdl-online.de/tarifvertraege/tv-l) mit dem Bestand vergleichen. Relevante Fassungen, Änderungstarifverträge und Anlagen einzeln prüfen. Eine konkrete Stellenzuordnung nur übernehmen, wenn sie separat belegt ist.
