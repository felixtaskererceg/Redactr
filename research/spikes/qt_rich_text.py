"""SPIKE ONLY: does Qt treat text from a document as markup, and load files named in it? Nothing is shown on screen."""
import os, pathlib, sys, tempfile
os.environ["QT_QPA_PLATFORM"] = "offscreen"; sys.stdout.reconfigure(encoding="utf-8")
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QTextDocument, Qt as GuiQt
from PySide6.QtWidgets import QApplication, QLabel
app = QApplication([]); f = pathlib.Path(tempfile.mkdtemp()) / "picture.png"; i = QImage(300, 200, QImage.Format_RGB32); i.fill(0xFF3366); i.save(str(f))
text = f'Statement of <img src="{f.as_posix()}"> witness'
def size(fmt=None):
    w = QLabel(); fmt is not None and w.setTextFormat(fmt); w.setText(text); w.ensurePolished(); s = w.sizeHint(); g = w.grab().toImage(); n = sum((g.pixel(x, y) & 0xFFFFFF) == 0xFF3366 for x in range(0, g.width(), 5) for y in range(0, g.height(), 5)); return f"{s.width()} x {s.height()} pixels, picture drawn: {n > 50}"
print("label, default settings:   ", size()); print("label, set to plain text:  ", size(Qt.PlainText)); print("Qt's own guess, used for tooltips and labels: text is markup =", GuiQt.mightBeRichText(text))
asked = []
class Doc(QTextDocument):
    def loadResource(self, kind, url): asked.append(url.toString()); return None      # recorded, never fetched
d = Doc(); d.setHtml(r'<img src="//invented-server/share/x.png"><img src="file://invented-server/share/y.png">'); d.setTextWidth(400); d.size()
print("addresses a rich-text document asked for:", asked or "none"); f.unlink(); f.parent.rmdir()
