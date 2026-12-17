# %% [markdown]
# # Dubai sunlight: starter notebook
#
# Which side of a Dubai home gets the sun, when, and how strongly: direct sun and clear-sky energy on walls facing
# 16 directions, by month and hour, calculated by [Taza](https://taza.ae/). This notebook draws the year for every
# wall, shows why a west window feels hotter than an east one, follows one wall through the day and lets you pick your own.
#
# GitHub: [taza-ae/dubai-sunlight](https://github.com/taza-ae/dubai-sunlight) ·
# Interactive page: [Sun compass](https://taza-ae.github.io/dubai-sunlight/) ·
# Prices and rents of Dubai homes: [taza.ae](https://taza.ae/)
#
# Everything here is for central Dubai, a cloudless sky and no shade from other buildings or balconies.

# %%
import glob
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RELEASE = "https://raw.githubusercontent.com/taza-ae/dubai-sunlight/main/"
LOCAL = os.environ.get("DUBAI_SUNLIGHT_DIR", "")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SIDES = {"N": "#7fb8d6", "E": "#16a596", "S": "#094a68", "W": "#f47a3c"}


def path(name, folder="data/"):
    """Kaggle input folder, a local copy of the repository, or GitHub."""
    hits = glob.glob(f"/kaggle/input/**/{name}", recursive=True)
    if hits:
        return hits[0]
    if LOCAL:
        return os.path.join(LOCAL, folder, name)
    return RELEASE + folder + name


monthly = pd.read_csv(path("wall-sun-monthly.csv"), keep_default_na=False)
hourly = pd.read_csv(path("wall-sun-hourly.csv"))
daily = pd.read_csv(path("sun-daily.csv"), parse_dates=["date"])
sky = pd.read_csv(path("sky-monthly.csv"))
order = monthly.drop_duplicates("wall_faces").sort_values("wall_azimuth").wall_faces.tolist()
print(f"{len(order)} directions, {len(monthly)} monthly rows, {len(hourly):,} hourly rows, {len(daily)} days")
monthly.head()

# %% [markdown]
# ## Hours of direct sun, every wall and month
#
# Read a row to follow one wall through the year. North and south swap places: in summer the sun rises and sets north
# of the east-west line and passes almost overhead at noon, in winter it stays in the south.

# %%
grid = monthly.pivot(index="wall_faces", columns="month", values="sun_hours_per_day").loc[order]
fig, ax = plt.subplots(figsize=(11, 6.5))
im = ax.imshow(grid.values, aspect="auto", cmap="YlOrBr", vmin=0)
ax.set_xticks(range(12), MONTHS)
ax.set_yticks(range(len(order)), order)
for i in range(len(order)):
    for j in range(12):
        v = grid.values[i, j]
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8, color="white" if v > 7 else "#333")
fig.colorbar(im, ax=ax, label="hours of direct sun a day")
ax.set_ylabel("the wall faces")
ax.set_title("Direct sun on a Dubai wall, hours a day")
plt.show()

# %% [markdown]
# ## Hours are not heat
#
# The energy on a wall also depends on how squarely the sun hits it. A south wall gets its strongest sun in winter,
# when it is welcome. East and west walls get theirs in the warm half of the year, and over a day they take the same
# amount, so their two lines lie on top of each other.

# %%
fig, ax = plt.subplots(figsize=(10, 4.5))
for side, colour in SIDES.items():
    s = monthly[monthly.wall_faces == side].sort_values("month")
    ax.plot(s.month, s.clear_sky_kwh_m2_day, color=colour, lw=6 if side == "E" else 2.5, label=side)
ax.set_xticks(range(1, 13), MONTHS)
ax.set_ylim(0)
ax.set_ylabel("kWh per m² of wall, cloudless day")
ax.set_title("Sun energy on a wall facing north, east, south and west")
ax.legend(title="wall faces", frameon=False, ncol=4)
plt.show()

# %% [markdown]
# ## East or west?
#
# The daily total is the same. The difference is the clock: the west wall takes far more of it after
# 3 pm, when the air and the building are already hot.

