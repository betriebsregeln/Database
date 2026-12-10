"""Technisches Test-Setup für das vor der Gruppen-Umstellung gültige Schema."""

def klassischer_stand(text):
    return (text.replace(", `feldbelege.bemerkung`", "")
            .replace("`gilt_fuer`, `gilt_nicht_fuer`",
                     "`gilt_fuer.stellen_id`, `gilt_fuer.begruendung`, `gilt_fuer.fundstelle`, `gilt_fuer.weitere_fundstellen`")
            .replace("`stellen_ids`, `teilgruppe_von`", "`uebergeordnet_stellen_id`")
            .replace("`titelquelle.art`,", "`titelquelle.url`, `titelquelle.fundstelle`, `titelquelle.art`,")
            .replace("`geltung_bestaetigt_am`, `heutige_geltung`",
                     "`geltung_bestaetigt_am`, `geltung_bestaetigt_quelle`, `fundstelle_inkrafttreten`, `heutige_geltung`"))
