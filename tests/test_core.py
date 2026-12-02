from datetime import datetime, timedelta, timezone

import pytest

from vedic_calc import ascendant, planet_positions, to_astro_time, vimshottari
from vedic_calc.core import Position

IST = timezone(timedelta(hours=5, minutes=30))


def test_position_helpers():
    p = Position("x", 45.0)
    assert p.rashi == "Vrishabha (Taurus)" and p.degree_in_rashi == 15.0
    assert p.nakshatra == "Rohini" and p.pada == 2
    assert Position("y", 0.0).nakshatra == "Ashwini"


def test_sun_j2000_sidereal():
    t = to_astro_time(datetime(2000, 1, 1, 12, tzinfo=timezone.utc))
    sun = next(p for p in planet_positions(t) if p.name == "Sun")
    assert sun.longitude == pytest.approx(280.37 - 23.853, abs=0.1)


def test_rahu_ketu_opposite():
    t = to_astro_time(datetime(1992, 6, 13, 5, 30, tzinfo=IST))
    pos = {p.name: p.longitude for p in planet_positions(t)}
    assert (pos["Ketu"] - pos["Rahu"]) % 360 == pytest.approx(180)


def test_ascendant_in_range():
    t = to_astro_time(datetime(2000, 3, 20, 12, tzinfo=timezone.utc))
    asc = ascendant(t, 0.0, 0.0)
    assert 0 <= asc.longitude < 360


def test_dasha_total_and_order():
    moon = Position("Moon", 0.0)  # Ashwini -> starts with Ketu, full balance
    d = vimshottari(moon, datetime(2000, 1, 1, tzinfo=timezone.utc))
    assert [x[0] for x in d][:3] == ["Ketu", "Venus", "Sun"]
    total = (d[-1][2] - d[0][1]).days / 365.2425
    assert total == pytest.approx(120, abs=0.01)
