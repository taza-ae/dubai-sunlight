"""Draw the two charts in figures/ from data/wall-sun-monthly.csv. Plain SVG, light and dark.
Run: python tools/figures.py"""
import csv, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "wall-sun-monthly.csv"))))
get = lambda m, d, k: float(next(r for r in rows if int(r["month"]) == m and r["wall_faces"] == d)[k])
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
COL = {"N": "#3b6fb6", "E": "#2a9d9a", "S": "#e39a1c", "W": "#f0602b"}
NAME = {"N": "north", "E": "east", "S": "south", "W": "west"}
FONT = "-apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
STYLE = """<style>
 .bg{fill:#ffffff}.t{fill:#16294d;font-weight:700}.s{fill:#5b6b7d}.g{stroke:#e3e8ee}.a{fill:#5b6b7d}.src{fill:#7b8896}
 @media (prefers-color-scheme: dark){.bg{fill:#0f2341}.t{fill:#eaf4f6}.s{fill:#a8c0cc}.g{stroke:#264363}.a{fill:#a8c0cc}.src{fill:#8aa6b4}}
</style>"""


def head(w, h, title, desc):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" role="img" aria-labelledby="t d">',
            f'<title id="t">{title}</title><desc id="d">{desc}</desc>', STYLE, f'<rect class="bg" width="{w}" height="{h}"/>']


def chart1():
    W, H, L, R, T, B = 1000, 560, 70, 215, 120, 80
    pw, ph = W - L - R, H - T - B
    x = lambda i: L + i * pw / 11
    y = lambda v: T + ph - v / 12 * ph
    o = head(W, H, "Hours of direct sun a day on walls facing north, east, south and west, Dubai, by month",
             "Line chart. In June a north-facing wall gets about 10 hours of direct sun a day and a south-facing wall about 3; "
             "in December the south wall gets about 10.6 hours and the north wall none. East and west walls get 5 to 7 hours all year. "
             "Cloudless sky, no shade from other buildings.")
    o.append(f'<text x="{L}" y="44" font-size="25" class="t">In summer a north wall in Dubai gets more sun than a south wall</text>')
    o.append(f'<text x="{L}" y="74" font-size="16" class="s">Direct sun a day on a wall facing each way, monthly average. Cloudless, no shade from towers. East and west share a line.</text>')
    for v in range(0, 13, 2):
        o.append(f'<line x1="{L}" x2="{L + pw}" y1="{y(v):.1f}" y2="{y(v):.1f}" class="g" stroke-width="1"/>')
        o.append(f'<text x="{L - 10}" y="{y(v) + 5:.1f}" font-size="13" text-anchor="end" class="a">{v} h</text>')
    for i, m in enumerate(MON):
        o.append(f'<text x="{x(i):.1f}" y="{T + ph + 24}" font-size="13" text-anchor="middle" class="a">{m}</text>')
    for d in "NSW":
        vals = [get(m, d, "sun_hours_per_day") for m in range(1, 13)]
        pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals))
        o.append(f'<polyline points="{pts}" fill="none" stroke="{COL[d]}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>')
        for i, v in enumerate(vals):
            o.append(f'<circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="3.6" fill="{COL[d]}"/>')
        ly = y(vals[-1])
        o.append(f'<text x="{x(11) + 12:.1f}" y="{ly + 5:.1f}" font-size="15" font-weight="700" fill="{COL[d]}">{"East- and west-facing" if d == "W" else NAME[d].capitalize() + "-facing"} {vals[-1]:.1f} h</text>')
    jn, js = get(6, "N", "sun_hours_per_day"), get(6, "S", "sun_hours_per_day")
    o.append(f'<text x="{x(5):.1f}" y="{y(jn) - 14:.1f}" font-size="14" text-anchor="middle" fill="{COL["N"]}" font-weight="700">{jn:.1f} h</text>')
    o.append(f'<text x="{x(5):.1f}" y="{y(js) + 24:.1f}" font-size="14" text-anchor="middle" fill="{COL["S"]}" font-weight="700">{js:.1f} h</text>')
    o.append(f'<text x="{L}" y="{H - 22}" font-size="12.5" class="src">Source: Taza (https://taza.ae), dubai-sunlight. Sun position: NOAA formulas, central Dubai 25.20 N 55.27 E, every minute of 2027. CC BY 4.0</text>')
    o.append("</svg>")
    return "\n".join(o)


def chart2():
    W, H, L, T = 960, 640, 150, 124
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    bw, gap, maxv, pw = 18, 22, 6.0, 660
    o = head(W, H, "Cloudless-sky sun on Dubai walls facing eight directions, June and December, kWh per square metre a day",
             "Bar chart. In June walls facing east and west get the most, about 4.1 kWh per square metre a day, and a south wall the least, 2.3. "
             "In December a south wall gets 5.1 and a north wall 1.3. Modelled with the Bird clear-sky model and Dubai's usual dust and moisture.")
    o.append(f'<text x="40" y="44" font-size="25" class="t">Which wall takes the most sun: June against December</text>')
    o.append(f'<text x="40" y="74" font-size="16" class="s">kWh per square metre over a cloudless day: direct sun plus sky and ground light. Modelled, no shade from towers.</text>')
    o.append(f'<rect x="{L}" y="92" width="14" height="14" rx="3" fill="#f0602b"/><text x="{L + 20}" y="104" font-size="14" class="s">June, daily average</text>')
    o.append(f'<rect x="{L + 170}" y="92" width="14" height="14" rx="3" fill="#3b6fb6"/><text x="{L + 190}" y="104" font-size="14" class="s">December, daily average</text>')
    sx = lambda v: L + v / maxv * pw
    for v in range(0, 7):
        o.append(f'<line x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="{T}" y2="{T + len(dirs) * (2 * bw + gap)}" class="g"/>')
        o.append(f'<text x="{sx(v):.1f}" y="{T + len(dirs) * (2 * bw + gap) + 20}" font-size="13" text-anchor="middle" class="a">{v}</text>')
    for i, d in enumerate(dirs):
        y0 = T + i * (2 * bw + gap) + 4
        lab = {"N": "North", "NE": "North-east", "E": "East", "SE": "South-east", "S": "South", "SW": "South-west", "W": "West", "NW": "North-west"}[d]
        o.append(f'<text x="{L - 12}" y="{y0 + bw + 5}" font-size="15" text-anchor="end" class="t" font-weight="600">{lab}</text>')
        for j, (m, c) in enumerate(((6, "#f0602b"), (12, "#3b6fb6"))):
            v = get(m, d, "clear_sky_kwh_m2_day")
            yy = y0 + j * bw
            o.append(f'<rect x="{L}" y="{yy}" width="{sx(v) - L:.1f}" height="{bw - 3}" rx="3" fill="{c}"/>')
            o.append(f'<text x="{sx(v) + 6:.1f}" y="{yy + bw - 7}" font-size="13" class="s">{v:.1f}</text>')
    o.append(f'<text x="40" y="{H - 22}" font-size="12.5" class="src">Source: Taza (https://taza.ae), dubai-sunlight. Bird clear-sky model with CAMS dust and ERA5 moisture medians for Dubai, 2023-2025. CC BY 4.0</text>')
    o.append("</svg>")
    return "\n".join(o)


os.makedirs(os.path.join(ROOT, "figures"), exist_ok=True)
open(os.path.join(ROOT, "figures", "sun-hours-by-month.svg"), "w").write(chart1())
open(os.path.join(ROOT, "figures", "wall-sun-june-december.svg"), "w").write(chart2())
print("ok")
