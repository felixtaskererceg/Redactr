"""Can the output checker use pikepdf without lxml? Blocks the import, then does the checker's kind of work."""
import io, sys, importlib.abc

class Block(importlib.abc.MetaPathFinder):
    tried = []
    def find_spec(self, name, path=None, target=None):
        if name == "lxml" or name.startswith("lxml."):
            self.tried.append(name); raise ModuleNotFoundError(f"blocked for the test: {name}", name=name)
        return None

if len(sys.argv) > 1 and sys.argv[1] == "block": sys.meta_path.insert(0, Block())
import pikepdf
from pikepdf import Array, Dictionary, Name, Stream
print("imported pikepdf", pikepdf.__version__, "qpdf", pikepdf.__libqpdf_version__, "| lxml loaded:", "lxml" in sys.modules, "| lxml attempts:", Block.tried)
pdf = pikepdf.new()
im = Stream(pdf, bytes(64 * 64)); im.Type, im.Subtype = Name.XObject, Name.Image
im.Width = im.Height = 64; im.BitsPerComponent = 8; im.ColorSpace = Name.DeviceGray
pdf.pages.append(pikepdf.Page(pdf.make_indirect(Dictionary(Type=Name.Page, MediaBox=Array([0, 0, 64, 64]), Resources=Dictionary(XObject=Dictionary(I=im)), Contents=Stream(pdf, b"q 64 0 0 64 0 0 cm /I Do Q")))))
buf = io.BytesIO(); pdf.save(buf); buf.seek(0)
with pikepdf.open(buf) as q:
    kinds = sorted({str(o.get("/Type", o.get("/Subtype", "-"))) if isinstance(o, (pikepdf.Dictionary, pikepdf.Stream)) else type(o).__name__ for o in q.objects})
    page = q.pages[0]; img = pikepdf.PdfImage(page.images["/I"])
    print("reopened:", len(q.pages), "page | object kinds", kinds, "| image", img.width, img.height, len(page.images["/I"].read_bytes()), "bytes | docinfo", len(q.docinfo), "| attachments", len(q.attachments), "| problems", q.check() if hasattr(q, "check") else q.get_warnings())
print("lxml loaded at the end:", "lxml" in sys.modules, "| lxml attempts:", Block.tried)
