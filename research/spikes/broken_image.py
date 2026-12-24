"""SPIKE ONLY: when a picture on a page is damaged, does PDFium say so, and what else would notice?

Builds one-page PDFs in memory, each with a good line of text and one damaged picture, and draws them.
The halves show dark pixels drawn, compared with the good picture. Shade is 0 for black and 255 for white.
"""
import ctypes, io, sys, warnings, zlib
import cv2, numpy as np, pikepdf, pypdfium2 as pdfium, pypdfium2.raw as C
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8"); warnings.simplefilter("ignore"); rng = np.random.default_rng(4)
W, H = 1000, 400; im = np.full((H, W), 255, np.uint8)
for k in range(5): cv2.putText(im, f"Invented sentence number {k}", (20, 60 + 75 * k), cv2.FONT_HERSHEY_SIMPLEX, 1.8, 0, 4)
jpg = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes(); jp2 = cv2.imencode(".jp2", im)
fl = zlib.compress(im.tobytes()); junk = rng.bytes(6000)
def mid(b): b = bytearray(b); n = len(b) // 2; b[n:n + 60] = rng.bytes(60).replace(b"\xff", b"\x11"); return bytes(b)
D, F = "/DCTDecode", "/FlateDecode"
CASES = {"good JPEG": (jpg, D, {}), "JPEG cut in half": (jpg[:len(jpg) // 2], D, {}), "JPEG damaged in the middle": (mid(jpg), D, {}), "JPEG replaced by junk": (junk, D, {}),
    "good Flate": (fl, F, {}), "Flate cut in half": (fl[:len(fl) // 2], F, {}), "Flate damaged in the middle": (mid(fl), F, {}), "plain data too short": (im.tobytes()[:W * H // 2], None, {}),
    "unknown filter": (jpg, "/InventedDecode", {}), "JPEG 2000 junk": (junk, "/JPXDecode", {}), "JBIG2 junk": (junk, "/JBIG2Decode", {"/BitsPerComponent": 1}), "fax junk": (junk, "/CCITTFaxDecode", {"/BitsPerComponent": 1}),
    "unknown colour type": (fl, F, {"/ColorSpace": pikepdf.Name("/Invented")}), "picture missing from file": (None, None, {})}
def build(data, flt, extra):
    p = pikepdf.new(); p.add_blank_page(page_size=(595, 842)); pg = p.pages[0]; res = pikepdf.Dictionary(Font=pikepdf.Dictionary(F1=pikepdf.Dictionary(Type=pikepdf.Name.Font, Subtype=pikepdf.Name.Type1, BaseFont=pikepdf.Name.Helvetica)), XObject=pikepdf.Dictionary())
    if data is not None:
        s = pikepdf.Stream(p, data); s.stream_dict = pikepdf.Dictionary({"/Type": pikepdf.Name.XObject, "/Subtype": pikepdf.Name.Image, "/Width": W, "/Height": H, "/BitsPerComponent": 8, "/ColorSpace": pikepdf.Name.DeviceGray} | ({"/Filter": pikepdf.Name(flt)} if flt else {}) | extra); s.write(data, filter=pikepdf.Name(flt) if flt else None); res.XObject["/I"] = p.make_indirect(s)
    pg.Resources = res; pg.Contents = pikepdf.Stream(p, b"BT /F1 14 Tf 50 780 Td (A normal line of text) Tj ET q 500 0 0 200 50 500 cm /I Do Q"); b = io.BytesIO(); p.save(b, stream_decode_level=pikepdf.StreamDecodeLevel.none, compress_streams=False); return b.getvalue()
def strict(data):
    try: i = Image.open(io.BytesIO(data)); i.load(); return "accepts"
    except Exception: return "rejects"
print(f"{'case':<30}{'upper half':>11}{'lower half':>11}{'its shade':>11}{'PDFium error':>14}{'pictures listed':>17}{'fetch alone':>13}{'data length':>13}{'strict JPEG':>13}")
ref = None
for name, (data, flt, extra) in CASES.items():
    d = pdfium.PdfDocument(build(data, flt, extra)); g = d[0]; ctypes.WinDLL('kernel32').SetLastError(0); a = g.render(scale=2, grayscale=True).to_numpy().squeeze(); err = C.FPDF_GetLastError()
    low = int(np.median(a[484:684, 100:1100])); z = (a[284:684, 100:1100] < 110); halves = (z[:200].sum(), z[200:].sum()); ref = ref or halves
    o = list(g.get_objects(filter=[C.FPDF_PAGEOBJ_IMAGE])); fetch = "-"; dl = "-"
    if o:
        try: o[0].get_bitmap(); fetch = "works"
        except Exception: fetch = "FAILS"
        n = C.FPDFImageObj_GetImageDataDecoded(o[0].raw, None, 0); dl = "short" if flt in (F, None) and n < W * H else ("ok" if flt in (F, None) else "n/a")
    print(f"{name:<30}{100 * halves[0] / ref[0]:>10.0f}%{100 * halves[1] / ref[1]:>10.0f}%{low:>11}{err:>14}{len(o):>17}{fetch:>13}{dl:>13}{strict(data) if flt == D else '-':>13}")
