"""Basic bodice block. Units: cm. x=0 is the centre (fold) line, y points down.
A starting draft: sew a toile (test garment) before cutting good fabric."""
from pydantic import BaseModel, Field, model_validator
from shapely.geometry import Polygon, box

BUST_EASE, WAIST_EASE = 6.0, 4.0  # total ease around the body

class Measurements(BaseModel):
    bust: float = Field(ge=60, le=160)
    waist: float = Field(ge=45, le=160)
    shoulder: float = Field(ge=28, le=55)     # tip to tip across the back
    neck: float = Field(ge=28, le=55)         # around the neck base
    back_length: float = Field(ge=30, le=55)  # nape to waist
    hip: float = Field(110, ge=60, le=170)
    arm_length: float = Field(60, ge=40, le=80)
    inseam: float = Field(75, ge=50, le=100)
    seam: float = Field(1.5, ge=0, le=5)

    @model_validator(mode="after")
    def check(self):
        if self.shoulder / 2 >= (self.bust + BUST_EASE) / 4:
            raise ValueError("Shoulder is too wide for this bust. Check both.")
        if self.back_length < self.bust / 8 + 13.5:
            raise ValueError("Back length is too short for this bust. Check both.")
        return self

def line(a, b):
    return {"type": "line", "points": [a, b]}

def cubic(a, b, c, d):
    return {"type": "cubic", "points": [a, b, c, d]}

def piece(name, m, segments, darts=(), fold=False):
    return {"piece": name, "unit": "cm", "segments": segments, "darts": list(darts),
            "seam_allowance": m.seam, "fold": fold}

def draft(m, front, ease=BUST_EASE, below=0, shaping=None, fold=True, name=None):
    """Upper body. below = length under the waist; shaping = loose side shaping (None = fitted)."""
    width = (m.bust + ease) / 4
    depth = m.bust / 8 + 8.5 + (ease - BUST_EASE) / 4
    neck_w = m.neck / 5 + (ease - BUST_EASE) / 16
    neck_d = neck_w + 0.5 if front else 2.0
    bust_dart = m.bust / 40 if front else 0       # front only, makes the front longer
    shoulder_dart = 0 if front else 1.2           # back only
    tip = (m.shoulder / 2 + shoulder_dart + (ease - BUST_EASE) / 8, 4.5 if front else 4.0)
    if shaping is None:
        excess = max(width - (m.waist + WAIST_EASE) / 4, 0)
        side = min(excess / 2, 3.0)
        dart = excess - side
    else:
        side, dart = shaping, 0
    waist_y = m.back_length + bust_dart
    centre, neck = (0, neck_d), (neck_w, 0)
    under, side_waist = (width, depth), (width - side, waist_y)
    hem_y = waist_y + below
    segments = [
        cubic(centre, (neck_w * 0.55, neck_d), (neck_w, neck_d * 0.45), neck),
        line(neck, tip),
        cubic(tip, (tip[0] - (2.5 if front else 0.8), depth * 0.6),
              (tip[0] - (1.0 if front else 0), depth), under),
        line(under, side_waist)]
    if below:
        hip = (max((m.hip + ease) / 4, width - side), waist_y + min(below, 20))
        hem = (hip[0] + 1, hem_y)
        segments += [line(side_waist, hip), line(hip, hem), line(hem, (0, hem_y))]
    else:
        segments += [line(side_waist, (0, waist_y))]
    segments += [line((0, hem_y), centre)]
    darts, x = [], width / 2
    if dart > 0.2:
        low = [(x, waist_y + 13)] if below else []
        darts.append([(x - dart / 2, waist_y), (x, depth + 3), (x + dart / 2, waist_y)] + low)
    if front:
        def on_side(y):
            return (width - side * (y - depth) / (waist_y - depth), y)
        darts.append([on_side(depth + 4), (x + 1, depth + 4 + bust_dart / 2),
                      on_side(depth + 4 + bust_dart)])
    else:
        def on_shoulder(px):
            return (px, tip[1] * (px - neck_w) / (tip[0] - neck_w))
        mid = (neck_w + tip[0]) / 2
        darts.append([on_shoulder(mid - 0.6), (mid - 1, 9), on_shoulder(mid + 0.6)])
    return piece(name or ("Front" if front else "Back"), m, segments, darts, fold)

def outline(piece, steps=40):
    """Turn the segments into a list of points (the stitching line)."""
    pts = []
    for s in piece["segments"]:
        p = s["points"]
        if s["type"] == "line":
            pts.append(p[0])
            continue
        for i in range(steps):
            t = i / steps
            w = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3)
            pts.append(tuple(sum(k * q[a] for k, q in zip(w, p)) for a in (0, 1)))
    return pts

def cutting_line(piece):
    """Stitching line plus seam allowance, none on the fold."""
    grown = Polygon(outline(piece)).buffer(piece["seam_allowance"], join_style="mitre")
    if piece["fold"]:
        grown = grown.intersection(box(0, -100, 500, 500))
    return list(grown.exterior.coords)

def generate(m: Measurements):
    return [draft(m, True), draft(m, False)]
