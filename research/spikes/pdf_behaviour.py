"""SPIKE ONLY: what does PDFium show, extract, or silently miss? Uses generated synthetic files only."""
import io
import json
import pathlib
import sys
import time

import numpy as np
import pikepdf
import pypdfium2 as pdfium
from pikepdf import Array, Dictionary, Name, Stream, String
from reportlab.pdfgen import canvas

corpus = pathlib.Path(sys.argv[1])
work = pathlib.Path(sys.argv[2])
work.mkdir(parents=True, exist_ok=True)
print("pypdfium2", pdfium.PYPDFIUM_INFO, "pdfium", pdfium.PDFIUM_INFO)


def dark(img, box, k, H):
    """Fraction of dark pixels in a PDF-space box (bottom-left origin)."""
    x0, y0, x1, y1 = box
    c = img[int((H - y1) * k):int((H - y0) * k), int(x0 * k):int(x1 * k)]
    return float((c < 128).mean()) if c.size else -1


# ---------------------------------------------------------------- 1. text geometry on the digital corpus
gt = json.loads((corpus / "gt.json").read_text(encoding="utf-8"))
doc = pdfium.PdfDocument(str(corpus / "digital.pdf"))
tot = cover_ok = txt_ok = 0
t = time.perf_counter()
nchars = 0
for i, page in enumerate(doc):
    tp = page.get_textpage()
    n = tp.count_chars()
    nchars += n
    H = page.get_height()
    boxes = np.array([tp.get_charbox(j, loose=True) for j in range(n)])
    text = tp.get_text_range()
    for w in gt[i]["words"]:
        if not w["e"]:
            continue
        x0, y0, x1, y1 = w["box"]
        cx, cy = (boxes[:, 0] + boxes[:, 2]) / 2, H - (boxes[:, 1] + boxes[:, 3]) / 2
        sel = (cx > x0) & (cx < x1) & (cy > y0) & (cy < y1)
        tot += 1
        if sel.any():
            b = boxes[sel]
            cover_ok += b[:, 0].min() <= x0 + 1.0 and b[:, 2].max() >= x1 - 1.0
        txt_ok += w["t"] in text
print(f"\n[1] digital text: entity words={tot} text found={txt_ok} box spans full word={cover_ok}  ({nchars} chars in {time.perf_counter() - t:.2f}s)")

