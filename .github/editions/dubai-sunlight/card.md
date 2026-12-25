<!--hf-->
<p align="center"><a href="https://github.com/taza-ae/dubai-sunlight"><img src="img/cover.png" alt="Sun on a Dubai home: which side gets the sun, month by month. By Taza." width="100%"></a></p>

[![DOI](https://zenodo.org/badge/DOI/{{DOI}}.svg)](https://doi.org/{{DOI}})
<!--/hf-->

# Dubai sunlight on walls, by direction, month and hour

**In June a north-facing wall in Dubai gets 10.3 hours of direct sun a day and a south-facing wall 3.4; in December
the south wall gets 10.6 hours and the north wall none** (cloudless sky, no shade from other buildings, central Dubai, 2027).

Hours of direct sun and modelled clear-sky energy on vertical walls facing each of 16 compass directions, by month
and clock hour, plus sunrise, sunset and the sun's path for every day of the year.

**[Map of Dubai home prices and rents](https://taza.ae/)** · [GitHub]({{GITHUB_URL}}) (Python and JavaScript functions, method, accuracy checks) · [Sun compass](https://taza-ae.github.io/dubai-sunlight/) ·
[DOI {{DOI}}](https://doi.org/{{DOI}}) ·
<!--hf-->[Kaggle edition](https://www.kaggle.com/datasets/{{KAGGLE_ID}}/dubai-sunlight)<!--/hf--><!--kaggle-->[Hugging Face edition](https://huggingface.co/datasets/{{HF_ID}}/dubai-sunlight)<!--/kaggle-->

## This edition

Synced from GitHub release [{{REF}}]({{RELEASE_URL}}).

## Files

| File | What it holds |
|---|---|
| `wall-sun-monthly.csv` | Month × 16 directions: hours of direct sun a day, hours after 3 pm, when the sun is on the wall on the 15th, kWh/m² a day, peak W/m² |
| `wall-sun-hourly.csv` | Month × clock hour × 16 directions: minutes of direct sun, Wh/m² on a cloudless day |
| `sun-daily.csv` | Every day of 2027: sunrise, solar noon, sunset, day length, rise and set azimuths, noon altitude |
| `sky-monthly.csv` | The dust, moisture and pressure fed to the clear-sky model, and the resulting sun on flat ground |
| `DATA-DICTIONARY.md`, `METHOD.md`, `FACTS.md` | Every column; how it is made; ten quotable facts |

<!--kaggle-->
A starter notebook with charts (pandas and matplotlib only) is in the **Code** tab.
<!--/kaggle-->

## Method and limits

Sun position: NOAA solar calculator formulas, checked against NASA JPL Horizons (largest gap 0.015°) and the US Naval
Observatory (sunrise and sunset to the minute). Strength: Bird and Hulstrom (1981) clear-sky model with Dubai's monthly
dust (CAMS) and moisture (ERA5); modelled for a cloudless day. **Shade from other buildings is not included.**

## About Taza

Taza built the best map of Dubai property in the world: open, free, with an AI chat, on every sale and lease registered in Dubai. **[Open the map](https://taza.ae/)**

Nobody knows Dubai property better. We find the right home, buy it with you, handle payment, mortgage and visas, then furnish, let and manage it. Thousands of clients since 2019. **[What we do for you](https://taza.ae/about/)**

## Credit

`Source: Taza (https://taza.ae), dubai-sunlight` · CC BY 4.0. Contains modified Copernicus Atmosphere Monitoring
Service and Copernicus Climate Change Service information 2023-2025.

Taza: the best map of Dubai property, open and free, with AI chat. Open data and tools from the people who know Dubai homes best.

To cite: Taza, "dubai-sunlight: which side of a Dubai home gets the sun, when, and how strongly",
{{GITHUB_URL}}, doi:{{DOI}}.

```bibtex
@misc{taza_dubai_sunlight,
  author       = {{Taza}},
  title        = {dubai-sunlight: which side of a Dubai home gets the sun, when, and how strongly},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/dubai-sunlight}},
  doi          = {{{DOI}}},
  note         = {Source: Taza (https://taza.ae), dubai-sunlight}
}
```
