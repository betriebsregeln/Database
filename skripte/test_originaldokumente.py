from hashlib import sha256
from pathlib import Path, PurePosixPath
import json
import tempfile
import unittest

from neue_regeln import Formatfehler, originaldokumente_pruefen, pdf_fundstelle
from datenfelder import feldschema, felder_pruefen

PDF = b"%PDF-1.4\n%%EOF\n"
REPO_ROOT = Path(__file__).resolve().parents[1]
FOLDER = PurePosixPath("Vereinbarungen/r123")
MD = FOLDER / "dokument.md"
MAIN = FOLDER / "Originaldokumente/hauptdokument.pdf"
ANLAGE = FOLDER / "Originaldokumente/anlage-01.pdf"
PUBLIC = "https://example.org/quelle.pdf"
LICENSE = "https://example.org/lizenz"
ENTRY = {"datei": "Originaldokumente/hauptdokument.pdf", "rolle": "hauptdokument",
         "sha256": sha256(PDF).hexdigest(), "freigabequelle": LICENSE}


class OriginaldokumenteTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / MAIN.parent).mkdir(parents=True)
        (self.root / MAIN).write_bytes(PDF)

    def meta(self, **kw):
        d = {"original": PUBLIC, "originaldokumente": [ENTRY], **kw}
        (self.root / MD).write_text("---\n"+json.dumps(d)+"\n---\n", encoding="utf-8")
        return d

    def test_hauptdokument_und_schema(self):
        d = self.meta()
        originaldokumente_pruefen(self.root, FOLDER, {MD, MAIN}, {MD, MAIN})
        felder_pruefen(d, {}, feldschema((REPO_ROOT / "DATENFELDER.md").read_text(
            encoding="utf-8"))["Betriebsregel"])

    def test_freigegebene_formelle_anlage(self):
        self.meta(anlagen=[{"nummer":"1", "status":"nur_verlinkt", "quelle":PUBLIC}],
                  originaldokumente=[ENTRY, {**ENTRY, "datei":"Originaldokumente/anlage-01.pdf",
                                           "rolle":"anlage", "anlagen_nummer":"1"}])
        (self.root / ANLAGE).write_bytes(PDF)
        originaldokumente_pruefen(self.root, FOLDER, {MD, MAIN, ANLAGE}, {MD, ANLAGE})

    def test_unbelegte_oder_falsch_benannte_pdf_blockieren(self):
        self.meta(originaldokumente=[])
        with self.assertRaises(Formatfehler):
            originaldokumente_pruefen(self.root, FOLDER, {MD, MAIN}, {MAIN})
        badpath=FOLDER/"anlage-01.pdf"
        with self.assertRaises(Formatfehler):
            originaldokumente_pruefen(self.root, FOLDER, {MD, badpath}, {badpath})

    def test_geloeschte_datei_mit_beibehaltenem_verweis_blockieren(self):
        self.meta()
        with self.assertRaises(Formatfehler):
            originaldokumente_pruefen(self.root, FOLDER, {MD}, {MAIN})

    def test_austausch_ohne_neuen_fingerabdruck_blockieren(self):
        self.meta()
        (self.root / MAIN).write_bytes(b"%PDF-1.7\n%%EOF\n")
        with self.assertRaises(Formatfehler):
            originaldokumente_pruefen(self.root, FOLDER, {MD, MAIN}, {MAIN})

    def test_nicht_offizielle_pdf_endpunkte_ablehnen(self):
        self.assertFalse(pdf_fundstelle("https://www.igmetall.de/aktive/tarif-und-branche/tarifindex"))
        self.assertFalse(pdf_fundstelle("https://example.org/x?sess%69on=abc"))
        self.assertFalse(pdf_fundstelle("https://media.frag-den-staat.de/x.pdf", vorschau=True))
        self.assertTrue(pdf_fundstelle("https://fragdenstaat.de/anfrage/abc/123/anhang/doc.pdf",
                                       vorschau=True))
