# Upside-Down Craters and Inverted Mountains: A Light-from-Above Prior in Monocular Depth Foundation Models

Code and per-image results of the paper by Mehran Tarif, Fatemeh Moradi, Mohammadhossein Homaei and Davide Quaglia.

Many monocular depth models behave as if light came from the top of the image: when the light comes from below, they see
craters as domes and ridges as valleys. This repository holds everything needed to recompute the numbers of the study
from the per-image results, and the code that produced those results. The planetary test tiles are a separate dataset
(see `DATA.md`).

- **No model weights and no depth maps are included.** The models are loaded from their official checkpoints (table below).
- Paper: https://arxiv.org/abs/2612.39485 (arXiv:2612.39485).

## Contents

| Path | What | License |
|---|---|---|
| `*.py` | Code: stimuli, tile preparation, model wrappers, tests, final analysis | MIT (`LICENSE`) |
| `data/` (separate dataset deposit, not in git) | 743 planetary tiles: Mars t1–t3 (170), Mars t4–t9 (300), Moon m1–m6 (273), and `sources.csv`. Needed only to re-run a model, not for the analysis | CC BY 4.0, source data public domain |
| `results/` | Per-image CSVs of the 21 pre-registered models + `final_summary.md` | CC BY 4.0 (`results/LICENSE.md`) |
| `results/superseded_depthpro_sign/` | The Depth Pro CSVs before correction 1 (sign inverted; kept for transparency, not used) | CC BY 4.0 |
| `fix_depthpro_sign.py` | Correction 1: negates the stored Depth Pro scores (`PREREGISTRATION.md`) | MIT |
| `results/supplementary/` | The pilot Marigold run (100 images) and the Mac-vs-GPU cross-check CSVs | CC BY 4.0 |
| `results_vggt_omega/` | Per-image CSVs of VGGT-Omega (added after pre-registration) | **CC BY-NC 4.0**, FAIR Noncommercial Research License (`results_vggt_omega/README.md`) |
| `PREREGISTRATION.md` | Pre-specified tests (4–7), deviations and outcomes, translated from the project log | — |
| `sun_geometry.py`, `metadata/hirise_rdr_labels/`, `results/sun_azimuth_sites.csv` | Sun direction per site from acquisition metadata (HiRISE RDR labels; lunar ephemeris), without the DTM | MIT / public domain |
| `metadata_check.py`, `results/metadata_summary.md` | Exploratory robustness check: the flip test and the fix gain with the metadata sun direction | MIT / CC BY 4.0 |
| `robustness.py`, `results/robustness_summary.md` | Exploratory robustness analyses: light-direction tuning, site-level tests, confident tiles, sensitivity of the decisions, absolute accuracies | MIT / CC BY 4.0 |
| `centre_covariate.py` | The exploratory analysis behind the pre-registration-7 predictions (reproduces all 21 signs) | MIT |
| `study2/` | The Earth test (colour aerial images of Switzerland): advance specification, tile coordinates, code and per-image results; see `study2/README.md` | MIT / CC BY 4.0 |
| `study3/` | The relighting control: renders of the true terrain in which only the light moves; advance specification, code and per-image results; see `study3/README.md` | MIT / CC BY 4.0 |
| `study4/` | The training-light experiment: 45 networks trained on renders that differ only in the light direction; advance specification, block selection, code and per-image results; see `study4/README.md` | MIT / CC BY 4.0 |
| `posthoc/` | Post-hoc robustness analyses, not specified in advance: one site or model family left out, net and gross flips, the 180° rotation per model, synthetic probe against true-terrain renders; see `posthoc/README.md` | MIT / CC BY 4.0 |
| `MANIFEST.sha256` | SHA-256 of every file in this repository | — |

## Tiles

The tiles are published as a separate dataset, https://doi.org/10.5281/zenodo.25573291. It is described in its `README.md`.
To re-run a model, unpack it so that `data/hirise/tiles.npz`, `data/hirise_new/tiles.npz` and `data/moon/tiles.npz` sit next
to the scripts.

## Measurement

For each tile, each of 12 image rotations is fed to the model. The light azimuth in the rotated image is estimated by a
least-squares Lambertian fit of the image to the DTM normals (0° = light from the top of the image). The score `corr`
is the Pearson correlation between the plane-detrended predicted closeness and the true height.

**Paired flip test (main metric):**
1. Per tile, take the rotation with light closest to 0° (top) and the one closest to 180° (bottom).
2. Count b = tiles with the sign correct at top and wrong at bottom, and c = the reverse.
3. Apply a two-sided binomial test of b against c.

**Synthetic test:** `pilot.py` generates 500 random heightfields of five types (bump, dimple, crater, dome_moat, mixed). Each is rendered with Lambertian shading under 12
light azimuths (`cond = shaded`), and also as a shading-free texture control (`cond = texture`).

**Centre test:** `center_test.py` uses structureless images (one uniform grey image, 10 white-noise and 10 smooth-noise images). D is the correlation
of the detrended prediction with a centred dome.

## CSV columns

| file | columns |
|---|---|
| `<model>.csv` (synthetic) | `img, type, cond, az, corr` |
| `real_<model>.csv` (Mars t1–t3), `real2_` (Mars t4–t9), `real3_` (Moon) | `tile, terrain, rot, light_az, light_strength, corr` |
| `center_<model>.csv` | `stim, seed, D` |

Depth Pro (v1) was run on 100 synthetic images instead of 500 (`depthpro_n100.csv`), a pre-registered deviation.

## Reproduce the analysis (no GPU, about 20 s)

