"""Build the tables in data/ for central Dubai (25.2048 N, 55.2708 E) and the year 2027.
Every minute of the year is sampled. Run: python tools/make_data.py   (about a minute)"""
import csv, math, os, sys
from datetime import datetime, timedelta, timezone
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python", "src"))
import dubai_sunlight as s
from dubai_sunlight import _core as c

YEAR = 2027
DATA = os.environ.get("DATA_DIR") or os.path.join(ROOT, "data")
GST = timezone(timedelta(hours=4))
DIRS = [(d, s.direction_azimuth(d)) for d in s.DIRECTIONS]
fmt = lambda m: "%02d:%02d" % divmod(int(round(m)) % 1440, 60)


def write(name, header, rows):
    p = os.path.join(DATA, name)
    with open(p, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)
    print(name, len(rows))


daily, hourly, monthly, sky = [], {}, {}, {}
periods15 = {}
day = datetime(YEAR, 1, 1)
while day.year == YEAR:
    m = day.month
    t = s.sun_times(YEAR, m, day.day)
    daily.append([day.strftime("%Y-%m-%d"), fmt(t["sunrise_min"]), fmt(t["solar_noon_min"]), fmt(t["sunset_min"]),
                  round(t["day_length_minutes"]), round(t["sunrise_azimuth"], 1), round(t["sunset_azimuth"], 1),
                  round(t["noon_altitude"], 1)])
    sk = sky.setdefault(m, {"days": 0, "ghi": 0.0, "dni": 0.0, "dhi": 0.0, "len": 0.0})
    sk["days"] += 1; sk["len"] += t["day_length_minutes"]
    on_prev = {d: False for d, _ in DIRS}; spans = {d: [] for d, _ in DIRS}
    for minute in range(int(t["sunrise_min"]) - 2, int(t["sunset_min"]) + 3):
        when = (day + timedelta(minutes=minute + 0.5)).replace(tzinfo=GST)
        p = s.sun_position(when)
        if p["altitude"] <= 0:
            continue
        cs = s.dubai_clear_sky(p["zenith"], m, p["distance_au"])
        sk["ghi"] += cs["ghi"] / 60; sk["dni"] += cs["dni"] / 60; sk["dhi"] += cs["dhi"] / 60
        hr = minute // 60
        for d, waz in DIRS:
            w = s.wall_irradiance(p["altitude"], p["azimuth"], waz, cs["dni"], cs["dhi"], cs["ghi"])
            h = hourly.setdefault((m, hr, d), [0, 0.0, 0.0])
            on = w["beam"] > 0
            h[0] += on; h[1] += w["total"] / 60; h[2] += w["beam"] / 60
            mo = monthly.setdefault((m, d), {"min": 0, "tot": 0.0, "beam": 0.0, "pm_min": 0, "pm_tot": 0.0, "peak": 0.0})
            mo["min"] += on; mo["tot"] += w["total"] / 60; mo["beam"] += w["beam"] / 60
            mo["peak"] = max(mo["peak"], w["total"])
            if minute >= 15 * 60:
                mo["pm_min"] += on; mo["pm_tot"] += w["total"] / 60
            if day.day == 15:
                if on and not on_prev[d]:
                    spans[d].append([minute, minute])
                if on:
                    spans[d][-1][1] = minute + 1
                on_prev[d] = on
    if day.day == 15:
        periods15[m] = spans
    day += timedelta(days=1)

ndays = {m: sky[m]["days"] for m in sky}
write("sun-daily.csv", ["date", "sunrise", "solar_noon", "sunset", "day_length_min", "sunrise_azimuth",
                        "sunset_azimuth", "noon_altitude"], daily)
rows = []
for (m, hr, d), (mins, tot, beam) in sorted(hourly.items(), key=lambda x: (x[0][0], x[0][1], s.DIRECTIONS.index(x[0][2]))):
    n = ndays[m]
    rows.append([m, "%02d:00" % hr, d, s.direction_azimuth(d), round(mins / n, 1), round(tot / n, 1), round(beam / n, 1)])
write("wall-sun-hourly.csv", ["month", "hour", "wall_faces", "wall_azimuth", "sun_minutes", "clear_sky_wh_m2",
                              "direct_wh_m2"], rows)
rows = []
for m in range(1, 13):
    for d, waz in DIRS:
        mo = monthly[(m, d)]; n = ndays[m]
        sp = "; ".join("%s-%s" % (fmt(a), fmt(b)) for a, b in periods15[m][d]) or "none"
        rows.append([m, d, waz, round(mo["min"] / n / 60, 2), round(mo["pm_min"] / n / 60, 2), sp,
                     round(mo["tot"] / n / 1000, 2), round(mo["beam"] / n / 1000, 2), round(mo["pm_tot"] / n / 1000, 2),
                     round(mo["peak"])])
write("wall-sun-monthly.csv", ["month", "wall_faces", "wall_azimuth", "sun_hours_per_day", "sun_hours_after_3pm",
                               "sun_on_wall_15th", "clear_sky_kwh_m2_day", "direct_kwh_m2_day",
                               "clear_sky_kwh_m2_after_3pm", "peak_w_m2"], rows)
rows = []
for m in range(1, 13):
    sk = sky[m]; n = sk["days"]; a = c.DUBAI_AOD550[m - 1]
    rows.append([m, round(sk["len"] / n / 60, 2), a, c.DUBAI_WATER_CM[m - 1], c.DUBAI_PRESSURE_HPA[m - 1],
                 round(sk["ghi"] / n / 1000, 2), round(sk["dni"] / n / 1000, 2), round(sk["dhi"] / n / 1000, 2)])
write("sky-monthly.csv", ["month", "day_length_h", "aod550", "water_cm", "pressure_hpa", "ghi_kwh_m2_day",
                          "dni_kwh_m2_day", "dhi_kwh_m2_day"], rows)
