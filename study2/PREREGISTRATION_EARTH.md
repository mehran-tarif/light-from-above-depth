<!-- English transcription for release. Server and person names are replaced, the first author's approval message (in Persian) is omitted, and the project code '03' is spelled out as 'the planetary study'; nothing else is changed. SHA-256 of the original log at the time of release: 2243fbf90424209dfb2b2be4d57e7fc0bb9129467ce61e95937499e3bd7ace86 -->

# Study 2 (Earth): pre-registration

Status: **approved by the first author on 2026-12-20 11:17 UTC** (approving decisions
D1-D5 as proposed). Before this approval no tile was cut, no image was looked at and no model was run on these
data. From now on this file is append-only: corrections are new dated lines at the end, never edits.

Decisions approved: D1 2 m resolution; D2 swissSURFACE3D DSM as true height; D3 random blocks with the relief
filter; D4 native RGB as primary input (the planetary study's grey stretch as secondary); D5 overall threshold 70%.

Context: the planetary study (frozen) found a light-from-above prior in 17 of 21 monocular depth models on six new Mars sites, and
in 14 of those 17 on the Moon. Its main limitation is scope: grey-level orbital images only. Study 2 asks whether the
same prior appears on **terrestrial colour aerial images**, with the **same test** and the **same models**. the planetary study's
data, code and results are not changed.

## 1. Data
- **Images:** swisstopo SWISSIMAGE (`ch.swisstopo.swissimage-dop10`), the 2 m asset of each 1 km tile (`*_2_2056.tif`),
  RGB, LV95 grid.
- **True height:** swisstopo swissSURFACE3D Raster (`ch.swisstopo.swisssurface3d-raster`), 0.5 m DSM, averaged to 2 m on
  the same grid. This is the visible surface, including trees and buildings, which is what the image shows.
- For each 1 km tile, the most recent year of each product. Both years are recorded.
- No acquisition time is published (only the year), so there is no metadata sun direction (see 4).
- Licence: swisstopo free geodata with source attribution ("© swisstopo"). Imagery is not redistributed unless the terms
  allow it. Tile coordinates, code and per-image results are released.

## 2. Site selection (objective, before any image or result is seen)
- **Candidates:** all 10 km x 10 km blocks of the LV95 1 km grid whose 100 tiles all exist in both products.
- **Order:** candidates are shuffled with seed 2027.
- **Acceptance:** a block is accepted if its central 1 km DSM tile, at 2 m, has a plane-detrended height SD of at least
  20 m (hilly or mountainous terrain). Only the DSM is read for this; no image is read.
- The first 6 accepted blocks are the confirmatory sites (e1-e6). The 7th is the pilot block (e0), used only for
  pipeline checks.

## 3. Tiles
- Exactly as in the planetary study (`real_test2.py`):
  - non-overlapping 363 x 363 windows (726 m) with no missing data;
  - plane-detrended DSM SD in the central 256 x 256 px at or above the block's 60th percentile;
  - at most 50 windows per block, seed 0.
- Rotations 0, 30, ..., 330 degrees about the centre; central 256 x 256 crop; upsampling to 512 x 512.
- Rotation 0 is north up.
- **Input image (primary):** the native RGB uint8 values, with no stretch.
- **Secondary input:** the the planetary study pipeline exactly: luminance, 1-99 percentile stretch, grey repeated in 3 channels. This
  separates the effect of the domain from the effect of colour.

## 4. Light direction
- **Primary, as pre-specified in 03:** per rotated tile, a least-squares fit I ≈ c + n·v of image luminance to the DSM
  normals. The azimuth is clockwise from the image top.
- **Secondary:** a block-constant direction, the circular mean of the per-tile fits at rotation 0, then rotated with the
  tile. This removes per-tile fit noise.
- There is no metadata check (no acquisition time).
- Expected but not assumed: the flights are near midday in the northern hemisphere, so the Sun is to the south, i.e.
  near the *bottom* of a north-up image.

## 5. Models and code
- Same 21 models, same checkpoints, same closeness conversion and same code as the planetary study.
- VGGT-Ω is reported separately and never counted.
- Mac (MPS): the 15 Mac models and VGGT-Ω.
- GPU server (one NVIDIA A5000): MoGe-3 L/g, UniDepth V2 S/B/L, Marigold V2.

## 6. Metric and decision rules (identical to the planetary study)
- **Paired flip test:** top and bottom rotations by light azimuth; b and c as in the planetary study; two-sided binomial test.
- **Per model:** confirmed if p < 0.01, b > c, and b > c in at least 4 of the 6 blocks.
- **Overall:** the finding *extends to Earth* if at least 70% of the 17 models confirmed on Mars-2 in the planetary study are confirmed
  here.
- **Pre-specified secondary analyses** (no new decision, reported in full):
  - Holm correction over the 21 models (family-wise 0.01);
  - exact site-level sign-flip test over the 6 blocks (smallest possible p = 0.016);
  - the block-constant light direction;
  - the grey-stretched input;
  - light-direction tuning (cosine fit over the 12 rotations; for confirmed models, the preferred direction should lie
    within 30 degrees of the top).

## 7. Pilot
- Block e0 only.
- Checks:
  - pipeline runs;
  - the light-fit spread within the block;
  - DSM sign: relief correlation of DA2-S on a few tiles, inspected only for a gross sign error.
- No pilot number enters any decision. Any change after the pilot is written here as a dated correction before the
  confirmatory runs.

## 8. Exploratory (labelled as such)
- Accuracy in the native north-up orientation against top-lit (practical relevance for maps).
- Forest-dominated against open terrain.

## 9. Not in this pre-registration
- Study 2b (DiLiGenT objects, light from top/bottom/left/right without rotating the image) gets its own pre-registration
  later.

## Log (append-only)
- 2026-12-20 11:17 UTC: approved; decision markers removed (no other change from the draft).
- 2026-12-20 11:19 UTC: site selection run (code/select_sites.py, STAC metadata and central DSM tiles only; no image read). 25 candidates
  tried in the seed-2027 order: 13 incomplete (blocks crossing the border or lakes; spot-checked against the STAC API),
  5 rejected (central SD < 20 m), 7 accepted. Confirmatory blocks (SW corner, LV95 km): e1 2700/1210, e2 2780/1190,
  e3 2690/1250, e4 2690/1160, e5 2770/1150, e6 2560/1100. Pilot block e0 2640/1210. Full log: select_log.tsv; tile
  years and asset links: sites.json.
- 2026-12-20 11:49 UTC: pilot on e0 done (DA2-S, both inputs; code/earth_test.py). Checks only: pipeline ran; light fit at rotation 0
  consistent within the block (circular resultant length 0.97, mean 119 deg); fit rotates with the tile (median
  deviation 1.8 deg, as in the planetary study); no gross DSM sign error. No change to the protocol. Implementation details fixed now:
  luminance Y = 0.299R + 0.587G + 0.114B; DSM 0.5 m -> 2 m by 4x4 mean; RGB input clipped and rounded to uint8 after
  rotation/upsampling; the confirmatory tiles (e1-e6) are sampled in their own call with default_rng(0) over the blocks in
  sorted order, independent of e0. Scheduling: the grey (secondary) input of the 6 GPU models may run after the primary.
  Confirmatory tiles cut: see tiles.sha256.
- 2026-12-20 18:22 UTC (before any b/c, accuracy or decision number was computed): primary (RGB) input done on the Mac
  for the 16 models run on the Mac. Quality check only: every file has 3600 rows (300 tiles x 12 rotations), no duplicates; light_az
  identical across all 16 files; fit rotates with the tile (median deviation 0.1-1.8 deg). Correlation undefined (NaN) in
  8 rows: DP2-S 6 (tiles 136, 171, 291), DP2-B 2 (tile 228). Handling fixed now, unchanged from 03: the the planetary study code scores a
  sign as correct only if corr > 0, so NaN counts as a wrong sign. As a reported check (no decision), the flip test is also
  given with these tiles dropped for the affected model.
- 2026-12-21 00:31 UTC (before any b/c, accuracy or decision number was computed): secondary (grey) input done on the Mac
  for the 16 models run on the Mac. Same quality check: 3600 rows each, no duplicates; light_az identical to the RGB files (the fit
  uses the same luminance). Correlation undefined in 3 rows, all DP2-S (tile 47 rot 210; tile 221 rots 150 and 240). The
  NaN rule of the previous entry applies to every NaN row in Study 2, on both inputs and all models: counted as a wrong sign
  (as in the planetary study), with the drop-tile check reported alongside.
- 2026-12-21 01:28 UTC: interim look, requested by the first author: the the planetary study flip test (final_analysis.real_tiles, unchanged) is run on
  the 16 models run on the Mac (both inputs) while the 6 GPU-server models are still running. All rules above are already fixed; nothing
  is changed after this look. The overall decision is taken only when all models are in.
- 2026-12-21 01:32 UTC: CODE ERROR FOUND (Depth Pro sign), before the overall decision. pilot.py negates the Hugging Face
  DepthPro output as if it were metric depth, but DepthProForDepthEstimation.predicted_depth is canonical inverse depth
  (larger = closer): the library's own post-processing returns depth = 1 / predicted_depth, and on a Study 2 tile the raw
  output correlates +1.00 with 1 / official depth. Depth Pro's closeness was therefore inverted, in the planetary study and here. Every
  other model's convention was re-checked against its API and is correct. Correction, fixed now: Depth Pro's corr is
  multiplied by -1 (exact, since the plane-detrended Pearson r is linear in the prediction; NaN rows stay NaN; light_az is
  unchanged), and both versions are reported. Depth Pro is not in the 17-model denominator, so the primary decision rule
  cannot change. the planetary study is not edited here; the authors decide how to handle it there.
- 2026-12-21 01:39 UTC: correction applied (the authors approved correcting the planetary study too): pilot.py no longer negates Depth Pro;
  github/fix_depthpro_sign.py negated corr in results/earth_{rgb,grey}_depthpro.csv; originals kept in
  results/superseded_depthpro_sign/. The Study 2 analysis uses the corrected files and also reports the originals.
- 2026-12-21 07:56 UTC: OUTCOME (code/analyze_study2.py -> results_summary_study2.md; hashes in results.sha256). All 22 models x
  2 inputs complete (GPU-server runs ended 04:06 UTC). Primary (native RGB): 12 of the 17 Mars-2-confirmed models are
  confirmed = 71% >= 70% -> **the light-from-above prior EXTENDS TO EARTH** (by one model: 11 would have failed).
  Not confirmed: DA2-L, MoGe-2, MoGe-3 g, UniDepth V2 L (all b > c, top-lit accuracy 98%, so few discordant tiles) and
  Marigold v1 (33 / 40, no effect). Also confirmed, outside the denominator: Depth Pro (corrected sign), DP2-S.
  Secondary: Holm over 21 models 11 of 17 (65%); block-constant light 12 of 17 (71%); grey input 14 of 17 (82%);
  tuning: all 12 confirmed models prefer light within 14 deg of the top (rule: 30 deg); site sign-flip p = 0.016 (the
  minimum) for 10 of the 12. NaN check: DP2-S unchanged; DP2-B (outside the denominator) becomes confirmed with its
  1 NaN tile dropped (57 / 31, p = 0.007) and stays not confirmed under the registered NaN rule.
- 2026-12-21 08:12 UTC: definition of the exploratory "forest-dominated against open terrain" (section 8), written before any
  canopy value is computed. Tall cover = DSM minus the swisstopo swissALTI3D bare-earth DTM (2 m asset, most recent
  year per 1 km tile) > 3 m; this counts trees and buildings alike. Share per tile = fraction of tall-cover pixels in the
  central 256 x 256 px of the native (rotation 0) window. Split at the median share over the 300 tiles: "more cover"
  vs "less cover" (150 / 150; ties go to "more cover"). Per model and input: the the planetary study flip test in each half (b/c, p,
  net flip rate (b-c)/n). Summary: in how many of the 21 models the net flip rate is higher in the less-covered half,
  with a two-sided sign test. Descriptive; no decision. Code: code/canopy.py.
- 2026-12-21 08:21 UTC: exploratory canopy result (code/canopy.py -> results_canopy_study2.md, results/canopy_share.csv). 600
  swissALTI3D tiles downloaded (all 100 per block, years in blocks/*/alti, alti_tiles.tsv). Median tall-cover share 0.24
  (more-cover half mean 0.59, less-cover half 0.03). Net flip rate higher in the less-covered half: RGB 13 of 21
  (p = 0.38); grey 19 of 21 (p = 0.0002). Caveat: cover differs mostly between blocks (e4, e5 alpine, about 0.02;
  e3 0.63), so it is confounded with terrain type. Descriptive only.
- 2026-12-21 09:55 UTC: correction to the canopy entry above, prompted by an internal review: one model (Depth Pro, RGB) has
  equal net flip rates in the two halves. The definition counted "in how many of the 21 models", which treats the tie as
  "not higher" (13 of 21, p = 0.38). A sign test excludes ties: 13 of the 20 that differ (p = 0.26). Both are reported;
  grey has no tie (19 of 21). Also logged: the 180-degree rotation analysis reported in the paper was added after the
  results were seen (exploratory, not in section 8).
