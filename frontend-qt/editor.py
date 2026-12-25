from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QBrush, QPen
from PySide6.QtWidgets import QGraphicsEllipseItem, QGraphicsItem
from bodice import outline, cutting_line

class Handle(QGraphicsEllipseItem):
    """A dot you can drag. Blue = corner, orange = curve control."""
    def __init__(self, parent, point, corner, moved):
        super().__init__(-5, -5, 10, 10, parent)
        self.point, self.moved = point, moved
        self.setPos(*point)
        self.setBrush(QBrush(Qt.blue if corner else Qt.darkYellow))
        self.setPen(QPen(Qt.NoPen))
        self.setFlags(QGraphicsItem.ItemIsMovable | QGraphicsItem.ItemIgnoresTransformations)
        self.setZValue(1)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        new = (self.pos().x(), self.pos().y())
        if new != self.point:
            QTimer.singleShot(0, lambda: self.moved(self.point, new))

def move_point(piece, old, new):
    """Move every segment end that sits on this point, so the outline stays closed."""
    if piece["fold"] and abs(old[0]) < 1e-6:
        new = (0, new[1])           # points on the fold stay on the fold
    elif piece["fold"]:
        new = (max(new[0], 0), new[1])
    for s in piece["segments"]:
        s["points"] = [new if abs(p[0] - old[0]) + abs(p[1] - old[1]) < 1e-6 else tuple(p)
                       for p in s["points"]]

def save_svg(pieces, filename):
    """All pieces side by side at true size."""
    def path(points, offset, close, dash=""):
        d = " L ".join(f"{x + offset[0]:.2f} {y + offset[1]:.2f}" for x, y in points)
        return (f'<path d="M {d}{" Z" if close else ""}" fill="none" stroke="black" '
                f'stroke-width="0.05"{dash}/>')
    body, x, height = [], 1.0, 0
    for piece in pieces:
        cut = cutting_line(piece)
        xs, ys = [p[0] for p in cut], [p[1] for p in cut]
        offset = (x - min(xs), 1 - min(ys))
        body += [path(cut, offset, True), path(outline(piece), offset, True, ' stroke-dasharray="0.4 0.3"')]
        body += [path(d, offset, False) for d in piece["darts"]]
        body.append(f'<text x="{x + 3}" y="{height / 2 + 10}" font-size="1.5">{piece["piece"]}</text>')
        x += max(xs) - min(xs) + 3
        height = max(height, max(ys) - min(ys) + 2)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{x:.2f}cm" height="{height:.2f}cm" '
                f'viewBox="0 0 {x:.2f} {height:.2f}">' + "".join(body) + "</svg>")
