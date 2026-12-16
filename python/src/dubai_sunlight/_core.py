"""Sun position, sun on walls and clear-sky strength for Dubai. Standard library only.

Sun position follows NOAA's solar calculator (Meeus-based formulas, with NOAA's
refraction correction). Clear-sky strength follows the Bird and Hulstrom (1981)
broadband model. Walls are vertical; sky and ground light on them is isotropic.
Shade from other buildings is NOT included anywhere.
"""
import math
from datetime import datetime, timedelta, timezone

DUBAI_LAT = 25.2048
DUBAI_LON = 55.2708
DUBAI_TZ = 4.0  # Gulf Standard Time, UTC+4, no daylight saving

DIRECTIONS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
              "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]

# Clear-sky inputs for Dubai by month (index 0 = January). Medians of daytime hours,
# 2023-2025: aerosol optical depth at 550 nm from CAMS, precipitable water and surface
# pressure from ERA5 (both through Open-Meteo). See METHOD.md.
DUBAI_AOD550 = [0.22, 0.31, 0.29, 0.30, 0.32, 0.42, 0.65, 0.61, 0.45, 0.32, 0.25, 0.28]
DUBAI_WATER_CM = [1.72, 1.74, 1.78, 1.67, 1.93, 2.49, 3.58, 3.88, 2.97, 2.74, 2.16, 1.85]
DUBAI_PRESSURE_HPA = [1017.8, 1016.0, 1013.5, 1008.9, 1005.1, 998.3,
                      995.4, 998.6, 1002.6, 1009.8, 1014.7, 1016.8]
ANGSTROM_ALPHA = 0.5   # assumed wavelength exponent for dust-and-sea-salt aerosol
OZONE_CM = 0.30        # total ozone column, atm-cm
GROUND_ALBEDO = 0.25   # share of light the ground and surroundings reflect
SOLAR_CONSTANT = 1367.0  # W/m2, the value Bird and Hulstrom used

_R = math.pi / 180.0


class SunlightError(ValueError):
    pass


def direction_azimuth(direction):
    """'W' -> 270.0. Accepts one of the 16 compass names or a number of degrees."""
    if isinstance(direction, (int, float)):
        return float(direction) % 360.0
    d = str(direction).strip().upper()
    if d not in DIRECTIONS:
        raise SunlightError("unknown direction %r; use one of %s or degrees" % (direction, ", ".join(DIRECTIONS)))
    return DIRECTIONS.index(d) * 22.5


def direction_name(azimuth):
    """270 -> 'W'. Nearest of the 16 compass points."""
    return DIRECTIONS[int(math.floor(((azimuth % 360.0) + 11.25) / 22.5)) % 16]


def _to_utc(when):
    if not isinstance(when, datetime):
        raise SunlightError("when must be a datetime")
    if when.tzinfo is None:  # naive = Dubai local time
        when = when.replace(tzinfo=timezone(timedelta(hours=DUBAI_TZ)))
    return when.astimezone(timezone.utc)


def julian_day(when):
    """Julian day of a moment (datetime; naive is read as Dubai time)."""
    u = _to_utc(when)
    ms = (u - datetime(1970, 1, 1, tzinfo=timezone.utc)).total_seconds()
    return ms / 86400.0 + 2440587.5


def _solar_terms(jd):
    """Declination (deg), equation of time (min), earth-sun distance (AU). NOAA formulas."""
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = m * _R
    c = (math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t))
         + math.sin(2 * mr) * (0.019993 - 0.000101 * t)
         + math.sin(3 * mr) * 0.000289)
    true_long = l0 + c
    true_anom = m + c
    dist = (1.000001018 * (1 - e * e)) / (1 + e * math.cos(true_anom * _R))
    omega = 125.04 - 1934.136 * t
    app_long = true_long - 0.00569 - 0.00478 * math.sin(omega * _R)
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    eps = eps0 + 0.00256 * math.cos(omega * _R)
    decl = math.asin(math.sin(eps * _R) * math.sin(app_long * _R)) / _R
    y = math.tan(eps * _R / 2) ** 2
    l0r = l0 * _R
    eot = 4 / _R * (y * math.sin(2 * l0r) - 2 * e * math.sin(mr)
                    + 4 * e * y * math.sin(mr) * math.cos(2 * l0r)
                    - 0.5 * y * y * math.sin(4 * l0r) - 1.25 * e * e * math.sin(2 * mr))
    return decl, eot, dist


