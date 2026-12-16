import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import * as s from "../src/index.js";

const V = JSON.parse(readFileSync(new URL("../../tests/vectors.json", import.meta.url)));
const close = (a, b, tol = 1e-7) => (a === null || b === null) ? a === b : Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));
const ck = (a, b, what) => assert.ok(close(a, b), `${what}: ${a} vs ${b}`);

test("sun position", () => {
  for (const v of V.position) {
    const p = s.sunPosition(new Date(v.utc), v.lat, v.lon);
    ck(p.altitude, v.altitude, "altitude"); ck(p.azimuth, v.azimuth, "azimuth");
    ck(p.declination, v.declination, "declination"); ck(p.equationOfTime, v.equation_of_time, "eot");
    ck(p.distanceAu, v.distance_au, "distance");
  }
});

test("sunrise, noon, sunset", () => {
  for (const v of V.times) {
    const r = s.sunTimes(...v.date);
    ck(r.sunriseMin, v.sunrise_min, "rise"); ck(r.solarNoonMin, v.solar_noon_min, "noon");
    ck(r.sunsetMin, v.sunset_min, "set"); ck(r.dayLengthMinutes, v.day_length_minutes, "length");
    ck(r.sunriseAzimuth, v.sunrise_azimuth, "rise az"); ck(r.sunsetAzimuth, v.sunset_azimuth, "set az");
    ck(r.noonAltitude, v.noon_altitude, "noon alt");
  }
});

test("clear sky", () => {
  for (const v of V.clear_sky) {
    const r = s.dubaiClearSky(v.zenith, v.month);
    for (const k of ["dni", "dhi", "ghi"]) ck(r[k], v[k], k);
  }
});

test("wall sun", () => {
  for (const v of V.wall_sun) {
    const r = s.wallSun(new Date(v.utc), v.wall);
    assert.equal(r.sunOnWall, v.sun_on_wall);
    for (const k of ["altitude", "azimuth", "beam", "sky", "ground", "total"]) ck(r[k], v[k], k);
  }
});

test("sun reach", () => {
  for (const v of V.reach) {
    const r = s.sunReach(v.altitude, v.azimuth, v.wall_azimuth, { sill: v.sill, head: v.head, overhang: v.overhang });
    assert.equal(r.inRoom, v.in_room);
    ck(r.near, v.near, "near"); ck(r.far, v.far, "far"); ck(r.glassSunlit, v.glass_sunlit, "glass");
  }
});

test("directions", () => {
  for (const v of V.directions) {
    assert.equal(s.directionAzimuth(v.name), v.azimuth);
    assert.equal(s.directionName(v.azimuth), v.name);
  }
  assert.throws(() => s.directionAzimuth("X"), s.SunlightError);
});
