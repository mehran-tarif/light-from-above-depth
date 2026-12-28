# Data

- **Planetary tiles** (743 orthoimage + DTM tiles, about 450 MB) are a separate dataset record on Zenodo
  (https://doi.org/10.5281/zenodo.25573291), never committed here: the files exceed GitHub's 100 MB limit. Description and credit are in the
  README of that record. Unpack it so that `data/hirise/`, `data/hirise_new/` and `data/moon/` sit next to the scripts.
- **Earth tiles** are not redistributed. `study2/` holds their coordinates and the code that rebuilds them from the free
  swisstopo products.
- **Training windows** of `study4/` are not redistributed. `study4/selection/` holds the blocks and window positions, and
  `study4/code/` rebuilds them from swissALTI3D.
- **Synthetic heightfields** are not stored. `pilot.py` regenerates them from fixed seeds.
- **Results**: `results/` (21 pre-registered models, CC BY 4.0) and `results_vggt_omega/` (CC BY-NC 4.0).
- **Not distributed:** model weights (including the 45 networks of `study4/`), depth maps, raw NASA products (re-download them from `data/sources.csv` in the dataset).