def refraction(elevation):
    """Atmospheric refraction in degrees for a true elevation in degrees (NOAA)."""
    if elevation > 85.0:
        return 0.0
    te = math.tan(elevation * _R)
    if elevation > 5.0:
        r = 58.1 / te - 0.07 / te ** 3 + 0.000086 / te ** 5
    elif elevation > -0.575:
        r = 1735.0 + elevation * (-518.2 + elevation * (103.4 + elevation * (-12.79 + elevation * 0.711)))
    else:
        r = -20.774 / te
    return r / 3600.0


def sun_position(when, lat=DUBAI_LAT, lon=DUBAI_LON):
    """Where the sun is at a moment.

    Returns altitude (degrees above the horizon, refraction included), azimuth
    (degrees clockwise from north), zenith, declination, equation of time (minutes)
    and earth-sun distance (AU).
    """
    jd = julian_day(when)
    decl, eot, dist = _solar_terms(jd)
    u = _to_utc(when)
    minutes = u.hour * 60 + u.minute + u.second / 60.0 + u.microsecond / 6e7
    tst = (minutes + eot + 4 * lon) % 1440.0
    ha = tst / 4.0 - 180.0
    latr, dr, har = lat * _R, decl * _R, ha * _R
    cz = math.sin(latr) * math.sin(dr) + math.cos(latr) * math.cos(dr) * math.cos(har)
    cz = max(-1.0, min(1.0, cz))
    zen = math.acos(cz) / _R
    az = (math.atan2(math.sin(har), math.cos(har) * math.sin(latr) - math.tan(dr) * math.cos(latr)) / _R + 180.0) % 360.0
    alt = 90.0 - zen
    alt_app = alt + refraction(alt)
    return {"altitude": alt_app, "azimuth": az, "zenith": 90.0 - alt_app, "true_altitude": alt,
            "declination": decl, "equation_of_time": eot, "distance_au": dist}


def _utc_minutes_event(y, mo, d, lat, lon, kind):
    """Minutes after 00:00 UTC of sunrise, solar noon or sunset on a civil date (NOAA, iterated)."""
    base = datetime(y, mo, d, tzinfo=timezone.utc)
    guess = 720.0 - 4 * lon
    for _ in range(4):
        jd = julian_day(base + timedelta(minutes=guess))
        decl, eot, _d = _solar_terms(jd)
        if kind == "noon":
            guess = 720.0 - 4 * lon - eot
            continue
        latr, dr = lat * _R, decl * _R
        x = math.cos(90.833 * _R) / (math.cos(latr) * math.cos(dr)) - math.tan(latr) * math.tan(dr)
        if abs(x) > 1:
            return None
        ha = math.acos(x) / _R
        guess = 720.0 - 4 * (lon + (ha if kind == "rise" else -ha)) - eot
    return guess


