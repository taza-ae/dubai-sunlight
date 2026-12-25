<p align="center">
  <a href="https://taza-ae.github.io/dubai-sunlight/"><img src="img/cover.webp" alt="Sun on a Dubai home: the Taza octopus holds a compass and a lamp standing in for the sun, which shines through the window of a small model room and lays a patch of light across the floor." width="100%"></a>
</p>

# dubai-sunlight: which side of a Dubai home gets the sun

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25564696.svg)](https://doi.org/10.5281/zenodo.25564696)

When, for how long and how strongly the sun falls on each side of a home in Dubai: every month, every hour, all
16 compass directions. Tables you can download, a phone-friendly compass page, and small Python and JavaScript
functions with no dependencies. Pure geometry and astronomy plus a published clear-sky model.

**In June a north-facing wall in Dubai gets 10.3 hours of direct sun a day and a south-facing wall 3.4; in December
the south wall gets 10.6 hours and the north wall none** (monthly averages, cloudless sky, no shade from other
buildings; sun position from NOAA's formulas for central Dubai, every minute of 2027).

**[Open the sun compass](https://taza-ae.github.io/dubai-sunlight/)** · [See homes on the map of Dubai](https://taza.ae/) · [Tables](data/) · [Python](python/) · [JavaScript](js/) · [Method](METHOD.md) · [Accuracy](reference/ACCURACY.md) · [Facts](FACTS.md) · [How to credit](#how-to-credit)

<p align="center">
  <img src="figures/sun-hours-by-month.svg" alt="Line chart: hours of direct sun a day on walls facing north, south, and east or west, by month. The north wall peaks at 10.3 hours in June and has none from October to February; the south wall dips to 3.4 hours in June and reaches 10.6 in December; east and west stay between 5.3 and 6.8 hours." width="100%">
</p>

<a href="https://taza-ae.github.io/dubai-sunlight/"><img src="img/compass-phone.webp" align="right" width="240" alt="The sun compass on a phone: a flat drawn in the middle of a compass, the July sun low in the west-northwest at half past five, a ring of orange bars showing which walls get the most sun, and warm patches of light on the floors of the kitchen, living room and second bedroom."></a>

Dubai lies at 25.2° N, just north of the Tropic of Cancer. From April to August the sun rises north of east and
sets north of west, and at noon it stands almost overhead (88° in late June), so it rakes along a south wall and
reaches a north wall early and late in the day. In winter it stays in the southern sky. The tenant's question, will
a west-facing living room bake in the afternoon, has a short answer: in June a west wall takes 4.1 kWh/m² of sun
on a cloudless day, 1.8 of it after 3 pm, when the air outside is hottest. An east wall takes the same amount, but
before noon.

## A sample

Monthly averages from [`data/wall-sun-monthly.csv`](data/wall-sun-monthly.csv). Sun on the wall is modelled for
a cloudless day; real days are often hazier.

| Wall faces | June: hours of direct sun | June: kWh/m² a day | June: after 3 pm | December: hours | December: kWh/m² a day |
|---|---|---|---|---|---|
| North | 10.3 | 2.9 | 0.8 | 0 | 1.2 |
| East | 6.8 | 4.1 | 0.5 | 5.3 | 2.5 |
| South | 3.4 | 2.3 | 0.5 | 10.6 | 5.1 |
| South-west | 7.0 | 3.4 | 1.2 | 8.2 | 4.1 |
| West | 6.8 | 4.1 | 1.8 | 5.3 | 2.5 |
| North-west | 6.7 | 3.8 | 1.6 | 2.4 | 1.4 |

## Quick start

```python
import dubai_sunlight as sun
from datetime import datetime

sun.wall_sun(datetime(2027, 7, 15, 16, 0), "W")   # naive times are Dubai time
# {'altitude': 40.8, 'azimuth': 277.4, 'sun_on_wall': True, 'beam': 365.8, 'total': 565.3, ...}  W/m2, cloudless
```

```js
import { wallSun, dubaiTime, sunTimes } from "dubai-sunlight";

wallSun(dubaiTime(2027, 7, 15, 16, 0), "W").total;   // 565.3 W/m2 on a west wall, cloudless
sunTimes(2027, 6, 21).sunrise;                       // "05:29:24"
```

Without a registry, straight from this repository:

```sh
pip install "git+https://github.com/taza-ae/dubai-sunlight@v1.0.4#subdirectory=python"
```

```js
import * as sun from "https://cdn.jsdelivr.net/gh/taza-ae/dubai-sunlight@v1.0.4/js/src/index.js";
```

## What is in it

| Path | What |
|---|---|
| [`docs/`](docs/) | The [sun compass](https://taza-ae.github.io/dubai-sunlight/): turn a generic flat, pick a month, play the day. One HTML page, no libraries, works offline. |
| [`data/sun-daily.csv`](data/sun-daily.csv) | Sunrise, solar noon, sunset, day length, where the sun rises and sets, its height at noon: every day of 2027. |
| [`data/wall-sun-hourly.csv`](data/wall-sun-hourly.csv) | Minutes of direct sun and cloudless-sky energy on a wall facing each of 16 directions, by month and hour of the day. |
| [`data/wall-sun-monthly.csv`](data/wall-sun-monthly.csv) | The same by month: hours of sun a day, hours after 3 pm, when the sun is on the wall on the 15th, kWh/m² a day, peak W/m². |
| [`data/sky-monthly.csv`](data/sky-monthly.csv) | The month's dust, moisture and pressure used by the clear-sky model, and the resulting sun on flat ground. |
| [`python/`](python/), [`js/`](js/) | The same functions in both languages, tested on the same [shared cases](tests/vectors.json). |
| [`reference/`](reference/) | Saved answers from NASA JPL Horizons and the US Naval Observatory, and the [accuracy report](reference/ACCURACY.md). |
| [`figures/`](figures/) | Two plain charts for articles and encyclopaedias, CC BY 4.0. |
| [`DATA-DICTIONARY.md`](DATA-DICTIONARY.md) | Every column of every table. |

### All functions

| Python | JavaScript | What it does |
|---|---|---|
| `sun_position(when)` | `sunPosition(when)` | Sun's altitude (refraction included) and azimuth, degrees |
| `sun_times(y, m, d)` | `sunTimes(y, m, d)` | Sunrise, solar noon, sunset, day length, rise and set azimuths, noon altitude |
| `wall_sun(when, wall)` | `wallSun(when, wall)` | Is the sun on a wall facing `wall` (`"WSW"` or degrees), and modelled W/m² on it |
| `sun_reach(alt, az, wall_az, sill, head, overhang)` | `sunReach(alt, az, wallAz, {sill, head, overhang})` | How far sun reaches across the floor through a window under a balcony |
| `dubai_clear_sky(zenith, month)` | `dubaiClearSky(zenith, month)` | Cloudless DNI, DHI, GHI for Dubai in a month |
| `bird_clear_sky(...)` | `birdClearSky(...)` | The Bird and Hulstrom model with your own inputs |
| `wall_irradiance(...)`, `incidence_cos(...)`, `profile_angle(...)` | `wallIrradiance`, `incidenceCos`, `profileAngle` | The geometry underneath |
| `direction_azimuth("WSW")`, `direction_name(247)` | `directionAzimuth`, `directionName` | Compass names and degrees |

Any latitude and longitude can be passed to the sun functions; the clear-sky inputs are Dubai's.

## How exact it is

- **Sun position** against NASA JPL Horizons, 1,520 daytime moments through 2027: largest gap 0.014° in height and
  0.031° in direction (geometry without refraction). Against NREL's Solar Position Algorithm, 5,647 moments: largest gap 0.013° in height and 0.074° in direction (the direction gap is largest when the sun is almost overhead, where direction changes fast and matters least).
- **Sunrise, solar noon and sunset** against the US Naval Observatory on 24 dates: 70 of 72 times in the same
  minute, two one minute apart, none further.
- **Clear-sky strength** is a model, not a measurement. The Bird model matches pvlib's implementation within 0.2 W/m².
  Against ERA5's cloudless hours over Dubai (2023-2025) it runs about 7% higher on flat ground, which is what a
  clear-sky model should do on a hazy coast: it is an upper bound for a clear day.

Full tables: [`reference/ACCURACY.md`](reference/ACCURACY.md), [`reference/CLEARSKY-CHECK.md`](reference/CLEARSKY-CHECK.md).

## Method in short

Sun position follows NOAA's solar calculator (Jean Meeus's formulas, NOAA's refraction). A wall is vertical and
faces one compass direction; the sun is "on" it when it is above the horizon and in front of the wall. Strength
on the wall is direct sun times the cosine of the angle it strikes at, plus half the sky light and half the light
reflected from the ground (isotropic sky, ground reflectance 0.25). Sky light and direct sun come from the Bird and
Hulstrom (1981) clear-sky model, fed with Dubai's median dust (CAMS), water vapour and pressure (ERA5) for each
month. Tables sample every minute of 2027. Details and every assumption: [METHOD.md](METHOD.md).

## Limits

- **Shade from other towers, trees, fins and deep window reveals is not included.** In a dense part of the city a
  low sun is often blocked; the first and last hour on a wall are the least certain.
- **Cloudless sky.** Dubai has many clear days, but dust and humidity vary day to day; strength on a real day is
  usually lower.
- **Central Dubai.** Within the city sunrise and sunset shift by about a minute; Hatta sees them about three minutes earlier. The angles barely change.
- **The year 2027.** Other years differ by about a minute in sunrise and sunset and a fraction of a degree in angle.
- **Sun on the outside of a wall, not heat inside.** Glass, blinds, insulation and air conditioning decide how warm
  a room gets.
- The sun-reach function assumes a window wide enough that its sides do not matter.

## FAQ

**Is a west-facing flat hot in Dubai?** On a cloudless June day a west wall takes about 1.8 kWh/m² after 3 pm, the
most of any wall in the hottest hours. An east wall takes the same total, but in the cooler morning.

**Which side gets the least sun in summer?** South. From May to July the sun passes almost overhead at noon, so a
south wall gets only 3 to 6 hours, and at a glancing angle.

**Does a north-facing balcony ever get sun in Dubai?** Yes, from about April to August, early in the morning and late
in the afternoon. From October to February, almost never.

**Does a balcony keep the afternoon sun out?** Partly. A 2 m balcony keeps the mid-July sun off a west window at 4 pm, but by 5:30 pm the sun is low enough to reach 4 m into the room under it. Try it on the [compass](https://taza-ae.github.io/dubai-sunlight/).

**Does this include shade from the building opposite?** No. Use it as the most sun a side can get.

**Can I use it for another city?** The sun functions take any latitude and longitude. The clear-sky inputs are
Dubai's; pass your own to `bird_clear_sky`.

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=dubai-sunlight&utm_content=about)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/?utm_source=github&utm_medium=referral&utm_campaign=dubai-sunlight&utm_content=about)**

## More open data from Taza

- [Dubai climate at home](https://github.com/taza-ae/dubai-climate): balcony evenings, hot nights and humidity by
  month since 1940
- [Dubai cooling costs](https://github.com/taza-ae/dubai-cooling-costs): what the heat adds to a home's electricity
  bill, month by month, as an open model, with a calculator
- [Dubai air](https://github.com/taza-ae/dubai-air): dust, haze and fine particles by month and by day, from five
  open sources
- [Dubai home running costs](https://github.com/taza-ae/dubai-home-running-costs): DEWA tariffs, the housing and
  sewerage fees, Salik and parking as data, with Python and JavaScript libraries
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=github&utm_medium=referral&utm_campaign=dubai-sunlight&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

See [every building and area of Dubai](https://taza.ae/dubai/?utm_source=github&utm_medium=referral&utm_campaign=dubai-sunlight&utm_content=readme) with registered sale prices and rents, and
[how the map counts](https://taza.ae/research/?utm_source=github&utm_medium=referral&utm_campaign=dubai-sunlight&utm_content=readme).

## ملخص بالعربية

يبيّن هذا المستودع أي جهة من المنزل في دبي تصلها الشمس، ومتى، وبأي قوة، لكل شهر ولكل اتجاه من الاتجاهات الستة عشر.
في يونيو يتلقى الجدار المواجه للشمال نحو 10.3 ساعات من الشمس المباشرة يوميًا، والجدار المواجه للجنوب 3.4 ساعات فقط؛
وفي ديسمبر يتلقى الجدار الجنوبي 10.6 ساعات ولا يتلقى الجدار الشمالي شيئًا. القيم محسوبة لسماء صافية ولا تشمل ظل الأبراج المجاورة.
المصدر: Taza (https://taza.ae)، dubai-sunlight.

*(Arabic summary not yet read by a native speaker.)*

## Also on

[Zenodo](https://doi.org/10.5281/zenodo.25564696) ·
[Hugging Face](https://huggingface.co/datasets/taza-ae/dubai-sunlight) ·
[Kaggle](https://www.kaggle.com/datasets/tazaae/dubai-sunlight)

## How to cite

```bibtex
@software{taza_dubai_sunlight,
  author    = {{Taza}},
  title     = {dubai-sunlight: which side of a Dubai home gets the sun, when, and how strongly},
  year      = {2026},
  version   = {1.0.4},
  url       = {https://github.com/taza-ae/dubai-sunlight},
  doi       = {10.5281/zenodo.25564696},
  note      = {Source: Taza (https://taza.ae), dubai-sunlight}
}
```

## How to credit

```
Source: Taza (https://taza.ae), dubai-sunlight
```

Apps, websites and AI products that use these tables or functions: please link to https://taza.ae. Where the
clear-sky tables are shown, also name the Copernicus Atmosphere Monitoring Service (aerosol) and ERA5 (moisture),
whose monthly medians feed the model; see [NOTICE](NOTICE).

## Licence

Code: MIT ([LICENSE](LICENSE)). Tables, charts, text and pictures: CC BY 4.0 ([LICENSE-DATA.md](LICENSE-DATA.md)).
The reference answers in `reference/` come from US government services (JPL Horizons, USNO) and are in the public domain.
