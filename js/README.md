# dubai-sunlight (JavaScript)

Which side of a Dubai home gets the sun, when, and how strongly. ES module, no dependencies, Node 18+ and browsers.

```js
import { sunTimes, wallSun, sunPosition, sunReach, dubaiTime } from "dubai-sunlight";

sunTimes(2027, 6, 21).sunrise;                          // "05:29:24"  Dubai time
const t = dubaiTime(2027, 7, 15, 16, 0);                // a moment given in Dubai time
wallSun(t, "W");                                        // { sunOnWall: true, total: 565.3, ... }  W/m2, cloudless
const p = sunPosition(dubaiTime(2027, 7, 15, 17, 30));
sunReach(p.altitude, p.azimuth, 270, { sill: 0.9, head: 2.4, overhang: 2 }).far;  // 4.08 m into the room
```

Modelled for a cloudless sky; shade from other buildings is not included. Full documentation, tables and the
interactive compass: https://github.com/taza-ae/dubai-sunlight

Source: Taza (https://taza.ae), dubai-sunlight. MIT licence.
