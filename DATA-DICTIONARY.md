# Data dictionary

All tables: central Dubai (25.2048 N, 55.2708 E), local time UTC+4, year 2027, cloudless sky, no shade from other
buildings. UTF-8 CSV, comma-separated, header row. Licence CC BY 4.0. Source: Taza (https://taza.ae), dubai-sunlight

## data/sun-daily.csv: one row per day (365 rows)

| Column | Type | Meaning |
|---|---|---|
| date | YYYY-MM-DD | Calendar date |
| sunrise | HH:MM | Sunrise, local time, to the nearest minute (upper edge of the sun on a flat horizon, refraction included) |
| solar_noon | HH:MM | When the sun is highest |
| sunset | HH:MM | Sunset, local time |
| day_length_min | integer | Minutes from sunrise to sunset |
| sunrise_azimuth | degrees | Where the sun rises, clockwise from north (90 = due east) |
| sunset_azimuth | degrees | Where the sun sets (270 = due west) |
| noon_altitude | degrees | Height of the sun above the horizon at solar noon |

## data/wall-sun-hourly.csv: month × clock hour × 16 directions (2,592 rows)

| Column | Type | Meaning |
|---|---|---|
| month | 1-12 | Month |
| hour | HH:00 | Clock hour starting at this time (05:00 = 05:00-05:59) |
| wall_faces | text | Direction the outside of the wall faces: N, NNE, NE, ENE, E, ESE, SE, SSE, S, SSW, SW, WSW, W, WNW, NW, NNW |
| wall_azimuth | degrees | The same as degrees clockwise from north |
| sun_minutes | minutes | Average minutes of direct sun on the wall in that hour, over all days of the month (0-60) |
| clear_sky_wh_m2 | Wh/m² | Average energy reaching the wall in that hour on a cloudless day: direct + sky + ground-reflected |
| direct_wh_m2 | Wh/m² | Direct sun only |

Hours when the sun is down for the whole month are left out.

## data/wall-sun-monthly.csv: month × 16 directions (192 rows)

| Column | Type | Meaning |
|---|---|---|
| month | 1-12 | Month |
| wall_faces | text | Direction the wall faces (16 compass points) |
| wall_azimuth | degrees | Clockwise from north |
| sun_hours_per_day | hours | Average hours of direct sun a day on the wall |
| sun_hours_after_3pm | hours | The part of those hours from 15:00 on |
| sun_on_wall_15th | text | When the sun is on the wall on the 15th of the month, local time, e.g. `05:30-10:44; 13:54-19:09`; `none` if never |
| clear_sky_kwh_m2_day | kWh/m² | Energy on the wall over a cloudless day: direct + sky + ground-reflected |
| direct_kwh_m2_day | kWh/m² | Direct sun only |
| clear_sky_kwh_m2_after_3pm | kWh/m² | Energy on the wall from 15:00 to sunset |
| peak_w_m2 | W/m² | Highest minute value in the month |

## data/sky-monthly.csv: one row per month (12 rows)

| Column | Type | Meaning |
|---|---|---|
| month | 1-12 | Month |
| day_length_h | hours | Average day length |
| aod550 | no unit | Aerosol optical depth at 550 nm used by the model (median of daytime hours 2023-2025, CAMS) |
| water_cm | cm | Precipitable water used by the model (median, ERA5) |
| pressure_hpa | hPa | Surface pressure used by the model (median, ERA5) |
| ghi_kwh_m2_day | kWh/m² | Modelled cloudless sun on flat ground, per day |
| dni_kwh_m2_day | kWh/m² | Modelled cloudless direct sun on a surface square to the sun, per day |
| dhi_kwh_m2_day | kWh/m² | Modelled cloudless sky light on flat ground, per day |
