"""Command line: vedic-calc 2000-01-01 12:00 --lat 28.6139 --lon 77.2090 --tz 5.5"""
import argparse
from datetime import datetime, timedelta, timezone

from .core import (ascendant, fmt_deg, planet_positions, to_astro_time,
                   vimshottari, whole_sign_houses)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="vedic-calc", description="Vedic birth chart calculator (Lahiri, whole-sign houses).")
    ap.add_argument("date", help="YYYY-MM-DD")
    ap.add_argument("time", help="HH:MM (24h, local time)")
    ap.add_argument("--lat", type=float, required=True, help="latitude, north positive")
    ap.add_argument("--lon", type=float, required=True, help="longitude, east positive")
    ap.add_argument("--tz", type=float, default=5.5, help="UTC offset in hours (default 5.5, IST)")
    a = ap.parse_args(argv)

    dt = datetime.strptime(f"{a.date} {a.time}", "%Y-%m-%d %H:%M").replace(
        tzinfo=timezone(timedelta(hours=a.tz)))
    t = to_astro_time(dt)
    planets = planet_positions(t)
    lagna = ascendant(t, a.lat, a.lon)

    print(f"Lagna: {lagna.rashi} {fmt_deg(lagna.degree_in_rashi)}  | {lagna.nakshatra} pada {lagna.pada}\n")
    print(f"{'Graha':<9}{'Rashi':<22}{'Degree':<12}{'Nakshatra':<18}Pada")
    for p in planets:
        print(f"{p.name:<9}{p.rashi:<22}{fmt_deg(p.degree_in_rashi):<12}{p.nakshatra:<18}{p.pada}")
    print("\nHouses (whole sign):")
    for h, names in whole_sign_houses(lagna, planets).items():
        print(f"  {h:>2}: {', '.join(names) or '-'}")
    moon = next(p for p in planets if p.name == "Moon")
    print("\nVimshottari mahadasha:")
    for lord, s, e in vimshottari(moon, dt):
        print(f"  {lord:<8}{s:%Y-%m-%d} -> {e:%Y-%m-%d}")


if __name__ == "__main__":
    main()