def sun_times(year, month, day, lat=DUBAI_LAT, lon=DUBAI_LON, tz=DUBAI_TZ):
    """Sunrise, solar noon and sunset on a date, as local datetimes (naive, in `tz` hours).

    Also the day length in minutes, the azimuths where the sun rises and sets, and
    the sun's altitude at solar noon.
    """
    local0 = datetime(year, month, day)
    out = {}
    for kind in ("rise", "noon", "set"):
        m = _utc_minutes_event(year, month, day, lat, lon, kind)
        out[kind] = None if m is None else local0 + timedelta(minutes=m + tz * 60.0)
    res = {"sunrise": out["rise"], "solar_noon": out["noon"], "sunset": out["set"]}
    for k, v in (("sunrise_min", "rise"), ("solar_noon_min", "noon"), ("sunset_min", "set")):
        res[k] = None if out[v] is None else (out[v] - local0).total_seconds() / 60.0
    res["day_length_minutes"] = (out["set"] - out["rise"]).total_seconds() / 60.0 if out["rise"] and out["set"] else None
    aware = lambda t: t.replace(tzinfo=timezone(timedelta(hours=tz)))
    res["sunrise_azimuth"] = sun_position(aware(out["rise"]), lat, lon)["azimuth"] if out["rise"] else None
    res["sunset_azimuth"] = sun_position(aware(out["set"]), lat, lon)["azimuth"] if out["set"] else None
    res["noon_altitude"] = sun_position(aware(out["noon"]), lat, lon)["altitude"]
    return res


def incidence_cos(altitude, azimuth, wall_azimuth):
    """Cosine of the angle between the sun's rays and the outward normal of a vertical wall.

    Above 0 the sun shines on the wall; 0 or below, the wall is in its own shade.
    """
    if altitude <= 0:
        return 0.0
    return math.cos(altitude * _R) * math.cos((azimuth - wall_azimuth) * _R)


def sun_on_wall(altitude, azimuth, wall):
    """True if the sun is up and in front of a vertical wall facing `wall` (name or degrees)."""
    return incidence_cos(altitude, azimuth, direction_azimuth(wall)) > 0


def air_mass(zenith):
    """Relative optical air mass, Kasten (1966), the form Bird and Hulstrom used."""
    if zenith >= 90:
        return None
    return 1.0 / (math.cos(zenith * _R) + 0.15 * (93.885 - zenith) ** -1.25)


def bird_clear_sky(zenith, aod500, aod380, water_cm, pressure_hpa=1013.25, ozone_cm=OZONE_CM,
                   albedo=GROUND_ALBEDO, dni_extra=SOLAR_CONSTANT, asymmetry=0.85):
    """Bird and Hulstrom (1981) clear-sky model. Returns dni, dhi, ghi in W/m2."""
    am = air_mass(zenith)
    if am is None:
        return {"dni": 0.0, "dhi": 0.0, "ghi": 0.0}
    amp = am * pressure_hpa / 1013.25
    t_r = math.exp(-0.0903 * amp ** 0.84 * (1.0 + amp - amp ** 1.01))
    o3 = ozone_cm * am
    t_o = 1.0 - 0.1611 * o3 * (1.0 + 139.48 * o3) ** -0.3034 - 0.002715 * o3 / (1.0 + 0.044 * o3 + 0.0003 * o3 * o3)
    t_um = math.exp(-0.0127 * amp ** 0.26)
    w = water_cm * am
    t_w = 1.0 - 2.4959 * w / ((1.0 + 79.034 * w) ** 0.6828 + 6.385 * w)
    ta = 0.2758 * aod380 + 0.35 * aod500
    t_a = math.exp(-(ta ** 0.873) * (1.0 + ta - ta ** 0.7088) * am ** 0.9108)
    t_aa = 1.0 - 0.1 * (1.0 - am + am ** 1.06) * (1.0 - t_a)
    rs = 0.0685 + (1.0 - asymmetry) * (1.0 - t_a / t_aa)
    dni = 0.9662 * dni_extra * t_a * t_w * t_um * t_o * t_r
    cz = math.cos(zenith * _R)
    direct_h = dni * cz
    sky = (dni_extra * cz * 0.79 * t_o * t_um * t_w * t_aa
           * (0.5 * (1.0 - t_r) + asymmetry * (1.0 - t_a / t_aa)) / (1.0 - am + am ** 1.02))
    ghi = (direct_h + sky) / (1.0 - albedo * rs)
    return {"dni": dni, "dhi": ghi - direct_h, "ghi": ghi}