```bash
pip install numpy scipy        # tested with Python 3.12, numpy 2.5, scipy 1.18
python final_analysis.py --boot 5000 --out my_summary.md
diff my_summary.md results/final_summary.md   # identical
```

`final_analysis.py` reads `results/` and `results_vggt_omega/`. It prints:
- the three real-terrain tables;
- the pre-registered decisions;
- the cluster bootstrap (sites, then tiles);
- the synthetic table;
- the exploratory synthetic-vs-real correlation;
- the centre-prior table.

## Robustness check with the metadata sun direction (exploratory)

```bash
python metadata_check.py          # reads results/sun_azimuth_sites.csv, writes results/metadata_summary.md
```

`sun_geometry.py` made `results/sun_azimuth_sites.csv` from the raw source products. It needs rasterio, skyfield and four
NAIF kernels (de421.bsp, moon_pa_de421_1900-2050.bpc, moon_080317.tf, pck00008.tpc); the analysis itself does not.

## Further exploratory analyses (added after an internal review)

```bash
python robustness.py                                        # -> results/robustness_summary.md
python centre_covariate.py data                             # needs the tiles
```

## Re-run a model

```bash
python pilot.py --model da2s --n 500 --device cuda      # synthetic   -> results/da2s.csv
python real_test.py  --model da2s --device cuda         # Mars t1–t3  -> results/real_da2s.csv
python real_test2.py --model da2s --device cuda         # Mars t4–t9  -> results/real2_da2s.csv
python real_test3.py --model da2s --device cuda         # Moon        -> results/real3_da2s.csv
python center_test.py --model da2s --device cuda        # centre test -> results/center_da2s.csv
```

Each model needs its own package (transformers, the Depth Anything 3, MoGe, UniDepth, Depth Pro 2 or VGGT-Omega
repository), installed from the official source.

Marigold V2 is run with the authors' batch script, in three passes (see the comment in `pilot.py`):
1. `--model marigold2_export` with `DL_EXPORT=<dir>` saves every input image.
2. The authors' `scripts/infer.py` predicts them.
3. `--model marigold2` with `DL_PRED=<dir>` scores the predictions.

## Models

| key | model | checkpoint | weights license |
|---|---|---|---|
| da2s, da2b, da2l | Depth Anything V2 S/B/L | `depth-anything/Depth-Anything-V2-{Small,Base,Large}-hf` | Apache-2.0 (S); CC BY-NC 4.0 (B, L) |
| da3s, da3b, da3l | Depth Anything 3 S/B/L | `depth-anything/DA3-{SMALL,BASE,LARGE}` | Apache-2.0 (S, B); CC BY-NC 4.0 (L) |
| moge | MoGe-2 | `microsoft/moge-2-vitl-normal` | CC BY-NC-SA 4.0 |
| moge3l, moge3g | MoGe-3 L / g | `microsoft/moge-3-vitl`, `microsoft/moge-3-vitg` | CC BY-NC-SA 4.0 |
| dpt_hybrid, dpt_large | DPT | `Intel/dpt-hybrid-midas`, `Intel/dpt-large` | Apache-2.0 |
| depthpro | Depth Pro | `apple/DepthPro-hf` | Apple ML Research Model License |
| dp2s, dp2b, dp2l, dp2h | Depth Pro 2 S/B/L/H | `apple/DepthPro2-{S,B,L,H}` + `apple/DepthPro2-focal` | Apple ML Research Model License |
| marigold | Marigold v1 (LCM) | `prs-eth/marigold-depth-lcm-v1-0` | Apache-2.0 (HF card) / RAIL++-M (GitHub) |
| marigold2 | Marigold V2 | `huawei-bayerlab/marigold-v2-0`, `depth/Log-stage2` | Apache-2.0 |
| unid2s, unid2b, unid2l | UniDepth V2 S/B/L | `lpiccinelli/unidepth-v2-vit{s,b,l}14` | CC BY-NC 4.0 |
| vggto (separate) | VGGT-Omega 1B-512 | `facebook/VGGT-Omega`, `vggt_omega_1b_512.pt` | FAIR Noncommercial Research License |

Model weights were used under their respective licenses. No weights or raw predictions are redistributed. The CSVs
hold only correlation scores.

`DA3-LARGE` is the checkpoint that was pre-registered and evaluated. Its authors later published `DA3-LARGE-1.1`.

## Acknowledgements and credit

- HiRISE data: Image NASA/JPL/University of Arizona; McEwen et al. (2007), doi:10.1029/2005JE002605.
- LROC NAC data: NASA/GSFC/Intuitive Machines; data set LRO-L-LROC-5-RDR-V1.0, doi:10.17189/1520341.
- This work uses VGGT-Omega (Meta FAIR), licensed under the FAIR Noncommercial Research License.
- Depth Pro 2 builds on DINOv3 (Meta), used under the DINOv3 License.

## Versions

- **1.1.0:** adds `study4/` (training light) and the arXiv reference. The code and results of 1.0.0 are unchanged.
- **1.0.0:** first release.

## Citation

Please cite the paper; `CITATION.cff` holds the same reference.

```bibtex
@misc{tarif2026upsidedown,
  title         = {Upside-Down Craters and Inverted Mountains: A Light-from-Above Prior in Monocular Depth Foundation Models},
  author        = {Tarif, Mehran and Moradi, Fatemeh and Homaei, Mohammadhossein and Quaglia, Davide},
  year          = {2026},
  eprint        = {2612.39485},
  archivePrefix = {arXiv},
  url           = {https://arxiv.org/abs/2612.39485}
}
```