# ---------------------------------------------------------------- 2. content that hides
b = io.BytesIO()
c = canvas.Canvas(b, pagesize=(595, 842))
c.setFont("Helvetica", 14)
c.drawString(72, 780, "VISIBLE-NAME ordinary text")
t_ = c.beginText(72, 740)
t_.setTextRenderMode(3)
t_.textOut("INVISIBLE-MODE3 hidden ocr layer")
c.drawText(t_)
c.setFillColorRGB(1, 1, 1)
c.drawString(72, 700, "WHITE-ON-WHITE text")
c.setFillColorRGB(0, 0, 0)
c.drawString(72, 660, "UNDER-BOX fake redaction")
c.rect(68, 654, 220, 20, fill=1)
c.drawString(700, 620, "OFF-PAGE text")
c.setFont("Helvetica", 0.4)
c.drawString(72, 600, "MICRO-TEXT half a point")
c.setFont("Helvetica", 14)
f = c.acroForm
f.textfield(name="surname", value="FORMFIELD-NAME", x=72, y=540, width=200, height=22, forceBorder=True)
c.showPage()
c.save()
pdf = pikepdf.open(io.BytesIO(b.getvalue()))
pg = pdf.pages[0]
helv = pdf.make_indirect(Dictionary(Type=Name.Font, Subtype=Name.Type1, BaseFont=Name.Helvetica))
ap = Stream(pdf, b"BT /F 14 Tf 2 6 Td (ANNOT-FREETEXT) Tj ET")
ap.Type, ap.Subtype, ap.BBox, ap.Resources = Name.XObject, Name.Form, Array([0, 0, 200, 22]), Dictionary(Font=Dictionary(F=helv))
annots = list(pg.get("/Annots", []))
annots.append(pdf.make_indirect(Dictionary(Type=Name.Annot, Subtype=Name.FreeText, Rect=Array([72, 500, 272, 522]), Contents=String("ANNOT-FREETEXT"), F=4, AP=Dictionary(N=pdf.make_indirect(ap)))))
hid = Stream(pdf, b"BT /F 14 Tf 2 6 Td (ANNOT-HIDDENFLAG) Tj ET")
hid.Type, hid.Subtype, hid.BBox, hid.Resources = Name.XObject, Name.Form, Array([0, 0, 200, 22]), Dictionary(Font=Dictionary(F=helv))
annots.append(pdf.make_indirect(Dictionary(Type=Name.Annot, Subtype=Name.FreeText, Rect=Array([72, 470, 272, 492]), Contents=String("ANNOT-HIDDENFLAG"), F=2, AP=Dictionary(N=pdf.make_indirect(hid)))))
annots.append(pdf.make_indirect(Dictionary(Type=Name.Annot, Subtype=Name.Text, Rect=Array([300, 500, 320, 520]), Contents=String("STICKY-NOTE-BODY"), F=0)))
pg.Annots = Array(annots)
ocg = pdf.make_indirect(Dictionary(Type=Name.OCG, Name=String("layer")))
pdf.Root.OCProperties = Dictionary(OCGs=Array([ocg]), D=Dictionary(OFF=Array([ocg]), Order=Array([ocg])))
pg.Resources.Properties = Dictionary(MC0=ocg)
pg.Resources.Font.FX = helv
pg.contents_add(Stream(pdf, b"/OC /MC0 BDC BT /FX 14 Tf 72 430 Td (HIDDEN-LAYER-OCG) Tj ET EMC"))
pdf.attachments["secret.txt"] = b"ATTACHMENT-NAME"
pdf.docinfo["/Author"] = "METADATA-AUTHOR"
pdf.save(work / "hidden.pdf")

for init in (False, True):
    d = pdfium.PdfDocument(str(work / "hidden.pdf"))
    if init:
        d.init_forms()
    p = d[0]
    k = 3
    img = p.render(scale=k, grayscale=True).to_numpy().squeeze()
    text = p.get_textpage().get_text_range()
    lines = {"ordinary": ("VISIBLE-NAME", (72, 776, 200, 792)), "render mode 3": ("INVISIBLE-MODE3", (72, 736, 200, 752)),
             "white on white": ("WHITE-ON-WHITE", (72, 696, 200, 712)), "under black box": ("UNDER-BOX", (72, 658, 200, 672)),
             "off page": ("OFF-PAGE", (0, 0, 0, 0)), "micro text": ("MICRO-TEXT", (72, 599, 80, 601)),
             "form field": ("FORMFIELD-NAME", (74, 542, 190, 560)), "free-text annotation": ("ANNOT-FREETEXT", (74, 504, 190, 520)),
             "hidden-flag annotation": ("ANNOT-HIDDENFLAG", (74, 474, 190, 490)), "sticky note body": ("STICKY-NOTE-BODY", (0, 0, 0, 0)),
             "hidden layer (OCG off)": ("HIDDEN-LAYER-OCG", (74, 428, 190, 444))}
    print(f"\n[2] hidden content, init_forms={init}\n    {'content':<26}{'rendered':<11}extracted as text")
    for nme, (s, box) in lines.items():
        dk = dark(img, box, k, 842)
        print(f"    {nme:<26}{'yes' if dk > 0.02 else 'NO':<11}{'yes' if s in text else 'NO'}")
    print("    attachments:", d.count_attachments(), " author metadata:", d.get_metadata_dict().get("Author"))