# %%
june = monthly[(monthly.month == 6) & monthly.wall_faces.isin(SIDES)].set_index("wall_faces").loc[list(SIDES)]
after = june.clear_sky_kwh_m2_after_3pm
before = june.clear_sky_kwh_m2_day - after
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(june.index, before, color="#9cc9dc", label="before 3 pm")
ax.bar(june.index, after, bottom=before, color="#f47a3c", label="after 3 pm")
ax.set_ylabel("kWh per m², cloudless June day")
ax.set_xlabel("the wall faces")
ax.legend(frameon=False)
plt.show()
june[["sun_hours_per_day", "sun_hours_after_3pm", "clear_sky_kwh_m2_day", "clear_sky_kwh_m2_after_3pm"]]

# %% [markdown]
# ## The day, hour by hour
#
# Minutes of direct sun in each clock hour, in June and in December.

# %%
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5), sharey=True)
for ax, m in zip(axes, (6, 12)):
    for side, colour in SIDES.items():
        s = hourly[(hourly.month == m) & (hourly.wall_faces == side)].sort_values("hour")
        ax.plot(s.hour.str[:2].astype(int), s.sun_minutes, color=colour, lw=2.5, label=side)
    ax.set_title(MONTHS[m - 1])
    ax.set_xlabel("clock hour")
    ax.set_xlim(5, 19)
axes[0].set_ylabel("minutes of direct sun in the hour")
fig.legend(*axes[0].get_legend_handles_labels(), title="wall faces", frameon=False, loc="center left",
           bbox_to_anchor=(0.91, 0.5))
plt.show()

# %% [markdown]
# ## Your own wall
#
# Set the direction your window or balcony faces (one of the 16 above). The last column gives the hours of sun on the
# 15th of each month, `none` if the sun never reaches the wall that day.

# %%
MY_WALL = "WNW"

mine = monthly[monthly.wall_faces == MY_WALL].sort_values("month")
mine.assign(month=MONTHS)[["month", "sun_hours_per_day", "sun_hours_after_3pm", "clear_sky_kwh_m2_day", "sun_on_wall_15th"]]

# %%
h = hourly[hourly.wall_faces == MY_WALL].pivot(index="hour", columns="month", values="clear_sky_wh_m2")
fig, ax = plt.subplots(figsize=(10, 5))
im = ax.imshow(h.values, aspect="auto", cmap="YlOrBr", vmin=0)
ax.set_xticks(range(12), MONTHS)
ax.set_yticks(range(len(h)), h.index)
fig.colorbar(im, ax=ax, label="Wh per m² in the hour")
ax.set_title(f"Clear-sky sun on a wall facing {MY_WALL}")
plt.show()

# %% [markdown]
# ## How high the noon sun stands
#
# Near 90° the sun is overhead and a short balcony or a small ledge shades a south window. In winter it comes in low.

# %%
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(daily.date, daily.noon_altitude, color="#094a68", lw=2.5)
ax.set_ylim(0, 92)
ax.set_ylabel("height of the sun at solar noon, degrees")
plt.show()
daily.loc[[daily.noon_altitude.idxmax(), daily.noon_altitude.idxmin()],
          ["date", "sunrise", "solar_noon", "sunset", "day_length_min", "noon_altitude"]]

# %% [markdown]
# ## Why July is not the sunniest month
#
# Dust and haze peak in summer (a higher `aod550`), so the direct beam is weaker in July than in May, even without a cloud.

# %%
sky.assign(month=MONTHS).set_index("month")[["aod550", "dni_kwh_m2_day", "dhi_kwh_m2_day", "ghi_kwh_m2_day"]]

# %% [markdown]
# Source: Taza (https://taza.ae), dubai-sunlight. CC BY 4.0. Contains modified Copernicus Atmosphere Monitoring Service
# and Copernicus Climate Change Service information 2023-2025; neither the European Commission nor ECMWF is responsible
# for any use of it. How it is calculated and checked:
# [METHOD.md](https://github.com/taza-ae/dubai-sunlight/blob/main/METHOD.md).