def dubai_clear_sky(zenith, month, distance_au=1.0):
    """Clear-sky dni, dhi, ghi (W/m2) for Dubai in a month, with that month's dust and moisture."""
    i = int(month) - 1
    a550 = DUBAI_AOD550[i]
    a500 = a550 * (500.0 / 550.0) ** -ANGSTROM_ALPHA
    a380 = a550 * (380.0 / 550.0) ** -ANGSTROM_ALPHA
    return bird_clear_sky(zenith, a500, a380, DUBAI_WATER_CM[i], DUBAI_PRESSURE_HPA[i],
                          dni_extra=SOLAR_CONSTANT / distance_au ** 2)


def wall_irradiance(altitude, azimuth, wall_azimuth, dni, dhi, ghi, albedo=GROUND_ALBEDO):
    """Sun on a vertical wall in W/m2: beam, sky (isotropic), ground-reflected and total."""
    beam = dni * max(0.0, incidence_cos(altitude, azimuth, wall_azimuth))
    sky = dhi * 0.5
    ground = ghi * albedo * 0.5
    return {"beam": beam, "sky": sky, "ground": ground, "total": beam + sky + ground}


def wall_sun(when, wall, lat=DUBAI_LAT, lon=DUBAI_LON):
    """Everything about one wall at one moment in Dubai: sun position, whether the sun is on it,
    and modelled cloudless W/m2. `wall` is a compass name ('W') or degrees."""
    p = sun_position(when, lat, lon)
    waz = direction_azimuth(wall)
    month = _to_utc(when).astimezone(timezone(timedelta(hours=DUBAI_TZ))).month
    sky = dubai_clear_sky(p["zenith"], month, p["distance_au"]) if p["altitude"] > 0 else {"dni": 0.0, "dhi": 0.0, "ghi": 0.0}
    w = wall_irradiance(p["altitude"], p["azimuth"], waz, sky["dni"], sky["dhi"], sky["ghi"])
    return {"altitude": p["altitude"], "azimuth": p["azimuth"], "sun_on_wall": w["beam"] > 0,
            "incidence_cos": incidence_cos(p["altitude"], p["azimuth"], waz),
            "dni": sky["dni"], "dhi": sky["dhi"], "ghi": sky["ghi"],
            "beam": w["beam"], "sky": w["sky"], "ground": w["ground"], "total": w["total"]}


def profile_angle(altitude, azimuth, wall_azimuth):
    """Vertical shadow angle (degrees): the sun's height as seen in a section cut square to the wall."""
    c = math.cos((azimuth - wall_azimuth) * _R)
    if altitude <= 0 or c <= 0:
        return None
    return math.atan(math.tan(altitude * _R) / c) / _R


def sun_reach(altitude, azimuth, wall_azimuth, sill=0.0, head=2.4, overhang=0.0):
    """How far direct sun reaches across the floor through a window in a vertical wall.

    sill and head: heights of the bottom and top of the glass above the floor (m).
    overhang: depth of a balcony slab or canopy right above the window head (m).
    Distances are measured square to the wall, for a window wide enough that its sides
    do not matter. Returns near and far edges of the sunlit floor strip (m), or
    in_room False when no direct sun reaches the floor.
    """
    if head <= sill:
        raise SunlightError("head must be above sill")
    pa = profile_angle(altitude, azimuth, wall_azimuth)
    if pa is None:
        return {"in_room": False, "near": None, "far": None, "profile_angle": None, "glass_sunlit": 0.0}
    t = math.tan(pa * _R)
    shade_drop = overhang * t  # how far the overhang's shadow falls down the glass
    lit_top = head - shade_drop
    if lit_top <= sill:
        return {"in_room": False, "near": None, "far": None, "profile_angle": pa, "glass_sunlit": 0.0}
    near = sill / t
    far = lit_top / t
    return {"in_room": True, "near": near, "far": far, "profile_angle": pa,
            "glass_sunlit": (lit_top - sill) / (head - sill)}
