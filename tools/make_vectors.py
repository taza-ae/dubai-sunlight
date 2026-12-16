"""Write tests/vectors.json: shared test cases that the Python and JavaScript code must both pass.
Expected values come from the Python code; reference/ACCURACY.md shows how that code compares with
JPL Horizons, USNO and NREL SPA. Run: python tools/make_vectors.py"""
import json, os, sys, random
from datetime import datetime, timezone, timedelta
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python", "src"))
import dubai_sunlight as s

rnd = random.Random(2027)
V = {"note": "Shared test vectors for dubai-sunlight (Python and JavaScript). Times are UTC ISO strings.",
     "position": [], "times": [], "clear_sky": [], "wall_sun": [], "reach": [], "directions": []}
for _ in range(60):
    t = datetime(2020, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=rnd.randrange(0, 15 * 365 * 1440))
    lat, lon = (s.DUBAI_LAT, s.DUBAI_LON) if rnd.random() < 0.7 else (round(rnd.uniform(-60, 60), 4), round(rnd.uniform(-180, 180), 4))
    p = s.sun_position(t, lat, lon)
    V["position"].append({"utc": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "lat": lat, "lon": lon,
                          **{k: p[k] for k in ("altitude", "azimuth", "declination", "equation_of_time", "distance_au")}})
for m in range(1, 13):
    for d in (1, 15):
        r = s.sun_times(2027, m, d)
        V["times"].append({"date": [2027, m, d], **{k: r[k] for k in ("sunrise_min", "solar_noon_min", "sunset_min",
                           "day_length_minutes", "sunrise_azimuth", "sunset_azimuth", "noon_altitude")}})
for z in (0, 20, 45, 60, 75, 85, 89.5):
    for m in (1, 7):
        V["clear_sky"].append({"zenith": z, "month": m, **s.dubai_clear_sky(z, m)})
for _ in range(40):
    t = datetime(2027, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=rnd.randrange(0, 365 * 1440))
    wall = rnd.choice(s.DIRECTIONS)
    w = s.wall_sun(t, wall)
    V["wall_sun"].append({"utc": t.strftime("%Y-%m-%dT%H:%M:%SZ"), "wall": wall,
                          **{k: w[k] for k in ("altitude", "azimuth", "sun_on_wall", "beam", "sky", "ground", "total")}})
for _ in range(40):
    alt, az, waz = rnd.uniform(-5, 89), rnd.uniform(0, 360), rnd.choice(range(0, 360, 45))
    sill, head, ov = rnd.choice([0, 0.5, 0.9]), rnd.choice([2.1, 2.4, 2.7]), rnd.choice([0, 1.2, 2.0, 3.0])
    r = s.sun_reach(alt, az, waz, sill=sill, head=head, overhang=ov)
    V["reach"].append({"altitude": alt, "azimuth": az, "wall_azimuth": waz, "sill": sill, "head": head, "overhang": ov,
                       "in_room": r["in_room"], "near": r["near"], "far": r["far"], "glass_sunlit": r["glass_sunlit"]})
for d in s.DIRECTIONS:
    V["directions"].append({"name": d, "azimuth": s.direction_azimuth(d)})
json.dump(V, open(os.path.join(ROOT, "tests", "vectors.json"), "w"), indent=1)
print({k: len(v) for k, v in V.items() if isinstance(v, list)})
