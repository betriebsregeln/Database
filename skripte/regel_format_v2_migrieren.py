#!/usr/bin/env python3
"""Bereitet alte Betriebsregeln für V2 vor, ohne den Bestand zu überschreiben."""
import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import yaml

from datenfelder import altformat_schema, pruefschema_datei
from neue_regeln import KATEGORIEN, Formatfehler, ist_beleg_url, lesen_md, typen_aus_tabelle
from schema_v2 import SCHEMA_V2, format_v2, pruefen_v2, schema_laden

REGEL = re.compile(r"r[1-9][0-9]*")
STELLE = re.compile(r"bs[1-9][0-9]*")
ROHDATUM = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
URL = re.compile(r"https?://[^\s<>\])]+")
UNBEKANNT = {"unbekannt", "ungeprüft", "ungeprueft", "nicht geprüft"}
TYP_IM_TITEL = {"hamburger_regelung_paragraf_93": r"(?<!\d)§\s*93\b",
                 "verhaltenskodex": r"\b(?:verhaltenskodex|code of conduct)\b"}


class Blockiert(ValueError):
    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


def obj(x):
    return x if isinstance(x,dict) else {}


def liste(x):
    return x if isinstance(x,list) else []


def text(x):
    return x.strip() if isinstance(x,str) else ""


def datum(x, abruf=False):
    if type(x) is date:
        x=x.isoformat()
    if not isinstance(x,str) or not ROHDATUM.fullmatch(x):
        return None
    try:
        if abruf and date.fromisoformat(x)>date.today():
            return None
        date.fromisoformat(x)
        return x
    except ValueError:
        return None


def public_url(x, *, vorschau=False):
    if not ist_beleg_url(x):
        return None
    p=urlsplit(x)
    if (re.search(r"/(?:account|accounts)/",p.path,re.I)
        or any(re.search(r"token|secret|signature|auth|password",k,re.I) for k,_ in parse_qsl(p.query))):
        return None
    if vorschau and (p.hostname in {"media.fragdenstaat.de","cdn.frag-den-staat.de"}
        or p.hostname in {"fragdenstaat.de","www.fragdenstaat.de"} and p.path.startswith("/files/")):
        return None
    return x


def beleg(url, tag, note, *, vorschau=False):
    source=public_url(url,vorschau=vorschau)
    if not source or not text(note):
        return None
    read=datum(tag,abruf=True)
    return {"fundstelle":source, **({"abrufdatum":read} if read else {}), "bemerkung":text(note)}


def zweiter_beleg(meta, field, fallback=None):
    for proof in liste(meta.get("feldbelege")):
        r=obj(proof)
        if field in liste(r.get("felder")):
            ergebnis=beleg(r.get("fundstelle"), r.get("abrufdatum"), r.get("bemerkung"))
            if ergebnis:
                return ergebnis
    return fallback


def zum_feld(target, field, value, proof):
    if value is not None and proof:
        target[field]=value
        target.update({f"{field}.{k}":v for k,v in proof.items()})


def typ_im_titel(typ, titel):
    regex=TYP_IM_TITEL.get(typ,r"\b"+re.escape(typ.replace("_"," ")) + r"\b")
    return bool(re.search(regex,titel,re.I))


def bekannte_stellen(root):
    stellen, aliases = {}, defaultdict(list)
    for path in (root/"Stellen").rglob("bs*.md"):
        if not STELLE.fullmatch(path.stem) or path.is_symlink():
            continue
        try:
            # Frontmatter-Parser teilt zugleich ein Markdown-Ende ohne Text ab.
            row,_=lesen_md(path.read_bytes().decode("utf-8"))
        except (ValueError,OSError,yaml.YAMLError):
            continue
        if row.get("stellen_id")!=path.stem:
            continue
        if path.stem in stellen:
            stellen[path.stem]=None
        else:
            stellen[path.stem]=row
        key=obj(row.get("fragdenstaat")).get("id",row.get("fragdenstaat_id"))
        if re.fullmatch(r"[1-9][0-9]*",str(key)):
            aliases[str(key)].append(path.stem)
    return stellen,{k:v[0] for k,v in aliases.items() if len(v)==1 and stellen.get(v[0])}


def dateikopie(rule_dir, value):
    if not isinstance(value,str):
        return None
    m=re.fullmatch(r"(?:\./)?(?:dokumente/)?([^/\\\x00-\x1f]+\.pdf)",value,re.I)
    if m:
        file=rule_dir/"dokumente"/m[1]
        if file.is_file() and not file.is_symlink() and not file.parent.is_symlink():
            return m[1]
    return None


