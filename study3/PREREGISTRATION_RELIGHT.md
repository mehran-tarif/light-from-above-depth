<!-- English transcription for release. Server and person names are replaced, the first author's approval message (in Persian) is summarised in English, and the project code '03' is spelled out as 'the planetary study'; nothing else is changed. SHA-256 of the original log at the time of release: 98a74adaf9205853eed077012b6b0227e971fda1cc04279b792bfd79473b1a0b -->

# Study 3 (relighting control): pre-registration

Status: **approved by the first author on 2026-12-21 ~11:45 UTC.** After reading the draft summary (D1-D5) the
first author asked to start the runs at once. This is taken as approval
of D1-D5 as drafted; the draft hash (aff33f2f...) is the first line of PREREG_STUDY3.sha256. Before this approval no
confirmatory stimulus was rendered and no model was run on these data. From now on this file is append-only:
corrections are new dated lines at the end, never edits.

## Why this study
In the planetary study and Study 2 the light direction in the image is changed by rotating the whole image. A rotation also turns the
terrain itself (the direction of slopes, ridges and any texture). The tuning analysis on Mars and the Moon argues that
the effect follows the light, because the Sun lies in different directions at different sites. On Earth this argument
is not available (the Sun is near the bottom in every block). The main scientific objection left is therefore:
*is it a light prior, or a prior about how terrain is oriented in the frame?* This study separates the two. It keeps
the terrain fixed in the image and moves only the light, by rendering the shading of the real height models.

## 1. Data (no new data)
The confirmatory tiles of the planetary study and Study 2, exactly as cut there (363 x 363 windows, central 256 x 256 crop, upsampled
x2 to 512 x 512):
- Mars-2: 300 tiles, 6 sites (`data/hirise_new/tiles.npz`, DTM pixel 1-2 m);
- Moon: 273 tiles, 6 sites (`data/moon/tiles.npz`, 2-5 m);
- Earth: 300 tiles, 6 blocks (`data_study2/swiss/tiles/earth_e1-e6.npz`, swissSURFACE3D DSM, 2 m).
Only the height models are used. The real images are not used to make the stimuli.
Pilot: the 170 Mars-1 tiles (`data/hirise/tiles.npz`), already exploratory in the planetary study.

## 2. Stimuli
- **Renderer (D2):** the Lambertian renderer of the synthetic probe of the planetary study (`pilot.py`, `shade`), applied to the real height
  model with its true pixel spacing: normals from `np.gradient` of the height in metres, light elevation 45 degrees,
  albedo 0.8, ambient 0.1, attached shadows only (no cast shadows), uniform albedo, no texture, no noise.
- **Order of operations:** take the 363 x 363 height window; for the geometry-control condition rotate it by exactly
  180 degrees (array flip, no interpolation); render at native resolution; cut the central 256 x 256; upsample x2 to
  512 x 512 (order 1, as in the planetary study); convert to the model input with the grey pipeline of the planetary study (1-99 percentile stretch, uint8,
  grey repeated in 3 channels). The true height for the relief sign is the same window, cut and upsampled the same
  way.
- **Conditions per tile (13 images):**
  - *Light sweep:* terrain in its native orientation (rotation 0 of the planetary study), light azimuth 0, 30, ..., 330 degrees,
    measured clockwise from the image top. 0 = light from the top.
  - *Geometry control (D4):* terrain rotated by 180 degrees, light azimuth 0 (from the top).

