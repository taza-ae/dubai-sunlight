# Method

Everything here is geometry, astronomy and one published clear-sky model. No real building is used anywhere.
Shade from other buildings is not included.

## 1. Place and time

- Central Dubai: 25.2048 N, 55.2708 E, sea level. Gulf Standard Time, UTC+4, no daylight saving.
- Tables cover the calendar year 2027, sampled every minute (at the middle of each minute). The sun's yearly cycle
  repeats closely: another year moves sunrise and sunset by about a minute and the angles by a fraction of a degree.
- Across the emirate (Hatta to Jebel Ali, about 120 km east to west) sunrise and sunset shift by up to about four
  minutes; the angles change by much less than a degree.

## 2. Where the sun is

NOAA's solar calculator formulas (NOAA Global Monitoring Laboratory, after Jean Meeus, *Astronomical Algorithms*):
the sun's apparent longitude, the obliquity of the ecliptic, the declination and the equation of time from the
Julian century; the hour angle from true solar time; altitude and azimuth from the spherical triangle. Refraction
uses NOAA's piecewise approximation. Sunrise and sunset are when the sun's centre is 0.833° below the horizon
(refraction plus the sun's radius), iterated four times on the day's own declination and equation of time.

Checked against NASA JPL Horizons, the US Naval Observatory and NREL's Solar Position Algorithm: see
[reference/ACCURACY.md](reference/ACCURACY.md). `tools/check_reference.py` reruns the comparison.

## 3. Sun on a wall

A wall is vertical and its outward face points to azimuth `w` (0 = north, 90 = east). The sun is **on** the wall
when it is above the horizon (apparent altitude above 0°) and

    cos(i) = cos(altitude) × cos(sun azimuth − w) > 0.

"Hours of direct sun" counts the minutes when that holds. A grazing sun counts too: the hours say when the wall is
lit at all, and the energy columns say how much.

## 4. How strong: the clear-sky model

Direct normal (DNI), diffuse horizontal (DHI) and global horizontal (GHI) sunlight come from the **Bird and Hulstrom
(1981)** broadband clear-sky model (R. E. Bird and R. L. Hulstrom, *A simplified clear sky model for direct and diffuse
insolation on horizontal surfaces*, SERI/TR-642-761, Solar Energy Research Institute). It is public, short, widely
tested (for example in C. A. Gueymard, *Clear-sky irradiance predictions for solar resource mapping and large-scale
applications*, Solar Energy 86, 2012) and implemented in NREL's and pvlib's libraries; ours matches pvlib's
`clearsky.bird` within 0.2 W/m² on the same inputs.

Inputs for each month, Dubai:

| Input | Value | Source |
|---|---|---|
| Aerosol optical depth at 550 nm | monthly median of daytime hours 08:00-16:00, 2023-2025, from 0.22 (January) to 0.65 (July) | Copernicus Atmosphere Monitoring Service (CAMS) global forecasts, through the Open-Meteo air-quality API |
| Aerosol optical depth at 500 and 380 nm | from 550 nm with an Ångström exponent of 0.5 (assumed; mixed desert dust and sea salt) | assumption |
| Precipitable water | monthly median, 1.7 cm (January) to 3.9 cm (August) | ERA5 total column water vapour, through the Open-Meteo archive API |
| Surface pressure | monthly median, 995 to 1018 hPa | ERA5, same source |
| Ozone | 0.30 atm-cm | typical for 25° N (assumption) |
| Ground reflectance | 0.25 | assumption for sand, paving and pale buildings |
| Solar constant | 1367 W/m², scaled by the earth-sun distance | the value the model was built with |

Medians, not means, so that dust storms do not set the "clear day". The values are in
[`data/sky-monthly.csv`](data/sky-monthly.csv) and in the code.

**Check.** Over the 5,427 hours in 2023-2025 that ERA5 marks as cloudless (sun above 15°), the model gives about 7%
more sun on flat ground than ERA5 ([reference/CLEARSKY-CHECK.md](reference/CLEARSKY-CHECK.md)). ERA5 is itself a model
and treats aerosol from a climatology, so this is a consistency check, not a measurement. A clear-sky model should sit
at or above typical cloudless days; read the energy columns as "a clear day", not "an average day".

## 5. From the sky to the wall

    on the wall = DNI × max(0, cos i)          direct sun
                + DHI × (1 + cos 90°) / 2      sky light, isotropic: half the sky is in front of a vertical wall
                + GHI × 0.25 × (1 − cos 90°) / 2   light reflected from the ground

The isotropic sky is the simplest standard transposition. It understates the bright ring of sky around the sun
(a model such as Perez's would add some energy to walls facing the sun) and overstates sky light on walls facing
away from it. The direct part, which dominates on sunlit walls, is exact geometry.

## 6. How far the sun reaches into a room

For a window in a vertical wall with the glass from height `sill` to `head` above the floor, and a balcony slab or
canopy `overhang` metres deep right above the head (the flat above, in a tower):

- profile angle `p`: tan p = tan(altitude) / cos(sun azimuth − w), the sun's height seen in a section square to the wall;
- the overhang's shadow falls `overhang × tan p` down the glass; the lit glass runs from `sill` to `head − overhang × tan p`;
- sun reaches the floor from `sill / tan p` to `(head − overhang × tan p) / tan p` metres from the glass, measured square to the wall.

This assumes a window wide enough that its sides do not matter, a flat floor and no parapet. The demo page draws the
lit floor patch for each window by moving the window along the sun's direction by those distances.

## 7. Tables

`tools/make_data.py` builds every table from the code; CI rebuilds them and checks they come out byte for byte the
same. Hourly rows are averages over all days of the month: `sun_minutes` is the average number of minutes in that
clock hour when the sun was on the wall. Energy is summed minute by minute (W/m² × 1/60 h).

## 8. The demo page

[`docs/`](docs/) uses the same JavaScript library, copied to `docs/sunlight.js`. The flat drawn there is generic: a
12 × 10 m plan with four rooms and windows on all four sides. It is not any real building.
