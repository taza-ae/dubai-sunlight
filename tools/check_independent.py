"""Independent check: rebuild 10 random rows of data/wall-sun-monthly.csv with pvlib (NREL SPA sun position,
pvlib Bird clear sky, pvlib isotropic transposition). Needs pvlib (pip install pvlib). Run from the repository root:
python tools/check_independent.py"""
import csv, random, numpy as np, pandas as pd, pvlib, sys
sys.path.insert(0,'python/src'); from dubai_sunlight import _core as c
rows=list(csv.DictReader(open('data/wall-sun-monthly.csv'))); random.seed(17); pick=random.sample(rows,10)
for r in pick:
    m=int(r['month']); waz=float(r['wall_azimuth'])
    t=pd.date_range(f'2027-{m:02d}-01 00:00:30', periods=pd.Period(f'2027-{m:02d}').days_in_month*1440, freq='1min', tz='Etc/GMT-4')
    sp=pvlib.solarposition.spa_python(t, c.DUBAI_LAT, c.DUBAI_LON)
    up=sp['apparent_elevation']>0
    a550=c.DUBAI_AOD550[m-1]; a500=a550*(500/550)**-0.5; a380=a550*(380/550)**-0.5
    z=sp['apparent_zenith'].clip(upper=89.999)
    am=pvlib.atmosphere.get_relative_airmass(z,'kasten1966')
    dist=pvlib.solarposition.nrel_earthsun_distance(t)
    b=pvlib.clearsky.bird(z,am,a380,a500,c.DUBAI_WATER_CM[m-1],ozone=0.3,pressure=c.DUBAI_PRESSURE_HPA[m-1]*100,dni_extra=1367/dist**2,asymmetry=0.85,albedo=0.25)
    irr=pvlib.irradiance.get_total_irradiance(90,waz,sp['apparent_zenith'],sp['azimuth'],b['dni'].fillna(0),b['ghi'].fillna(0),b['dhi'].fillna(0),albedo=0.25,model='isotropic')
    tot=irr['poa_global'].where(up,0).fillna(0)
    cosi=np.cos(np.radians(sp['apparent_elevation']))*np.cos(np.radians(sp['azimuth']-waz))
    hrs=((cosi>0)&up).sum()/60/len(t)*1440
    kwh=tot.sum()/60/1000/(len(t)/1440)
    print(m, r['wall_faces'], 'hours ours', r['sun_hours_per_day'], 'pvlib', round(hrs,2), '| kWh ours', r['clear_sky_kwh_m2_day'], 'pvlib', round(kwh,2))
