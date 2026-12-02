"""Core Vedic (sidereal) astrology calculations.

Positions come from the MIT-licensed `astronomy-engine` package, so the whole
project can stay MIT. Ayanamsa is Lahiri, computed with a simple linear
precession model (accurate to roughly an arc-minute for 1900-2100).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import astronomy as ast

RASHIS = ["Mesha (Aries)", "Vrishabha (Taurus)", "Mithuna (Gemini)", "Karka (Cancer)",
          "Simha (Leo)", "Kanya (Virgo)", "Tula (Libra)", "Vrishchika (Scorpio)",
          "Dhanu (Sagittarius)", "Makara (Capricorn)", "Kumbha (Aquarius)", "Meena (Pisces)"]

NAKSHATRAS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
              "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
              "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha",
              "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana",
              "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"]

# Vimshottari dasha: lord order and years (total 120). Nakshatra i is ruled by lord i % 9.
DASHA_LORDS = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
DASHA_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
               "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}

_BODIES = {"Sun": ast.Body.Sun, "Moon": ast.Body.Moon, "Mars": ast.Body.Mars,
           "Mercury": ast.Body.Mercury, "Jupiter": ast.Body.Jupiter,
           "Venus": ast.Body.Venus, "Saturn": ast.Body.Saturn}

# Lahiri ayanamsa at J2000.0 (degrees) and general precession (deg/Julian century).
AYANAMSA_J2000 = 23.85306
PRECESSION_PER_CENTURY = 1.39694  # 50.29 arc-seconds per year


@dataclass
class Position:
    name: str
    longitude: float  # sidereal, 0-360

    @property
    def rashi_index(self) -> int:
        return int(self.longitude // 30)

    @property
    def rashi(self) -> str:
        return RASHIS[self.rashi_index]

    @property
    def degree_in_rashi(self) -> float:
        return self.longitude % 30

    @property
    def nakshatra_index(self) -> int:
        return int(self.longitude // (360 / 27))

    @property
    def nakshatra(self) -> str:
        return NAKSHATRAS[self.nakshatra_index]

    @property
    def pada(self) -> int:
        return int((self.longitude % (360 / 27)) // (360 / 108)) + 1


def _centuries(t: ast.Time) -> float:
    return t.tt / 36525.0


def lahiri_ayanamsa(t: ast.Time) -> float:
    """Approximate Lahiri ayanamsa (degrees) at time `t`."""
    return AYANAMSA_J2000 + PRECESSION_PER_CENTURY * _centuries(t)


def to_astro_time(dt: datetime) -> ast.Time:
    """Convert an aware datetime to an astronomy-engine Time."""
    if dt.tzinfo is None:
        raise ValueError("datetime must be timezone-aware, e.g. tzinfo=timezone(timedelta(hours=5, minutes=30))")
    return ast.Time.Make(*[getattr(dt.astimezone(timezone.utc), f) for f in
                           ("year", "month", "day", "hour", "minute")],
                         dt.astimezone(timezone.utc).second)


def planet_positions(t: ast.Time) -> list[Position]:
    """Sidereal geocentric longitudes of the nine grahas."""
    out = []
    for name, body in _BODIES.items():
        vec = ast.GeoVector(body, t, True)
        lon_j2000 = ast.Ecliptic(vec).elon  # J2000 ecliptic longitude
        out.append(Position(name, (lon_j2000 - AYANAMSA_J2000) % 360))
    T = _centuries(t)
    mean_node_tropical = (125.04452 - 1934.136261 * T) % 360  # mean ascending node of the Moon
    rahu = (mean_node_tropical - lahiri_ayanamsa(t)) % 360
    out.append(Position("Rahu", rahu))
    out.append(Position("Ketu", (rahu + 180) % 360))
    return out


def ascendant(t: ast.Time, latitude: float, longitude: float) -> Position:
    """Sidereal ascendant (lagna) for a place; east longitude positive."""
    gast = ast.SiderealTime(t)  # hours
    ramc = math.radians(((gast * 15) + longitude) % 360)
    eps = math.radians(23.439291 - 0.0130042 * _centuries(t))
    phi = math.radians(latitude)
    asc = math.degrees(math.atan2(math.cos(ramc),
                                  -(math.sin(ramc) * math.cos(eps) + math.tan(phi) * math.sin(eps)))) % 360
    return Position("Ascendant", (asc - lahiri_ayanamsa(t)) % 360)


def whole_sign_houses(lagna: Position, planets: list[Position]) -> dict[int, list[str]]:
    """House number (1-12) -> planets, using whole-sign houses from the lagna."""
    houses: dict[int, list[str]] = {i: [] for i in range(1, 13)}
    for p in planets:
        houses[(p.rashi_index - lagna.rashi_index) % 12 + 1].append(p.name)
    return houses


def vimshottari(moon: Position, birth: datetime, levels: int = 1):
    """Mahadasha periods as (lord, start, end), starting with the balance at birth."""
    span = 360 / 27
    lord_idx = moon.nakshatra_index % 9
    fraction_left = 1 - (moon.longitude % span) / span
    year = timedelta(days=365.2425)
    periods = []
    start = birth
    for i in range(9):
        lord = DASHA_LORDS[(lord_idx + i) % 9]
        years = DASHA_YEARS[lord] * (fraction_left if i == 0 else 1)
        end = start + year * years
        periods.append((lord, start, end))
        start = end
    return periods


def fmt_deg(x: float) -> str:
    d = int(x)
    m = int((x - d) * 60)
    s = int(round(((x - d) * 60 - m) * 60))
    if s == 60:
        s, m = 0, m + 1
    if m == 60:
        m, d = 0, d + 1
    return f"{d:02d}°{m:02d}'{s:02d}\""