def umstellen(meta, body, folder, stellen, aliases, mapping):
    typ,titel=text(meta.get("regeltyp")),text(meta.get("titel"))
    reserved={"dokument_id"}
    out={"dokument_id":meta["dokument_id"]}
    notes=[]
    if not titel:
        raise Blockiert("titel_fehlt","Titel fehlt.")
    if not typ:
        # Nur eine ausdrückliche Dokumentart am Beginn des belegten Titels;
        # ein Verweis wie „Ergänzung zur Dienstvereinbarung“ reicht nicht.
        options=[k for k in mapping if k not in TYP_IM_TITEL and
                 re.match(r"^"+re.escape(k.replace("_"," "))+r"\b",titel,re.I)]
        if len(options)==1:
            typ=options[0]
    if typ not in mapping:
        raise Blockiert("regeltyp_fehlt_oder_unbekannt","Kein belegbarer oder dokumentierter Regeltyp.")
    if mapping[typ]!=KATEGORIEN[folder.parent.name]:
        raise Blockiert("ablage_unklar","Der Regeltyp passt nicht zur Ablage.")
    t=obj(meta.get("titelquelle"))
    orig=beleg(meta.get("original"),meta.get("original_abrufdatum"),
               "Im Bestand verlinktes Original der erfassten Fassung.",vorschau=True)
    tb=zweiter_beleg(meta,"titel",beleg(t.get("url") or t.get("fundstelle"),
           t.get("abrufdatum") or t.get("abgerufen_am"),
           "Titelnachweis aus der vorhandenen Quelle.") or orig)
    if not tb:
        raise Blockiert("titelbeleg_fehlt","Keine übernehmbare öffentliche Titelfundstelle.")
    zum_feld(out,"titel",titel,tb);reserved.add("titel")
    rt=obj(meta.get("regeltyp_beleg"))
    rb=zweiter_beleg(meta,"regeltyp",beleg(rt.get("quelle"),rt.get("abrufdatum") or rt.get("abgerufen_am"),
                                          "Regeltypbeleg aus dem Bestandsdatensatz.")
                    or (orig if rt.get("art")=="dokument" else None))
    if not rb and typ_im_titel(typ,titel):
        rb={**tb,"bemerkung":"Der belegte Titel nennt den Regeltyp."}
    if not rb:
        raise Blockiert("regeltypbeleg_fehlt","Kein Beleg für den konkreten Regeltyp; nicht aus der Kategorie geraten.")
    zum_feld(out,"regeltyp",typ,rb);reserved.add("regeltyp")
    if meta.get("regeltyp_sicherheit")=="unsicher" and not typ_im_titel(typ,titel):
        raise Blockiert("regeltyp_unsicher","Alter Typ als unsicher markiert; Beleg im Vier-Augen-Prinzip prüfen.")

    def sid(x):
        nr=str(x)
        y=nr if STELLE.fullmatch(nr) else aliases.get(nr)
        return y if y and stellen.get(y) else None

    def scopes(key):
        raw=meta.get(key)
        if raw is None:
            return []
        if not isinstance(raw,list):
            raise Blockiert("geltung_unklar",f"{key} ist keine Liste.")
        result=[]
        for i,item in enumerate(raw,1):
            row=obj(item)
            raw_id=row.get("stellen_id") or row.get("fragdenstaat_id") or (item if isinstance(item,str) else None)
            target=sid(raw_id)
            if not target:
                raise Blockiert("geltung_unklar",f"{key}[{i}]: Stelle nicht eindeutig; keine automatische Geltung ableiten.")
            proof=zweiter_beleg(meta,f"{key}[{i}]",zweiter_beleg(meta,f"{key}[{i}].stellen_id"))
            if not proof and row:
                source=text(row.get("fundstelle"))
                note=text(row.get("begruendung")) or text(row.get("bemerkung"))
                hint=text(row.get("hinweis"))
                if not note and not (source and not URL.search(source)):
                    raise Blockiert("geltungsbeleg_fehlt",f"{key}[{i}]: Keine belegte Begründung zur Stelle.")
                # Ein Listeneintrag nur als Titelbeleg genügt nicht für die Geltung.
                if re.search(r"nicht (?:geprüft|bestätigt|belegt)|ungeklärt",note,re.I):
                    raise Blockiert("geltungsbeleg_unklar",f"{key}[{i}]: Geltung in der alten Begründung nicht bestätigt.")
                if re.search(r"namensliste|titelliste",note,re.I) and not re.search(r"gilt|geltungsbereich",note,re.I):
                    if key=="gilt_fuer" and not meta.get("gilt_nicht_fuer"):
                        notes.append(f"{key}[{i}]: Titelliste nicht als Geltungsbeleg übernommen.")
                        continue
                    raise Blockiert("geltungsbeleg_unklar",f"{key}[{i}]: Titelliste ist kein Geltungsbeleg.")
                value=public_url(source) or next((public_url(u) for u in liste(row.get("fundstellen")) if public_url(u)),None)
                place_note=" ".join(x for x in (source if source!=value else "",note,hint) if x)
                if value:
                    proof=beleg(value,row.get("abrufdatum"),place_note)
                elif orig and source and not URL.search(source):
                    proof={**orig,"bemerkung":place_note}
            if not proof:
                raise Blockiert("geltungsbeleg_fehlt",f"{key}[{i}]: Beleg für diese Stelle fehlt.")
            result.append({"stellen_id":target,**proof})
        if len({x["stellen_id"] for x in result})!=len(result):
            raise Blockiert("geltung_doppelt",f"{key}: mehrere Altzuordnungen zur selben Stelle.")
        return result

    for k in ("gilt_fuer","gilt_nicht_fuer"):
        rows=scopes(k)
        if rows:
            out[k]=rows
            reserved.add(k)

    prov=sid(meta.get("bereitgestellt_von"))
    source_prov=zweiter_beleg(meta,"bereitgestellt_von",beleg(meta.get("freigabequelle"),None,
                         "Bereitstellende Stelle laut dokumentierter Freigabe."))
    zum_feld(out,"bereitgestellt_von",prov,source_prov)
    if "bereitgestellt_von" in out: reserved.add("bereitgestellt_von")
    for k in ("sprache","unterzeichnet_am","inkrafttreten","gueltig_bis","heutige_geltung"):
        raw=meta.get(k)
        val=datum(raw) if k in {"unterzeichnet_am","inkrafttreten","gueltig_bis"} else text(raw)
        if not val or val.lower() in UNBEKANNT:
            continue
        fallback=None
        if orig and k=="sprache" and meta.get("haupttext_status") in {"transkribiert","teilweise_transkribiert"} and body.strip():
            fallback={**orig,"bemerkung":"Sprache des vorhandenen Markdown-Volltexts laut Bestand."}
        if orig and k in {"inkrafttreten","gueltig_bis","unterzeichnet_am"}:
            loc=text(meta.get("fundstelle_"+k))
            if loc:
                fallback={**orig,"bemerkung":"Dokumentstelle laut Bestandsnachweis: "+loc}
        zum_feld(out,k,val,zweiter_beleg(meta,k,fallback))
        if k in out: reserved.add(k)

    status=meta.get("haupttext_status")
    if status in {"transkribiert","teilweise_transkribiert"}:
        if not body.strip() or not orig:
            raise Blockiert("volltext_unklar","Transkriptionsstatus gesetzt, aber Text oder Originalfundstelle fehlt.")
        out["volltext.transkriptionsstatus"]="vollstaendig" if status=="transkribiert" else "teilweise"
    else:
        out["volltext.transkriptionsstatus"]="nicht_transkribiert"
    if orig:
        out.update({"volltext."+k:v for k,v in orig.items()})
        reserved.add("original")
    if copy:=dateikopie(folder,obj(meta.get("volltext")).get("link_zum_dokument_im_repo")):
        out["volltext.link_zum_dokument_im_repo"]=copy
    if meta.get("anlagen") is not None and not isinstance(meta.get("anlagen"),list):
        raise Blockiert("anlagen_unklar","Alte Anlagen sind keine Liste.")
    for i,raw in enumerate(liste(meta.get("anlagen")),1):
        a=obj(raw)
        name=text(a.get("bezeichnung")) or text(a.get("name"))
        if not name:
            raise Blockiert("anlage_ohne_bezeichnung",f"Anlage {i}: Keine übernehmbare Bezeichnung.")
        nr=str(a.get("nummer") or "").strip()
        label=f"Anlage {nr}: {name}" if nr and not name.lower().startswith("anlage ") else name
        row={"bezeichnung":label}
        astatus=a.get("status")
        row["transkriptionsstatus"]={"transkribiert":"vollstaendig","teilweise_transkribiert":"teilweise"}.get(astatus,"nicht_transkribiert")
        proof=zweiter_beleg(meta,f"anlagen[{i}].quelle",beleg(a.get("quelle") or a.get("fundstelle"),
              a.get("abrufdatum") or a.get("abgerufen_am"),
              text(a.get("bemerkung")) or ("Im Bestand als Transkription geführt." if astatus=="transkribiert" else "Originalanlage laut Bestandslink."),vorschau=True))
        if proof and public_url(proof["fundstelle"],vorschau=True):
            row.update(proof)
        elif row["transkriptionsstatus"]!="nicht_transkribiert" or a.get("quelle"):
            raise Blockiert("anlagenbeleg_fehlt",f"Anlage {i}: Keine übernehmbare Originalfundstelle.")
        elif note:=text(a.get("bemerkung")):
            row["bemerkung"]=note
        if copy:=dateikopie(folder,a.get("link_zum_dokument_im_repo")):
            row["link_zum_dokument_im_repo"]=copy
        out.setdefault("anlagen",[]).append(row)
        reserved.add("anlagen")
    topics=list(dict.fromkeys(x for y in liste(meta.get("verwandte_themen",meta.get("themen"))) if (x:=text(y))))
    if topics:
        out["verwandte_themen"]=topics
        reserved.add("themen")
        reserved.add("verwandte_themen")
    notes.extend(sorted(k for k in meta if isinstance(k,str) and k not in reserved and meta[k] not in (None,[],{})))
    return out, notes