# ---------------------------------------------------------------- 3. rotation and crop box
b = io.BytesIO()
c = canvas.Canvas(b, pagesize=(595, 842))
c.setFont("Helvetica-Bold", 20)
c.drawString(200, 500, "TARGETNAME")
c.showPage()
c.save()
print("\n[3] mapping char boxes to rendered pixels")
for rot in (0, 90, 180, 270):
    for crop in (None, (100, 200, 500, 700)):
        q = pikepdf.open(io.BytesIO(b.getvalue()))
        q.pages[0].Rotate = rot
        if crop:
            q.pages[0].CropBox = Array(list(crop))
        s = io.BytesIO()
        q.save(s)
        d = pdfium.PdfDocument(s.getvalue())
        p = d[0]
        k = 2.0
        img = p.render(scale=k, grayscale=True).to_numpy().squeeze()
        tp = p.get_textpage()
        bx = np.array([tp.get_charbox(j, loose=True) for j in range(10)])
        box = [bx[:, 0].min(), bx[:, 1].min(), bx[:, 2].max(), bx[:, 3].max()]
        cx0, cy0, cx1, cy1 = crop or (0, 0, 595, 842)
        W, H = cx1 - cx0, cy1 - cy0

        def m(x, y):
            x, y = x - cx0, y - cy0
            return {0: (x, H - y), 90: (y, x), 180: (W - x, y), 270: (H - y, W - x)}[rot]
        (ax, ay), (bx_, by) = m(box[0], box[1]), m(box[2], box[3])
        X0, X1, Y0, Y1 = [int(round(v * k)) for v in (min(ax, bx_), max(ax, bx_), min(ay, by), max(ay, by))]
        out = img.copy()
        inside = int((img[Y0:Y1, X0:X1] < 128).sum())
        out[max(0, Y0 - 1):Y1 + 1, max(0, X0 - 1):X1 + 1] = 255
        print(f"    rotate={rot:<4}crop={'yes' if crop else 'no ':<4} img={img.shape} ink in mapped box={inside:<6} ink left outside={(out < 128).sum()}")

# ---------------------------------------------------------------- 4. damaged and awkward inputs
good = (corpus / "digital.pdf").read_bytes()
enc = io.BytesIO()
pikepdf.open(io.BytesIO(good)).save(enc, encryption=pikepdf.Encryption(owner="o", user="u"))
enc2 = io.BytesIO()
pikepdf.open(io.BytesIO(good)).save(enc2, encryption=pikepdf.Encryption(owner="o", user=""))
huge = pikepdf.open(io.BytesIO(good))
huge.pages[0].MediaBox = Array([0, 0, 200000, 200000])
hb = io.BytesIO()
huge.save(hb)
brk = pikepdf.open(io.BytesIO(good))
del brk.pages[2].obj["/Contents"]
brk.pages[3].obj["/Contents"] = Stream(brk, b"q BT /Nope 12 Tf (broken (((")
bb = io.BytesIO()
brk.save(bb)
cases = {"truncated at 60%": good[: int(len(good) * .6)], "xref destroyed": good.replace(b"startxref", b"startxxxx"), "not a PDF": b"MZ" + bytes(5000), "empty file": b"",
         "user password": enc.getvalue(), "owner password only": enc2.getvalue(), "200000pt page": hb.getvalue(), "page content missing/broken": bb.getvalue(),
         "junk before header": b"\x00" * 600 + good}
print("\n[4] damaged or awkward inputs")
for nme, data in cases.items():
    r = []
    t = time.perf_counter()
    try:
        d = pdfium.PdfDocument(data)
        r.append(f"opened, pages={len(d)}")
        ink = []
        for j in range(len(d)):
            try:
                p = d[j]
                w, h = p.get_size()
                if w * h > 2e7:
                    ink.append("oversize")
                    continue
                ink.append(int((p.render(scale=1, grayscale=True).to_numpy() < 128).sum()))
            except Exception as e:  # noqa: BLE001
                ink.append(f"{type(e).__name__}")
        r.append(f"ink per page={ink}")
    except Exception as e:  # noqa: BLE001
        r.append(f"pdfium: {type(e).__name__}: {e}")
    try:
        with pikepdf.open(io.BytesIO(data)) as q:
            r.append(f"| pikepdf ok pages={len(q.pages)} encrypted={q.is_encrypted}")
    except Exception as e:  # noqa: BLE001
        r.append(f"| pikepdf: {type(e).__name__}")
    print(f"    {nme:<28}{time.perf_counter() - t:5.2f}s  " + " ".join(r))
