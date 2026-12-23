# dubai-sunlight (Python)

Which side of a Dubai home gets the sun, when, and how strongly. Standard library only, Python 3.9+.

```python
import dubai_sunlight as sun
from datetime import datetime

sun.sun_times(2027, 6, 21)["sunrise"]            # datetime(2027, 6, 21, 5, 29, 23, 777738)  Dubai time
w = sun.wall_sun(datetime(2027, 7, 15, 16, 0), "W")  # naive datetimes are Dubai time (UTC+4)
w["sun_on_wall"], round(w["total"])               # (True, 565)  W/m2, cloudless sky
# a west window, glass from 0.9 to 2.4 m, under a 2 m balcony, at 5:30 pm in July
p = sun.sun_position(datetime(2027, 7, 15, 17, 30))
sun.sun_reach(p["altitude"], p["azimuth"], 270, sill=0.9, head=2.4, overhang=2.0)["far"]   # 4.08 m into the room
```

Modelled for a cloudless sky; shade from other buildings is not included. Full documentation, tables and the
interactive compass: https://github.com/taza-ae/dubai-sunlight

Source: Taza (https://taza.ae), dubai-sunlight. MIT licence.
