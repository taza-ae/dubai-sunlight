# Gaps and what is not checked

- **No ground measurement of sunlight in Dubai was used.** The clear-sky model is checked against ERA5 (a reanalysis
  model) only. Pyranometer records for Dubai exist (for example at research stations in the UAE), but none with an open
  licence was found for this release.
- **Ångström exponent 0.5, ozone 0.30 atm-cm and ground reflectance 0.25 are assumptions**, not measured for Dubai.
  With an exponent of 0.3 or 1.0 instead of 0.5, daily direct sun on a wall changes by a few per cent.
- **Isotropic sky.** Sky light on walls facing the sun is slightly understated, and on walls facing away slightly overstated.
- **Shade from other buildings, trees, fins, window reveals and balcony side walls is not modelled**, on purpose.
- **Heat inside a room** (glass, blinds, insulation, air conditioning) is not modelled.
- **Hourly rows are averages over the month**, so the first and last hours of sun show part-minutes.
- **Arabic summary** in the README is not yet read by a native speaker.
- **Not yet built:** Hugging Face and Kaggle editions are prepared in `.github/editions/` but not uploaded; npm and PyPI
  packages are ready but not published.
