# Data

Everything that the one-command build needs is in this folder. The larger originals are not, but they are listed with their address, size and checksum, and the scripts that fetched them are in `code/`. Two files were fetched by hand, as the table below says. One file is missing from the list: version 7 of the NOAA-6 record for 1 October 1980. We looked at its scan times and view angles once (Addendum 5 of `PREDICTIONS.md`) and did not keep it. No number comes from it.

| Place | What it is |
|---|---|
| `raw/` | The two Nimbus 7 THIR orbit files of 16 October 1980 around the time of the test, unchanged and set to read-only. `raw/other_days/` holds the 500 scan lines around Lop Nur from six more files, `raw/lookalike/` the 500 scan lines around a natural cloud of 28 October 1979 from two |
| `derived/` | Small files cut from the originals by the scripts named below |
| `records/` | Facts taken from documents, with the source of each: records of the test, places of other air bursts, the list of literature searches |
| `manifest/` | `downloads.tsv` lists every original file: address, size, SHA-256, time it was saved. `opened.csv` says when the data of each test were first opened, `github_pushes.csv` when GitHub received each push, up to the last one before the list was made, `extracts_checked.csv` compares the small files with the originals. `thir_files.tsv` lists the 155 files of Test 3, `sites.csv` the places of its imagined tests |
| `external/` | Not in the repository. The download scripts put the originals here |
| `SHA256SUMS` | Checksums of every file in this folder. `python tools/manifest.py --check` compares them |

## Where the data come from

| Data | Archive | Account needed | Fetched by | Small files made from it |
|---|---|---|---|---|
| Nimbus 7 THIR, product THIRN7L1CLDT version 001 | NASA GES DISC | Yes, free NASA Earthdata login | `code/fetch_thir.py` | `raw/` (the two orbits themselves, and parts of eight others), `site_views.npz`, `passes/`, `passes.json` (how many files gave a grid), `patches.csv`, `patch_cells.npz` (the grid cells of each patch), `lookalike_views.npz`, `lookalike_registration.json`, `file_check.csv`, `test3_without_orbit_9923.json`, `earlier_pass.csv` |
| ERA5 on pressure levels | NSF NCAR copy on AWS, Google Cloud copy as a spare | No | `code/era5.py`, called by the `fetch`, `air` and `winds` steps | `air_19801016.npz`, `air_downwind.npz`, `endpoints.csv`, `avhrr_endpoints.csv`, `real_endpoints.csv`, `other_days_endpoints.csv`, `moisture_samples.csv`, `moisture_cloud.json`, `lookalike_wind.json`, `earlier_pass.csv` |
| NOAA-6, TIROS-N and NOAA-7 AVHRR, PATMOS-x version 5.3 | NOAA NCEI | No | `code/test2_before.py fetch`, `code/extra_avhrr.py fetch` | `noaa6_19801016_asc.npz`, `noaa6_19801016_des.npz`, `avhrr_passes/`, `avhrr_patches.csv`, `avhrr_patch_cells.npz` |
| NOAA-6 AVHRR, PATMOS-x version 7 | NOAA open bucket on AWS | No | `code/test2_version7.py fetch` | `noaa6_v7_19801016.npz` |
| NOAA-6 AVHRR, original orbit file (AVHRR Fundamental Data Record, Release 1) | EUMETSAT | Yes, free EUMETSAT login | by hand, at https://data.eumetsat.int/product/EO:EUM:DAT:0862, then `code/test2_orbits.py cut FILE` | `noaa6_orbit_0257.npz` |
| Sea temperatures from NOAA-6 (ESA CCI, version 3.0), the pass of 02:57 UTC | CEDA | No | by hand, the address is in `manifest/downloads.tsv` | None. Only its positions and times were used, by `tools/try_orbits.py`, to try the program of Test 2 on invented images before the original file came |
| NOAA-6 HIRS/2 level 1b | CEDA | No | `code/test2_hirs.py fetch` | `noaa6_hirs_19801016.npz` |
| Nimbus 7 TOMS ozone and reflectivity, version 8 | NASA Goddard | No | `code/test4_ozone.py fetch` | `toms_october_1980.npz` |
| Balloon soundings, IGRA version 2 | NOAA NCEI | No | `code/check_balloons.py fetch` | `balloons.csv`, `balloons_humidity.csv` |
| Ground height (Terrain Tiles) and lakes (Natural Earth) | AWS, GitHub | No | `code/make_terrain.py` | `terrain.npz` |

The two files in `raw/` were downloaded by the author in December 2026 with a free Earthdata login.

The original NOAA-6 orbit file of Test 2 was downloaded by the author on 24 December 2026. Its checksum went to GitHub before the file was opened. `noaa6_orbit_0257.npz` holds the 1,128 scan lines that touch the region, with position, temperature at 10.8 µm, view angle and time of every sample, unchanged.

The 155 files of Test 3 were downloaded by the author on 24 December 2026. They hold 690 MB and stay outside the repository. `manifest/downloads.tsv` lists each with its checksum, which agrees with the one that the download program computed. `code/placebo.py passes` puts them on the grids in `derived/passes/` and lists the cold patches in `derived/patches.csv`. Five of the files have a gap over the whole region. A sixth is the pass just before ours on 16 October 1980, which has a gap there as well. So 149 passes remain. 137 of them could be fitted to the terrain on their own, the other 12 use the middle value of all.

The pictures of the other days (figure 2) come from six more THIR files that the author had downloaded for an earlier search. The 500 scan lines around Lop Nur were cut out of them unchanged. The two parts in `raw/lookalike/` (figure 5) were cut in the same way by `code/lookalikes.py cut`. `manifest/thir_other_days.csv` gives the names, sizes and checksums of the whole files and of the parts. `code/other_days.py` makes the grids and the results.

`python tools/check_extracts.py` compares the small files from THIR, ERA5, NOAA-6 and TOMS with the originals, value by value. It shares no code with the programs that made them. All 46 comparisons are good, the result is in `manifest/extracts_checked.csv`. It covers the parts in `raw/` and the eight files `air_*`, `noaa6_*` and `toms_*` in `derived/`. The other files in `derived/` are not in this check: the ground heights, the tables of the balloons, and all that our programs worked out from the originals, such as `patches.csv`, `moisture_samples.csv` and `earlier_pass.csv`.

## Terms and credits

- **ERA5.** The files `air_19801016.npz`, `air_downwind.npz`, `endpoints.csv`, `avhrr_endpoints.csv`, `real_endpoints.csv`, `other_days_endpoints.csv`, `moisture_samples.csv`, `moisture_cloud.json`, `lookalike_wind.json`, `earlier_pass.csv` and `balloons.csv` contain modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains.
- **NASA data** (THIR, TOMS) and **NOAA data** (PATMOS-x, IGRA, HIRS) are free to use and to pass on. The archives ask to be cited; the paper does so. The HIRS files are served by CEDA under NOAA's open access terms.
- **EUMETSAT.** `noaa6_orbit_0257.npz` is a part of the AVHRR Fundamental Data Record, Release 1, by EUMETSAT (2023), https://doi.org/10.15770/EUM_SEC_CLM_0060, licence CC BY 4.0. We cut out the region and one of the channels and changed nothing else.
- **Terrain Tiles** ask for credit to their sources. For this region these are SRTM, GMTED2010 and ETOPO1: global ETOPO1 terrain data by the U.S. National Oceanic and Atmospheric Administration, SRTM and GMTED2010 terrain data courtesy of the U.S. Geological Survey.
- **Natural Earth** is in the public domain.
