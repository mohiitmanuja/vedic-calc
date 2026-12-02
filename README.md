# vedic-calc

A small, MIT-licensed Vedic (sidereal) birth chart calculator in pure Python.

Give it a date, time and place and it returns:

- Sidereal positions of the nine grahas (Sun to Saturn, Rahu, Ketu) with rashi, degree, nakshatra and pada
- Lagna (ascendant) and whole-sign houses
- Vimshottari mahadasha periods

## Install

```bash
pip install git+https://github.com/mohiitmanuja/vedic-calc.git
```

## Command line

```bash
vedic-calc 2000-01-01 12:00 --lat 28.6139 --lon 77.2090 --tz 5.5
```

```text
Lagna: Meena (Pisces) 13°11'22"  | Uttara Bhadrapada pada 3

Graha    Rashi                 Degree      Nakshatra         Pada
Sun      Dhanu (Sagittarius)   16°16'55"   Purva Ashadha     1
Moon     Tula (Libra)          16°42'43"   Swati             4
Mars     Kumbha (Aquarius)     03°55'59"   Dhanishta         4
Mercury  Dhanu (Sagittarius)   07°40'46"   Mula              3
Jupiter  Mesha (Aries)         01°23'31"   Ashwini           1
Venus    Vrishchika (Scorpio)  07°26'06"   Anuradha          2
Saturn   Mesha (Aries)         16°32'52"   Bharani           1
Rahu     Karka (Cancer)        11°12'13"   Pushya            3
Ketu     Makara (Capricorn)    11°12'13"   Shravana          1
```

The command also prints whole-sign houses and the Vimshottari mahadasha table.

## Python

```python
from datetime import datetime, timedelta, timezone
from vedic_calc import to_astro_time, planet_positions, ascendant

ist = timezone(timedelta(hours=5, minutes=30))
t = to_astro_time(datetime(2000, 1, 1, 12, 0, tzinfo=ist))
for p in planet_positions(t):
    print(p.name, p.rashi, round(p.degree_in_rashi, 2), p.nakshatra, p.pada)
print(ascendant(t, 28.6139, 77.2090).rashi)
```

## Accuracy and limits

- Positions come from [astronomy-engine](https://github.com/cosinekitty/astronomy) (MIT).
- Ayanamsa is **Lahiri**, from a linear precession model, good to about an arc-minute for 1900-2100.
- Rahu/Ketu use the **mean** node.
- Houses are **whole sign** only. No other house systems, divisional charts or yogas yet.
- Always compare against a trusted tool before relying on it for anything important.

## Roadmap

Panchang (tithi, yoga, karana), navamsa and other vargas, true node option, antardasha, more ayanamsas. Issues and PRs welcome.

## Develop

```bash
pip install -e . pytest
pytest
```

## License

MIT
