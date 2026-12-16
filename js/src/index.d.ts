export const DUBAI_LAT: number;
export const DUBAI_LON: number;
export const DUBAI_TZ: number;
export const DIRECTIONS: readonly string[];
export const DUBAI_AOD550: readonly number[];
export const DUBAI_WATER_CM: readonly number[];
export const DUBAI_PRESSURE_HPA: readonly number[];
export const ANGSTROM_ALPHA: number;
export const OZONE_CM: number;
export const GROUND_ALBEDO: number;
export const SOLAR_CONSTANT: number;

export class SunlightError extends Error {}

export type When = Date | number;
export type Wall = string | number;

export interface SunPosition {
  altitude: number; azimuth: number; zenith: number; trueAltitude: number;
  declination: number; equationOfTime: number; distanceAu: number;
}
export interface SunTimes {
  sunrise: string | null; solarNoon: string | null; sunset: string | null;
  sunriseMin: number | null; solarNoonMin: number | null; sunsetMin: number | null;
  sunriseDate: Date | null; solarNoonDate: Date | null; sunsetDate: Date | null;
  dayLengthMinutes: number | null; sunriseAzimuth: number | null; sunsetAzimuth: number | null; noonAltitude: number;
}
export interface Sky { dni: number; dhi: number; ghi: number; }
export interface WallLight { beam: number; sky: number; ground: number; total: number; }
export interface WallSun extends Sky, WallLight {
  altitude: number; azimuth: number; sunOnWall: boolean; incidenceCos: number;
}
export interface Reach { inRoom: boolean; near: number | null; far: number | null; profileAngle: number | null; glassSunlit: number; }

export function directionAzimuth(direction: Wall): number;
export function directionName(azimuth: number): string;
export function dubaiTime(year: number, month: number, day: number, hour?: number, minute?: number, second?: number): Date;
export function julianDay(when: When): number;
export function refraction(elevation: number): number;
export function sunPosition(when: When, lat?: number, lon?: number): SunPosition;
export function sunTimes(year: number, month: number, day: number, lat?: number, lon?: number, tz?: number): SunTimes;
export function incidenceCos(altitude: number, azimuth: number, wallAzimuth: number): number;
export function sunOnWall(altitude: number, azimuth: number, wall: Wall): boolean;
export function airMass(zenith: number): number | null;
export function birdClearSky(zenith: number, aod500: number, aod380: number, waterCm: number, pressureHpa?: number,
  ozoneCm?: number, albedo?: number, dniExtra?: number, asymmetry?: number): Sky;
export function dubaiClearSky(zenith: number, month: number, distanceAu?: number): Sky;
export function wallIrradiance(altitude: number, azimuth: number, wallAzimuth: number, dni: number, dhi: number, ghi: number, albedo?: number): WallLight;
export function wallSun(when: When, wall: Wall, lat?: number, lon?: number): WallSun;
export function profileAngle(altitude: number, azimuth: number, wallAzimuth: number): number | null;
export function sunReach(altitude: number, azimuth: number, wallAzimuth: number,
  opts?: { sill?: number; head?: number; overhang?: number }): Reach;
