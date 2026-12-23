# Relighting control (Study 3): renders of the true terrain

Does the prior concern the light, or how the terrain is oriented in the image? Each of the 873 confirmatory tiles
(Mars-2, Moon, Earth) is rendered from its true height model with the Lambertian shading of the synthetic probe
(light elevation 45 deg, albedo 0.8, ambient 0.1, attached shadows only): the light at 12 azimuths with the terrain
fixed, and the terrain turned by 180 deg under a light from the top. The 21 models (VGGT-Omega reported separately)
are scored with the same relief correlation. Specified in advance (`PREREGISTRATION_RELIGHT.md`).

| Path | What |
|---|---|
| `PREREGISTRATION_RELIGHT.md` | Advance specification, decisions D1-D5 and dated log (English transcription; server and person names replaced) |
| `code/` | `relight_test.py` (renders and model runs), `analyze_study3.py` (the pre-registered analysis, run once), `make_study3_tex.py` (paper numbers, table and figure) |
| `results/` | Per-image CSVs `relight_{mars2,moon,earth}_<model>.csv` (tile, site, condition, terrain rotation, light azimuth, relief correlation) and `results_summary_study3.md` |

VGGT-Omega CSVs are in `../results_vggt_omega/` under CC BY-NC 4.0. The tiles are those of the planetary sets and of
Study 2; the code imports `real_test2.py` and `pilot.py` from the parent folder unchanged. Licences: code MIT,
results CC BY 4.0.
