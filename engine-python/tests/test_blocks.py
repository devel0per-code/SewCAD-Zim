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
