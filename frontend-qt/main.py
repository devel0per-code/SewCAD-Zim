import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine-python"))

from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QTabWidget, QDoubleSpinBox, QFileDialog, QFormLayout,
    QGraphicsScene, QGraphicsView, QHBoxLayout, QInputDialog, QMessageBox, QPushButton, QVBoxLayout, QWidget)

from bodice import Measurements, outline, cutting_line
from blocks import STYLES, generate
from export_pdf import export, PAPERS
from clients import ClientsPanel
from api_client import ApiClient
from database import Database
from editor import Handle, move_point, save_svg
from patterns import PatternStore
from shop import orders_tab, fabrics_tab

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
        self.paper = QComboBox()
        self.paper.addItems(PAPERS)
        form.addRow("PDF paper", self.paper)
        for key, label, value, low, high in FIELDS:
            box = QDoubleSpinBox(decimals=1, suffix=" cm")
            box.setRange(low, high)
            box.setValue(value)
            self.boxes[key] = box
            form.addRow(label, box)
        side = QVBoxLayout()
        side.addLayout(form)
        for text, action in (("Generate", self.draw), ("Export PDF / SVG", self.save),
                             ("Seam for one piece", self.piece_seam),
                             ("Save pattern", self.save_pattern), ("Open pattern", self.open_pattern)):
            button = QPushButton(text)
            button.clicked.connect(action)
            side.addWidget(button)
        self.editing = QCheckBox("Edit points (drag dots)")
        self.editing.toggled.connect(lambda on: self.render_pieces())
        side.addWidget(self.editing)
        side.addStretch()
        self.pieces, self.drawn = [], None
        self.store = PatternStore()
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
        self.pieces, self.drawn = pieces, (style, m)
        self.render_pieces()

    def move(self, piece, old, new):
        move_point(piece, old, new)
        self.render_pieces()

    def render_pieces(self):
        self.scene.clear()
        solid = QPen(self.palette().text().color(), 0)
        dashed = QPen(solid)
        dashed.setStyle(Qt.DashLine)
        offset = 0
        for piece in self.pieces:
            items = [self.scene.addPath(path_of(cutting_line(piece)), solid),
                     self.scene.addPath(path_of(outline(piece)), dashed)]
            items += [self.scene.addPath(path_of(d, False), solid) for d in piece["darts"]]
            label = self.scene.addSimpleText(piece["piece"])
            label.setBrush(self.palette().text())
            label.setScale(0.12)
            label.setPos(4, items[0].boundingRect().center().y())
            holder = self.scene.addRect(0, 0, 0, 0, QPen(Qt.NoPen))
            if self.editing.isChecked():
                for s in piece["segments"]:
                    for i, p in enumerate(s["points"]):
                        Handle(holder, tuple(p), i in (0, len(s["points"]) - 1),
                               lambda old, new, piece=piece: self.move(piece, old, new))
            items.append(holder)
            left = items[0].boundingRect().left()
            width = items[0].boundingRect().width()
            for item in items + [label]:
                item.moveBy(offset - left, 0)
            offset += width + 6
        self.scene.setSceneRect(self.scene.itemsBoundingRect().adjusted(-2, -2, 2, 2))
        self.fit()

    def piece_seam(self):
        names = [p["piece"] for p in self.pieces]
        if not names:
            return
        name, ok = QInputDialog.getItem(self, "Seam allowance", "Piece:", names, 0, False)
        if not ok:
            return
        piece = self.pieces[names.index(name)]
        value, ok = QInputDialog.getDouble(self, "Seam allowance", f"{name} (cm):",
                                           piece["seam_allowance"], 0, 5, 1)
        if ok:
            piece["seam_allowance"] = value
            self.render_pieces()

    def save_pattern(self):
        if not self.drawn:
            return
        name, ok = QInputDialog.getText(self, "Save pattern", "Pattern name:")
        name = name.strip()
        if not ok or not name:
            return
        if name in self.store.names() and QMessageBox.question(
                self, "Replace", f"Replace the saved pattern '{name}'?") != QMessageBox.Yes:
            return
        style, m = self.drawn
        self.store.save(name, style, m.model_dump(), self.pieces)

    def open_pattern(self):
        names = self.store.names()
        if not names:
            QMessageBox.information(self, "Nothing saved", "Save a pattern first.")
            return
        name, ok = QInputDialog.getItem(self, "Open pattern", "Pattern:", names, 0, False)
        if ok:
            self.restore(self.store.load(name))

    def restore(self, saved):
        for key, value in saved["measurements"].items():
            self.boxes[key].setValue(value)
        self.style.setCurrentText(saved["style"])
        self.pieces = saved["pieces"]
        self.drawn = (saved["style"], Measurements(**saved["measurements"]))
        self.render_pieces()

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
        name, _ = QFileDialog.getSaveFileName(self, "Export PDF", f"{self.style.currentText().lower()}.pdf", "PDF (*.pdf);;SVG (*.svg)")
        if name:
            try:
                style = self.style.currentText()
                if (style, m) != self.drawn:
                    self.draw()
                if name.lower().endswith(".svg"):
                    save_svg(self.pieces, name)
                else:
                    export(m, name, style, self.pieces, self.paper.currentText())
            except OSError as error:
                QMessageBox.warning(self, "Could not save", str(error))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    sys.excepthook = lambda kind, error, trace: QMessageBox.warning(None, "SewCAD error", str(error))
    window = QTabWidget()
    window.setWindowTitle("SewCAD-Zim")
    window.resize(1200, 700)
    window.addTab(Window(), "Patterns")
    window.addTab(orders_tab(), "Orders")
    window.addTab(fabrics_tab(), "Fabrics")
    window.show()
    sys.exit(app.exec())
