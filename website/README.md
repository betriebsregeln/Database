# Betriebsregeln

Diese Website ist eine statische Suchvorschau der öffentlichen Datenbank. Der Index wird aus dem Stand von `main` beim Build erstellt; offene Pull Requests werden nicht einbezogen. Die Revision und die Zahl der Stellen und Regeln erscheinen im Suchergebnis-Footer.

## GitHub Pages

Der Workflow `website-pr-check.yml` testet und baut die Website für jeden Pull Request gegen `main`, ohne etwas zu veröffentlichen. `website-pages.yml` wiederholt diese Tests nach Änderungen auf `main` und veröffentlicht anschließend. Vor dem ersten Deployment muss ein Repository-Admin einmalig unter **Settings → Pages → Build and deployment → Source** „GitHub Actions“ auswählen. Der Suchindex enthält eine begrenzte öffentliche Projektion; Volltexte und interne Felder werden nicht indiziert. Regel-Detailseiten werden als statische Routen erzeugt, sodass beispielsweise `/r42` auch auf GitHub Pages erreichbar ist.

Die Pages-Adresse kann nach dem ersten erfolgreichen Deployment im Repository unter **Settings → Pages** abgerufen werden. Eine spätere eigene Domain wie `betriebsregeln.org` wird dort hinterlegt; nach Kauf der Domain müssen außerdem die passenden DNS-Einträge beim Domainanbieter gesetzt werden. Die Seitenstruktur verwendet relative Links und unterstützt sowohl die Projektadresse als auch eine Domain am Root-Pfad.

## Lokal bauen und testen

Voraussetzungen: Python 3, Node.js und PyYAML 6.0.2.

```sh
python3 -m pip install PyYAML==6.0.2
python3 -m unittest discover -s . -p 'test_*.py'
cp -R source/. dist/
python3 build-index.py .. "$(git -C .. rev-parse HEAD)"
python3 build_pages_routes.py dist
node --test
```

Der Index enthält keine Volltexte. Die Suche und Sortierung verwenden nur die freigegebenen öffentlichen Felder. Regelzuordnungen berücksichtigen belegte Stellenbezüge, belegte Stellen-Regeltyp-Zuordnungen und belegte Ausnahmen; Bereitstellung oder bloße Hierarchie werden nicht als Zuordnung interpretiert. Änderungshistorien werden erst nach Klick von GitHub geladen.
