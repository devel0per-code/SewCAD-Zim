"""Print the bodice on tiled A3, A4 or A0 pages at true scale."""
import math, sys
from reportlab.lib.pagesizes import A0, A3, A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from bodice import Measurements, outline, cutting_line

M = 1.0  # margin in cm
PAPERS = {"A3": A3, "A4": A4, "A0": A0}

from blocks import generate

def export(m, filename, style="Bodice", pieces=None, paper="A3"):
    size = PAPERS[paper]
    W, H = size[0] / cm - 2 * M, size[1] / cm - 2 * M  # drawing area fills the page
    c = canvas.Canvas(filename, pagesize=size)
    for piece in pieces or generate(m, style):
        cut = cutting_line(piece)
        x0, y0 = min(p[0] for p in cut), min(p[1] for p in cut)
        cols = math.ceil((max(p[0] for p in cut) - x0) / W)
        rows = math.ceil((max(p[1] for p in cut) - y0) / H)
        for r in range(rows):
            for col in range(cols):
                def at(p):
                    return ((M + p[0] - x0 - col * W) * cm,
                            (M + H - (p[1] - y0 - r * H)) * cm)
                def draw(pts, close=False):
                    path = c.beginPath()
                    path.moveTo(*at(pts[0]))
                    for p in pts[1:]:
                        path.lineTo(*at(p))
                    if close:
                        path.close()
                    c.drawPath(path)
                c.saveState()
                clip = c.beginPath()
                clip.rect(M * cm, M * cm, W * cm, H * cm)
                c.clipPath(clip)
                draw(cut, True)
                c.setDash(4, 3)
                draw(outline(piece), True)
                for d in piece["darts"]:
                    draw(d)
                c.restoreState()
                c.rect(M * cm, M * cm, W * cm, H * cm)  # join pages on this frame
                c.drawString(M * cm, 0.4 * cm, f"{piece['piece']}  row {r+1}/{rows}  column {col+1}/{cols}  "
                             + ("Centre edge on fold. " if piece["fold"] else "") + "Solid = cut, dashed = stitch.")
                if r == 0 and col == 0:  # once per piece
                    c.rect(14 * cm, 2 * cm, 5 * cm, 5 * cm)
                    c.drawString(14 * cm, 7.2 * cm, "Test square: 5 cm")
                c.showPage()
    c.save()

if __name__ == "__main__":
    export(Measurements(bust=100, waist=80, shoulder=40, neck=37, back_length=40),
           sys.argv[1] if len(sys.argv) > 1 else "bodice.pdf")