## 3. Models and code
- The same 21 models, checkpoints, closeness conversion and `relief_corr` as the planetary study (with Depth Pro's corrected sign).
  VGGT-Ω is run and reported separately, never counted.
- Mac (MPS): the 15 Mac models and VGGT-Ω. GPU server (two NVIDIA A5000): MoGe-3 L/g, UniDepth V2 S/B/L and Marigold V2, in a time window agreed with
  the other users of the server.
- New code: `code/relight_test.py` (render + run, one CSV per set and model, one row per tile and condition:
  tile, site, cond, light_az, geo_rot, corr) and `code/analyze_study3.py` (reuses `final_analysis.py` and
  `robustness.py` unchanged, like Study 2).

## 4. Metric (identical to the planetary study)
- Relief sign: Pearson r between the plane-detrended predicted closeness and the true height of the crop. NaN counts
  as a wrong sign (`r > 0` is False).
- **Light flip (primary):** terrain fixed. b = correct with light at 0 degrees and wrong at 180 degrees; c = the reverse.
  Two-sided binomial test on b and c.
- **Geometry flip (control):** light fixed at the top. b_g = correct with the terrain at 0 and wrong at 180 degrees;
  c_g = the reverse.

## 5. Hypothesis and decision rules
- **H3 (primary, Mars-2 renders).** Per model: confirmed if p < 0.01, b > c, and b > c in at least 4 of the 6 sites.
  Overall: *the prior is a light prior* if at least 70% of the 17 models confirmed on Mars-2 in the planetary study (that is, at least
  12) are confirmed on the Mars-2 renders. (D1: Mars-2 is the primary set because the 17 were defined there.)
- **Interpretation written in advance.** If H3 holds, the effect does not need the terrain to be rotated: moving only
  the light is enough. If H3 fails, the result does not show that the effect is a rotation effect, because renders
  lack the texture, albedo and cast shadows of real images; the geometry control (below) is then the more informative
  number, and both are reported.
- **Pre-specified secondary analyses (reported in full, no further decision):**
  1. the same per-model rule on the Moon renders and on the Earth renders;
  2. geometry control on all three sets: per model, the net light-flip rate (b - c)/n against the net geometry-flip
     rate (b_g - c_g)/n, with two-stage cluster-bootstrap 95% intervals (sites, then tiles; 5000 resamples, seed 0).
     Expected for models confirmed in H3: the light rate is larger. We report for how many of them this holds;
  3. Holm correction over the 21 models (family-wise 0.01) for H3;
  4. exact site-level sign-flip test over the 6 sites for H3;
  5. light tuning with the exact light azimuths (12 per tile, terrain fixed): cosine fit of accuracy against light
     azimuth; for models confirmed in H3 the peak should lie within 30 degrees of the top.
- **Exploratory (labelled as such):** Spearman correlation over models between the render net flip rate and the real
  net flip rate of the planetary study / Study 2 on the same set; accuracy with light at the top on renders against real images.

## 6. Pilot
- Mars-1 tiles, DA2-S only, all 13 conditions.
- Checks only: the code runs; renders look like shaded relief (light from the stated side, by eye on a few tiles);
  no NaN; the true-height crop matches the rendered crop pixel for pixel (geometry control included).
- No pilot number enters any decision. The renderer parameters in section 2 are fixed now and are not tuned on the
  pilot. Any change after the pilot is written here as a dated correction before the confirmatory runs.

## 7. Looks at the data (D5)
- While the Mac models run and the GPU models wait for the server, only quality checks are made (every tile has 13 rows,
  NaN count, timing). No b, c, p or accuracy is computed before all 21 models are complete on all three sets.
- The analysis is then run once, by `analyze_study3.py`, and its output is logged here with a hash.

## 8. Not in this pre-registration
- DiLiGenT real objects (kept for the journal version).
- Fine-tuning a model with rotation or relighting augmentation.
- Relighting of the real images themselves (for example by a shading ratio); renders only.

## Decisions to approve
- **D1** Mars-2 renders are the primary set; Moon and Earth renders are secondary, same rule, no decision.
- **D2** Renderer exactly as the synthetic probe of the planetary study (elevation 45 degrees, albedo 0.8, ambient 0.1, attached shadows
  only), applied to the real height models with their true pixel spacing.
- **D3** Threshold 70% of the 17 Mars-2-confirmed models (at least 12), the same rule as the Moon and Earth transfers.
- **D4** Geometry control: terrain rotated by 180 degrees with the light at the top, one extra image per tile.
- **D5** No interim look: until all 21 models are complete, quality checks only.

## Log (append-only after approval)
- 2026-12-21: draft written. Not approved; nothing rendered or run.
- 2026-12-21 ~11:45 UTC: approved (see Status). Another project on the GPU server paused at a checkpoint.
- 2026-12-21 ~11:55 UTC: pilot on Mars-1 (DA2-S, 20 tiles, 13 conditions; code/relight_test.py). Checks only, as in
  section 6; no b, c, p or accuracy was computed. (1) Renders look like shaded relief from the stated side
  (pilot/preview_mars1.png). (2) A least-squares light fit on the model inputs against the true height returns the
  intended azimuth (10 tiles x 13 images: median deviation 0.9 deg, max 7.9 deg). (3) No NaN (260 rows).
  (4) Correction found by the pilot, made before any confirmatory run: the first implementation rotated the 363 px
  window before cropping, which (odd margin, 107 px) shifted the geometry-control patch by one DTM pixel. The
  geometry-control image is now the bottom-lit render of the same patch turned by exactly 180 deg with np.rot90, and its
  true height is the native true height turned the same way (both checked to be exactly equal). This is the same
  stimulus as section 2 describes (terrain rotated by 180 deg, light at the top), now exact. Renderer parameters are
  unchanged.
- 2026-12-22 ~09:00 UTC: all runs complete (Mac "MAC DONE" 05:24 UTC; GPU server ALL DONE 17:21 UTC on 21 Dec). Quality
  checks only: 66 CSVs (21 models + VGGT-Ω, 3 sets), every tile 13 rows, tile counts 300/273/300, all exit codes 0.
  NaN correlations only in Depth Pro 2 on the Earth renders (DP2-S 33, DP2-B 41, DP2-L 8 rows); by section 4 they
  count as wrong signs; the analysis also reports the drop-NaN check, as in Study 2. results/SHA256SUMS and
  results_gpu/SHA256SUMS written. code/analyze_study3.py written and checked only on the Mars-1 pilot file (readers)
  and on the planetary-study/Study 2 real-image files (loading); sha256 29ee417393fbe380... recorded in PREREG_STUDY3.sha256 before the
  single run. Implementation notes: the net-rate interval uses the same two-stage cluster resampling as F.boot,
  applied to (b - c)/n; the tuning fit is robustness.tuning applied to the exact light azimuths.
- 2026-12-22 ~09:10 UTC: the single run of code/analyze_study3.py (sha256 29ee4173...). Output results_summary_study3.md,
  sha256 08e0d466bdbc7c92... (in PREREG_STUDY3.sha256). **H3 (Mars-2 renders): 17 of 17 = 100% confirmed (rule >= 12) -> H3
  holds.** Holm 17/17; site sign-flip p < 0.05 17/17; net light rate > net geometry rate in 17/17; tuning peak within
  30 deg of the top in 17/17. Secondary: Moon renders 17/17; Earth renders 14/17 (not confirmed: DA2-B, DA2-L, UniDepth
  V2 L, all with few discordant tiles and top accuracy 93-97%). Geometry control: net geometry flip rates near zero
  for every model on all three sets. Exploratory: Spearman real vs render net flip rate +0.77 (Mars-2), +0.75 (Moon),
  +0.69 (Earth). The analysis is not rerun.
