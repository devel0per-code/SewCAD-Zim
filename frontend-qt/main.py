import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine-python"))

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QApplication, QComboBox, QDoubleSpinBox, QFileDialog, QFormLayout,
    QGraphicsScene, QGraphicsView, QHBoxLayout, QMessageBox, QPushButton, QVBoxLayout, QWidget)

from bodice import Measurements, outline, cutting_line
from blocks import STYLES, generate
from export_pdf import export
from clients import ClientsPanel
from api_client import ApiClient
from database import Database

API_URL = os.environ.get("SEWCAD_API")  # unset = work offline

FIELDS = [("bust", "Bust", 100, 60, 160), ("waist", "Waist", 80, 45, 160),
          ("hip", "Hip", 110, 60, 170), ("arm_length", "Arm length", 60, 40, 80),
          ("inseam", "Inseam", 75, 50, 100),
          ("shoulder", "Shoulder", 40, 28, 55), ("neck", "Neck", 37, 28, 55),
          ("back_length", "Back length", 40, 30, 55), ("seam", "Seam allowance", 1.5, 0, 5)]

def path_of(points, close=True):
    path = QPainterPath()
    path.moveTo(*points[0])
    for p in points[1:]:
        path.lineTo(*p)
    if close:
        path.closeSubpath()
    return path

class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SewCAD-Zim: Pattern blocks")
        self.resize(1200, 700)
        form = QFormLayout()
        self.boxes = {}
        self.style = QComboBox()
        self.style.addItems(STYLES)
        form.addRow("Block", self.style)
        for key, label, value, low, high in FIELDS:
            box = QDoubleSpinBox(decimals=1, suffix=" cm")
            box.setRange(low, high)
            box.setValue(value)
            self.boxes[key] = box
            form.addRow(label, box)
        side = QVBoxLayout()
        side.addLayout(form)
        for text, action in (("Generate", self.draw), ("Export PDF", self.save)):
            button = QPushButton(text)
            button.clicked.connect(action)
            side.addWidget(button)
        side.addStretch()
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.Antialiasing)
        self.api = ApiClient(API_URL) if API_URL else None
        layout = QHBoxLayout(self)
        layout.addWidget(ClientsPanel(self, self.api or Database()))
        layout.addLayout(side)
        layout.addWidget(self.view, 1)
        self.style.currentTextChanged.connect(self.draw)
        self.draw()

    def measurements(self):
        try:
            return Measurements(**{k: b.value() for k, b in self.boxes.items()})
        except ValueError as error:
            QMessageBox.warning(self, "Check measurements", str(error))

    def draw(self):
        m = self.measurements()
        if m is None:
            return
        style = self.style.currentText()
        try:
            pieces = self.api.generate(style, m.model_dump()) if self.api else generate(m, style)
        except OSError as error:
            QMessageBox.warning(self, "Server not reachable", str(error))
            return
        self.scene.clear()
        solid = QPen(self.palette().text().color(), 0)
        dashed = QPen(solid)
        dashed.setStyle(Qt.DashLine)
        offset = 0
        for piece in pieces:
            items = [self.scene.addPath(path_of(cutting_line(piece)), solid),
                     self.scene.addPath(path_of(outline(piece)), dashed)]
            items += [self.scene.addPath(path_of(d, False), solid) for d in piece["darts"]]
            label = self.scene.addSimpleText(piece["piece"])
            label.setBrush(self.palette().text())
            label.setScale(0.12)
            label.setPos(4, items[0].boundingRect().center().y())
            left = items[0].boundingRect().left()
            for item in items + [label]:
                item.moveBy(offset - left, 0)
            offset += items[0].boundingRect().width() + 6
        self.scene.setSceneRect(self.scene.itemsBoundingRect().adjusted(-2, -2, 2, 2))
        self.fit()

    def fit(self):
        self.view.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit()

    def showEvent(self, event):
        super().showEvent(event)
        self.fit()

    def save(self):
        m = self.measurements()
        if m is None:
            return
        name, _ = QFileDialog.getSaveFileName(self, "Export PDF", f"{self.style.currentText().lower()}.pdf", "PDF (*.pdf)")
        if name:
            try:
                export(m, name, self.style.currentText())
            except OSError as error:
                QMessageBox.warning(self, "Could not save", str(error))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    sys.excepthook = lambda kind, error, trace: QMessageBox.warning(None, "SewCAD error", str(error))
    window = Window()
    window.show()
    sys.exit(app.exec())
