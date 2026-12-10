"""Technisches Test-Setup für das vor der Gruppen-Umstellung gültige Schema."""
import re

from datenfelder import feldschema


def klassischer_stand(text):
    """Erzeuge die alte Feldliste unabhängig vom Tabellenlayout der Referenz."""
    schema = feldschema(text)
    additions = {
        "Betriebsregel": {
            "gilt_fuer.stellen_id", "gilt_fuer.begruendung", "gilt_fuer.fundstelle",
            "gilt_fuer.weitere_fundstellen", "titelquelle.url", "titelquelle.fundstelle",
            "titelquelle.art", "geltung_bestaetigt_quelle", "fundstelle_inkrafttreten",
            "regeltyp_beleg.quelle", "regeltyp_beleg.art", "regeltyp_beleg.rechtsgrundlage",
            "regeltyp_sicherheit", "gruppen_id",
        },
        "Stelle": {
            "hat_regeltypen.quelle", "hat_regeltypen.bemerkung",
            "namenslisten.*.nachweise.*.quelle", "namenslisten.*.nachweise.*.bemerkung",
        },
        "Gruppe": {"uebergeordnet_stellen_id", "quellen"},
    }
    remove = {
        "Betriebsregel": {"gilt_fuer", "gilt_nicht_fuer"},
        "Gruppe": {"stellen_ids", "teilgruppe_von"},
    }
    for typ, paths in schema.items():
        leaves = {".".join(p) for p in paths if not any(
            len(other) > len(p) and other[:len(p)] == p for other in paths)}
        leaves = (leaves | additions.get(typ, set())) - remove.get(typ, set())
        leaves.discard("feldbelege.bemerkung")
        belege = {"feldbelege.felder", "feldbelege.fundstelle", "feldbelege.abrufdatum"}
        fields = sorted(leaves - belege, key=lambda x: (x not in ("dokument_id", "gruppen_id"), x))
        row = lambda keys: "| " + ", ".join(f"{chr(96)}{k}{chr(96)}" for k in keys) + " | Testfeld |"
        title = f"### Feldpfade: {typ}"
        rows = [row(fields)]
        if leaves & belege:
            rows.append(row([field for field in ("feldbelege.felder", "feldbelege.fundstelle",
                                                  "feldbelege.abrufdatum") if field in leaves]))
        pattern = rf"^{re.escape(title)}[ \t]*\n.*?(?=^#{{1,3}} |\Z)"
        # Markdown-Zeilen für den echten Schema-Parser; Zusatzprosa ist kein Testinput.
        text = re.sub(pattern, lambda _: title + "\n" + "\n".join(rows) + "\n\n",
                      text, flags=re.M | re.S)
    return text
