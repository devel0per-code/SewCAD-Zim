"""All blocks. Starting drafts: test each with a toile before real use."""
import math
from bodice import draft, piece, line, cubic, outline

CAP_EASE = 1.5  # cap is this much longer than the armhole

def length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))

def curve_length(segment):
    pts = outline({"segments": [segment]}, 80) + [segment["points"][-1]]
    return length(pts)

def armhole(m, ease):
    return sum(curve_length(draft(m, front, ease)["segments"][2]) for front in (True, False))

def skirt(m, front, length=60):
    width, wq = (m.hip + 4) / 4, (m.waist + 2) / 4
    side = min(max(width - wq, 0) / 2, 3)
    dart = max(width - side - wq, 0)
    end = (width - side, 0)
    segments = [line((0, 0), end), cubic(end, (width, 8), (width, 14), (width, 20)),
                line((width, 20), (width, length)), line((width, length), (0, length)),
                line((0, length), (0, 0))]
    x, deep = width / 2, 10 if front else 14
    darts = [[(x - dart / 2, 0), (x, deep), (x + dart / 2, 0)]] if dart > 0.2 else []
    return piece("Skirt front" if front else "Skirt back", m, segments, darts, True)

def trouser(m, front, joined=False):
    width, wq = m.hip / 4 + (0 if front else 2), (m.waist + 2) / 4
    rise = m.hip / 4 + 2
    if joined:  # match the bodice waist, with extra rise to sit comfortably
        wq, rise = min((m.waist + 4) / 4, (m.bust + 6) / 4), rise + 2
    ext = m.hip / (20 if front else 10)
    side = min(max(width - wq, 0) / 2, 3)
    dart = max(width - side - wq, 0)
    top, end = (0, 0 if front or joined else -2), (width - side, 0)
    bottom, half = rise + m.inseam, 10 if front else 12
    mid = (width - ext) / 2
    crotch = (-ext, rise)
    segments = [line(top, end), cubic(end, (width, 8), (width, 14), (width, 20)),
                line((width, 20), (mid + half, bottom)), line((mid + half, bottom), (mid - half, bottom)),
                line((mid - half, bottom), crotch),
                cubic(crotch, (-ext * 0.4, rise), (0, rise - 4), (0, rise * 0.65)),
                line((0, rise * 0.65), top)]
    x = (m.bust + 6) / 8 if joined else width / 2  # line up with bodice darts
    darts = [[(x - dart / 2, 0), (x, 11), (x + dart / 2, 0)]] if dart > 0.2 else []
    return piece("Trouser front" if front else "Trouser back", m, segments, darts)

def sleeve(m, ease=6, extra=0):
    target = armhole(m, ease) + CAP_EASE
    width = min(m.bust * 0.32 + 3 + extra, target - 4)
    wrist = m.bust * 0.16 + 6 + extra / 2

    def cap_curves(cap):
        a, top, b = (0, cap), (width / 2, 0), (width, cap)
        return [cubic(a, (width * 0.15, cap), (width * 0.3, 0), top),
                cubic(top, (width * 0.7, 0), (width * 0.85, cap), b)]

    low, high = 0.0, 40.0   # search for the cap height that gives the target length
    for _ in range(40):
        cap = (low + high) / 2
        if sum(map(curve_length, cap_curves(cap))) < target:
            low = cap
        else:
            high = cap
    c = ((width + wrist) / 2, m.arm_length)
    d = ((width - wrist) / 2, m.arm_length)
    segments = cap_curves(cap) + [line((width, cap), c), line(c, d), line(d, (0, cap))]
    return piece("Sleeve", m, segments)

def upper(m, ease, below, shaping, opening=True, extra=0):
    return [draft(m, True, ease, below, shaping, not opening),
            draft(m, False, ease, below, shaping), sleeve(m, ease, extra)]

BLOCKS = {
    "Bodice": lambda m: [draft(m, True), draft(m, False)],
    "Skirt": lambda m: [skirt(m, True), skirt(m, False)],
    "Trouser": lambda m: [trouser(m, True), trouser(m, False)],
    "Sleeve": lambda m: [sleeve(m)],
    "Dress": lambda m: upper(m, 6, 60, None, opening=False),
    "Jacket": lambda m: upper(m, 12, 22, 2, extra=4),
    "Coat": lambda m: upper(m, 18, 65, 1, extra=7),
    "Shirt": lambda m: upper(m, 14, 28, 1.5, extra=3),
    "Jumpsuit": lambda m: [draft(m, True), draft(m, False), trouser(m, True, True),
                           trouser(m, False, True), sleeve(m)],
}
STYLES = list(BLOCKS)

def generate(m, style="Bodice"):
    return BLOCKS[style](m)
