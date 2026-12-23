# Post-hoc robustness analyses

Added on 23 December 2026, after all results were known. **Nothing here was specified in advance**, and no model was
run: the script reads the stored per-image CSVs and the tiles.

`code/posthoc.py` writes `posthoc.json`:

| Key | What |
|---|---|
| `gross`, `gross_max` | Net and gross flip rates on the renders (`../study3/`), medians over the 21 models, in % |
| `loso` | The per-model rule with one site or block left out, `b > c` in at least 4 or 3 of the other five |
| `lofo` | The 70% transfer rule with one model family left out |
| `rot180` | Plain 180-degree rotation of the Earth tiles: accuracy and correlation with the true height |
| `probe` | Synthetic shapes against renders of the true terrain as predictors of the real net flip rate (paired bootstrap) |
| `crop` | One-pixel shift between the 0- and 180-degree crops |
| `exact` | Tiles whose top and bottom views are not exactly 180 degrees apart |

```bash
pip install numpy scipy
python code/posthoc.py
```

`crop` needs the planetary tiles in `../data/` and the rebuilt Earth tiles in `../study2/data/tiles/`. Without them it is
skipped and its stored values are kept. Licences: code MIT, results CC BY 4.0.
