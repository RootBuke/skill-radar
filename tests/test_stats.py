import pytest

from skill_radar.stats import wilson_interval


def test_zero_successes_starts_at_zero():
    lo, hi = wilson_interval(0, 87)
    assert lo == 0.0
    assert hi == pytest.approx(0.0423, abs=1e-4)


def test_all_successes_ends_at_one():
    lo, hi = wilson_interval(87, 87)
    assert hi == 1.0
    assert lo == pytest.approx(1 - 0.0423, abs=1e-4)


def test_contains_point_estimate():
    lo, hi = wilson_interval(39, 87)
    assert lo < 39 / 87 < hi


def test_rare_skill_never_negative():
    lo, _ = wilson_interval(2, 87)
    assert lo > 0.0


def test_symmetric():
    lo1, hi1 = wilson_interval(16, 87)
    lo2, hi2 = wilson_interval(71, 87)
    assert lo1 == pytest.approx(1 - hi2)
    assert hi1 == pytest.approx(1 - lo2)


@pytest.mark.parametrize("k,n", [(0, 0), (-1, 10), (11, 10)])
def test_rejects_bad_input(k, n):
    with pytest.raises(ValueError):
        wilson_interval(k, n)
