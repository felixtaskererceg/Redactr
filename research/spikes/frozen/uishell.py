"""SPIKE ONLY: smallest possible Qt window, to measure the size of a frozen UI program."""
import os, sys
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtWidgets import QApplication, QGraphicsScene, QGraphicsView
from PySide6.QtGui import QImage, QPixmap
a = QApplication(sys.argv); s = QGraphicsScene(); im = QImage(1654, 2339, QImage.Format.Format_Grayscale8); im.fill(255); s.addPixmap(QPixmap.fromImage(im)); v = QGraphicsView(s); v.show(); print("ui ok", v.scene().items()[0].boundingRect().width(), flush=True)
