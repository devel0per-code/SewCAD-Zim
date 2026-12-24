import pytest
from bodice import Measurements, cutting_line
from blocks import STYLES, generate

M = Measurements(bust=100, waist=80, shoulder=40, neck=37, back_length=40)

@pytest.mark.parametrize("style", STYLES)
def test_block_is_closed(style):
    for p in generate(M, style):
        s = p["segments"]
        for a, b in zip(s, s[1:] + s[:1]):
            assert a["points"][-1] == pytest.approx(b["points"][0])
        assert len(cutting_line(p)) > 3

def test_sleeve_matches_armhole():
    from blocks import armhole, curve_length
    for style, ease in (("Sleeve", 6), ("Jacket", 12), ("Coat", 18)):
        cap = generate(M, style)[-1]["segments"][:2]
        assert sum(map(curve_length, cap)) == pytest.approx(armhole(M, ease) + 1.5, abs=0.05)

def test_jumpsuit_waists_match():
    p = generate(M, "Jumpsuit")
    for top, bottom in zip(p[:2], p[2:4]):
        def sewn(width, dart):
            return width - (dart[2][0] - dart[0][0])
        assert sewn(top["segments"][3]["points"][-1][0], top["darts"][0]) == pytest.approx(
            sewn(bottom["segments"][0]["points"][-1][0], bottom["darts"][0]))
