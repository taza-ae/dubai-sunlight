"""Clear-sky model vs ERA5 hours with no cloud over Dubai, 2023-2025 (Open-Meteo archive).

ERA5 radiation is the mean over the hour before the time stamp, so the model is taken at
the middle of that hour. Hours with cloud_cover 0 and the sun above 15 degrees only.
Writes reference/CLEARSKY-CHECK.md. Needs work/raw/era5.json (see METHOD.md for the URL).
Run: python tools/check_clearsky.py path/to/era5.json
"""
import json, os, sys, statistics as st
from datetime import datetime, timedelta, timezone
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python", "src"))
import dubai_sunlight as s

h = json.load(open(sys.argv[1]))["hourly"]
by = {m: {"ghi": [], "dni": [], "dhi": []} for m in range(1, 13)}
for i, t in enumerate(h["time"]):
    if h["cloud_cover"][i] != 0 or h["shortwave_radiation"][i] is None:
        continue
    mid = datetime.fromisoformat(t).replace(tzinfo=timezone.utc) - timedelta(minutes=30)
    p = s.sun_position(mid)
    if p["altitude"] < 15:
        continue
    m = mid.month
    c = s.dubai_clear_sky(p["zenith"], m, p["distance_au"])
    for k, src in (("ghi", "shortwave_radiation"), ("dni", "direct_normal_irradiance"), ("dhi", "diffuse_radiation")):
        if h[src][i] is not None and h[src][i] > 0:
            by[m][k].append(c[k] / h[src][i])
lines = ["# Clear-sky model vs ERA5 cloudless hours, Dubai 2023-2025", "",
         "Median of model / ERA5 for hours ERA5 marks as 0% cloud, sun above 15 degrees. 1.00 = same.",
         "ERA5 is itself a model (a reanalysis), not a ground measurement; it treats aerosol with a climatology.", "",
         "| month | hours | GHI ratio | DNI ratio | DHI ratio |", "|---|---|---|---|---|"]
allg = []
for m in range(1, 13):
    g, d, f = by[m]["ghi"], by[m]["dni"], by[m]["dhi"]
    allg += g
    if g:
        lines.append("| %d | %d | %.2f | %.2f | %.2f |" % (m, len(g), st.median(g), st.median(d) if d else 0, st.median(f) if f else 0))
lines += ["", "All months, GHI: median ratio %.3f over %d hours." % (st.median(allg), len(allg))]
open(os.path.join(ROOT, "reference", "CLEARSKY-CHECK.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