def durchlauf(root, output=None, ids=()):
    schema=schema_laden((root/SCHEMA_V2).read_text(encoding="utf-8"))
    alt=altformat_schema(schema)
    legacy_schema=alt[1] if alt else typen_aus_tabelle(pruefschema_datei(root).read_text(encoding="utf-8"))
    mapping={**legacy_schema,**schema.get("typen_ergaenzung",{})}
    selected=set(ids)
    paths=sorted(p for k in KATEGORIEN for p in (root/k).glob("*/dokument.md"))
    known=Counter(p.parent.name for p in paths)
    stellen,aliases=bekannte_stellen(root)
    rows=[]
    for p in paths:
        rid=p.parent.name
        if selected and rid not in selected:
            continue
        path=p.relative_to(root).as_posix()
        try:
            if p.is_symlink() or p.parent.is_symlink():
                raise Blockiert("symlink","Keine verlinkten Eingabedateien migrieren.")
            if not REGEL.fullmatch(rid) or known[rid]!=1:
                raise Blockiert("id_unklar","Keine eindeutige r-ID.")
            raw=p.read_bytes().decode("utf-8")
            old, marker=lesen_md(raw)
            if old.get("dokument_id")!=rid:
                raise Blockiert("id_unklar","Regel-ID und Ordnername weichen ab.")
            current=format_v2(old,"regel")
            new,notes=(old,[]) if current else umstellen(old,marker[2],p.parent,stellen,aliases,mapping)
            pruefen_v2(new,old,"regel",schema,mapping,url_ok=lambda x:bool(public_url(x)),
                       stelle_ok=lambda x:bool(stellen.get(x)),regel_ok=lambda x:known[x]==1,
                       read_stelle=lambda x:stellen.get(x) or {})
            if current:
                rows.append({"regel":rid,"datei":path,"status":"bereits_konform"})
                continue
            if output:
                newline="\r\n" if raw.startswith("---\r\n") else "\n"
                head=yaml.safe_dump(new,sort_keys=False,allow_unicode=True,width=120).replace("\n",newline)
                # Auch ein fehlender Zeilenumbruch nach dem abschließenden --- bleibt erhalten.
                result="---"+newline+head+"---"+raw[marker.end(1)+len(newline)+3:]
                check, tail=lesen_md(result)
                if check!=new or tail[2]!=marker[2]:
                    raise Blockiert("text_geaendert","Markdown-Text wäre nicht unverändert.")
                write=output/path
                write.parent.mkdir(parents=True,exist_ok=True)
                write.write_bytes(result.encode("utf-8"))
            rows.append({"regel":rid,"datei":path,"status":"migrierbar","altfelder_nicht_1zu1_uebernommen":notes})
        except Blockiert as exc:
            rows.append({"regel":rid,"datei":path,"status":"offen","grund":exc.code,"hinweis":str(exc)})
        except (Formatfehler,ValueError,TypeError,KeyError,OSError,yaml.YAMLError) as exc:
            rows.append({"regel":rid,"datei":path,"status":"offen","grund":"pruefung","hinweis":str(exc)})
    missing=selected-{row["regel"] for row in rows}
    for rid in sorted(missing):
        rows.append({"regel":rid,"status":"offen","grund":"nicht_gefunden"})
    return {"anzahl":len(rows),"status":dict(Counter(r["status"] for r in rows)),
            "gruende":dict(Counter(r["grund"] for r in rows if "grund" in r)),"regeln":rows}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,default=Path.cwd(),help="Sauberer Checkout oder Archiv")
    parser.add_argument("--id",action="append",default=[],help="Nur diese r-ID prüfen (wiederholbar)")
    parser.add_argument("--ausgabe",type=Path,help="Explizit neue Dateien in einen leeren Ordner außerhalb des Repos schreiben")
    args=parser.parse_args()
    root=args.repo.resolve()
    out=args.ausgabe.resolve() if args.ausgabe else None
    if out:
        if out==root or root in out.parents or (out.exists() and (not out.is_dir() or any(out.iterdir()))):
            parser.error("--ausgabe muss ein neuer oder leerer Ordner außerhalb des Quellbestands sein.")
        out.mkdir(parents=True,exist_ok=True)
    result=durchlauf(root,out,args.id)
    report=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if out:
        (out/"MIGRATIONSBERICHT.json").write_text(report,encoding="utf-8")
    print(report,end="")


if __name__=="__main__":
    main()
