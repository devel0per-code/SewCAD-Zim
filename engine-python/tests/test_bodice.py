import pytest
from bodice import Measurements, generate, cutting_line

M = Measurements(bust=100, waist=80, shoulder=40, neck=37, back_length=40)

def test_segments_join_up():
    for piece in generate(M):
        s = piece["segments"]
        for a, b in zip(s, s[1:] + s[:1]):
            assert a["points"][-1] == b["points"][0]

def test_waist_matches_measurement():
    for piece in generate(M):
        side_waist = piece["segments"][3]["points"][-1][0]
        d = piece["darts"][0]
        assert (side_waist - (d[2][0] - d[0][0])) * 4 == pytest.approx(84)

def test_no_allowance_on_fold():
    assert min(x for x, _ in cutting_line(generate(M)[0])) == pytest.approx(0)

def test_bad_measurements_rejected():
    with pytest.raises(ValueError):
        Measurements(bust=70, waist=60, shoulder=50, neck=37, back_length=40)
