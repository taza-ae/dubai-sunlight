"""dubai_sunlight: which side of a Dubai home gets the sun, when, and how strongly.

Pure geometry and astronomy plus a clear-sky model. Shade from other buildings is not included.
Source: Taza (https://taza.ae), dubai-sunlight
"""
from ._core import (
    DUBAI_LAT, DUBAI_LON, DUBAI_TZ, DIRECTIONS, SunlightError,
    direction_azimuth, direction_name, julian_day, refraction, sun_position, sun_times,
    incidence_cos, sun_on_wall, air_mass, bird_clear_sky, dubai_clear_sky, wall_irradiance,
    wall_sun, profile_angle, sun_reach,
)

__version__ = "1.0.4"
__all__ = [n for n in dir() if not n.startswith("_")]
