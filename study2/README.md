# Earth test (Study 2): colour aerial images of Switzerland

The third confirmatory set of the paper: the same paired flip test, the same 21 models (VGGT-Omega reported
separately), on 300 tiles from six 10 x 10 km Swiss blocks, specified in advance (`PREREGISTRATION_EARTH.md`).

| Path | What |
|---|---|
| `PREREGISTRATION_EARTH.md` | Advance specification and dated log (English transcription; server and person names replaced) |
| `selection/` | Site selection (`sites.json`, `select_log.tsv`) and the LV95 coordinates of every tile window |
| `code/` | `select_sites.py`, `download_blocks.py`, `download_alti.py`, `earth_test.py` (tiles and model runs), `analyze_study2.py` (pre-registered analysis), `canopy.py` (exploratory cover split), `make_study2_tex.py`, `make_earth_example.py` (paper numbers and figures) |
| `results/` | Per-image CSVs `earth_{rgb,grey}_<model>.csv` (tile, block, rotation, fitted light azimuth, relief correlation), the summaries, and `superseded_depthpro_sign/` (Depth Pro before the sign correction; not used). VGGT-Omega CSVs are in `../results_vggt_omega/` (CC BY-NC 4.0) |

Imagery and height models: SWISSIMAGE, swissSURFACE3D and swissALTI3D, (c) swisstopo, free geodata. They are not
redistributed; `download_blocks.py` and `download_alti.py` fetch them into `data/`, and `earth_test.py --prepare`
rebuilds the tiles. The code imports `real_test2.py` and `pilot.py` from the parent folder unchanged. Licences: code
MIT, results CC BY 4.0, as for the planetary sets.
