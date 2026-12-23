# Pre-registrations, deviations and their outcomes

**What this is.** The study was planned in an internal project log, written in Persian. Before each test, the stimuli,
metric and decision rule were written down. This file is a faithful English translation of those entries, with their
times. The times are when the entry first appears in the authors' working records; it was recorded no later than that.

**What this is not.** The tests were not registered with an external, time-stamped registry such as OSF. The times below
rest on our own records only. In the paper we therefore describe these analyses as *specified in advance in a project
log*, not as externally pre-registered.

All times are UTC. Every pre-registered test is reported below, with its outcome, including the ones that failed.
None was dropped.

Numbering follows the project log; this study starts at pre-registration 4.

---

## Pre-registration 4: synthetic pilot (17 Dec 2026, 11:53; the pilot ran from 12:46)

- **Stimuli:**
  - 500 height fields, 512 × 512, 100 of each of 5 types: Gaussian bump, Gaussian dimple, crater (rim and bowl),
    dome with moat, and random bump/dimple mixture.
  - Random size and position; fixed seed 0.
- **Rendering:**
  - Lambertian, albedo 0.8, ambient 0.1, light elevation 45°, orthographic top view.
  - 12 light azimuths, every 30°. 0° = light from the top of the image.
- **Models:** Depth Anything V2 (S, B, L), Marigold-depth-LCM and MoGe-2 ViT-L. A model that does not run on the Mac
  is recorded and dropped.
- **Metric:**
  - Predicted relief = predicted closeness minus its least-squares plane.
  - The sign is correct if the Pearson correlation of predicted relief with true height is > 0.
  - Sign accuracy = fraction of images with the correct sign.
- **Control:** the same geometry without shading, rendered with random texture and rotated through the same 12 angles.
- **Decision rule:**
  - **Go** if at least 3 of 5 models have sign accuracy ≥ 0.8 with light from the top and ≤ 0.3 with light from the
    bottom, and control accuracy varies by less than 10 points.
  - **Stop** if fewer than 2 models do.
  - Otherwise the result is **ambiguous**.
- **Deviation** (recorded before the main run): Marigold took about 5 s per image on the Mac, so it was run on the
  first 100 images only (20 per type).

**Outcome: STOP.** No model met both thresholds.

| model | images | top (%) | bottom (%) |
|---|---|---|---|
| DA2-S | 500 | 58 | 46 |
| DA2-B | 500 | 69 | 33 |
| DA2-L | 500 | 72 | 31 |
| MoGe-2 | 500 | 71 | 31 |
| Marigold-LCM | 100 | 49 | 47 |

The 80 % threshold turned out to be unreachable with this metric. Isolated bumps are seen as dimples under every light
direction (a concavity bias), so even a model with a strong light-from-above prior cannot get them right.

**What happened next.** We continued the study at our own discretion after this negative result. The paired flip
count used from here on (b = correct with light from the top and wrong with light from the bottom, c = the reverse) was
**chosen after inspecting the pilot data**.

- The synthetic tables and the first three Mars sites (t1–t3) are therefore **exploratory**.
- Pre-registrations 5 and 6 below are the **confirmatory** tests of that metric, on data no one had looked at.

## Closed experiment list (18 Dec 2026)

The paper's experiments were fixed to a closed list:
1. New models on the same 500 synthetic images, with the texture control. The models are Depth Anything 3 (S/B/L),
   Depth Pro, DPT-Hybrid, DPT-Large, and Marigold extended to 500 images.
2. Real Mars terrain (HiRISE orthoimage + DTM) under 12 rotations.
3. The rotation fix (rotate so that the estimated light comes from the top), with its error reduction measured.

Anything unexpected is reported only; no new idea is started.

- **Deviation** (18 Dec, 09:16, before its results): Depth Pro took about 47 s per image on the Mac. It was run on the
  first 100 synthetic images only. On Mars it saw all tiles.

## Pre-registration 5: confirmatory replication on six new Mars sites (18 Dec 2026, 14:57; tiles cut at about 16:05)

Written before any result from these sites.

- **Site selection rule:** from the HiRISE DTM list (pages 1–8), take for each terrain type the first DTM by
  observation number, excluding the earlier sites. The rule gave:

  | site | terrain | observation |
  |---|---|---|
  | t4 | dunes | ESP_022534_1120 |
  | t5 | south polar layered deposits | ESP_012723_1065 |
  | t6 | volcano | ESP_016806_2005 |
  | t7 | crater-wall gullies | ESP_011948_1335 |
  | t8 | channels | ESP_017426_2005 |
  | t9 | fresh crater | ESP_011339_1665 |

  The orthoimage resolution matches the DTM: RED_C for 1 m DTMs and RED_D for 2 m DTMs.
- **Tiles:** same code and rules (256-pixel tiles, 60th-percentile relief threshold, seed 0), at most 50 per site.
- **Models:** the same 11 models. Depth Pro and Marigold run on all tiles.
- **Metric (fixed from here on):**
  1. Per tile, take the rotation with light closest to 0° (top) and the one closest to 180° (bottom).
  2. The sign is correct if corr > 0.
  3. Count b = correct at top and wrong at bottom, and c = the reverse.
- **Per-model rule:** binomial test over all new tiles, p < 0.01, in favour of light from above; and b > c in at least
  4 of the 6 sites.
- **Overall rule:** at least 5 of the 7 models that showed the effect on the first three sites must be confirmed.
  These are the 7 that had finished on Mars at that time: DA2-S/B/L, DA3-S/B/L and MoGe-2.

**Outcome: CONFIRMED.**
- All 7 of the 7 models named in the overall rule are confirmed (rule: ≥ 5).
- Over all 21 models (models added later, see below): 17 of 21 are confirmed.
- Not confirmed: Depth Pro, DP2-S, DP2-B and MoGe-3 L.

## Deviation: Depth Pro 2 added (18 Dec 2026, 20:02, before any Depth Pro 2 result)

- **Why:** Depth Pro 2 (Apple, Nov 2026) had been missed when the models were chosen. That was our error.
- **What:** all four sizes (`apple/DepthPro2-{S,B,L,H}` + `apple/DepthPro2-focal`), code commit `aa389cb`.
- **Tests:** synthetic, Mars t1–t3 and Mars t4–t9.
- **Rules:** exactly the same metric and rules, unchanged.
- **Execution details,** fixed before any result:
  - Metric `depth`, negated.
  - float32 on MPS, one image at a time.
  - Synthetic set of 500 images, because it was fast enough.

## Final list of added models (18 Dec 2026, 20:54, before any run of these models)

- **Models:** MoGe-3 (`moge-3-vitl`, `moge-3-vitg`), Marigold V2 (`depth/Log-stage2`, run with the authors' script) and
  UniDepth V2 (S/B/L).
- **Cross-check:** DA2-S and MoGe-2 are also run on the GPU server, on the first 50 tiles of t4, and compared with the
  Mac rows.
- **Left out:** DA3-LARGE-1.1 and Pixel-Perfect Depth, because they answer no new question.
- **Rules:**
  - Each model runs entirely on one machine.
  - Inputs are identical (checksummed).
  - Same code and same metric.
  - Every result is reported.
- **Settings,** fixed before any result:
  - MoGe-3: the same call as MoGe-2 (`use_fp16=False`, `apply_mask=False`, the authors' defaults).
  - UniDepth V2: the authors' defaults, metric depth negated.
  - Marigold V2: the authors' default checkpoint and script, native resolution 512, default seed, log depth negated.

## Pre-registration 6: the Moon (19 Dec 2026, 00:34; Moon tiles cut at about 01:04)

Written before seeing any lunar image or result, and before the UniDepth V2 and Marigold V2 results.

- **Data:** official LROC NAC DTMs (`LROLRC_2001/DATA/SDP/NAC_DTM`) and one full-resolution NAC orthoimage from the same
  folder. The orthoimage is resampled onto the DTM grid with the Mars code (bilinear).
- **Site selection,** by an objective rule using only the text descriptions in the archive index (`INDEX.TAB`), never
  the images:
  - Six terrain types, chosen by description keyword: mare `Mare`, highland `Highland`, rille `Rille|Rima|Rimae`,
    dome `Dome`, scarp `Scarp`, fresh crater `Fresh`.
  - For each type, take the first site in alphabetical order that:
    - has a DTM and at least one full-resolution orthoimage;
    - lies at |latitude| ≤ 60°, to avoid long polar shadows;
    - was not already taken for another type.
  - Orthoimage: the first full-resolution orthoimage in alphabetical order.
  - **Pre-specified replacement:** if a site failed to download or had fewer than 10 valid windows, the next site of the
    same type would be used. No replacement was needed.
- **Selected sites:** m1 CRISMNERIM1, m2 HLNDPHOTOM2, m3 HIPPALUS01, m4 GRTHSENNW, m5 BROUWERFLW1, m6 FRESH1.
- **Tiles:** exactly the Mars code (256-pixel tiles, window 363, 60th percentile, at most 50 per site, seed 0).
  The rule gave 273 tiles; m4 has 23.
- **Models:** all 21.
- **Rules:**
  - Per model: the same as pre-registration 5.
  - Overall: the finding is *replicated* on the Moon if at least 70 % of the models confirmed on the six new Mars
    sites are also confirmed on the Moon.
- **Known difference, stated in advance:** the lunar sun is usually lower and shadows are harder (there is no
  atmosphere). This may change the effect either way. The light-direction fit is unchanged.

**Outcome: REPLICATED.**
- 14 of 17 (82 %) of the Mars-confirmed models are confirmed on the Moon (rule: ≥ 70 %).
- MoGe-3 L is also confirmed on the Moon, but it is outside the denominator because it was not confirmed on Mars.

## Pre-registration 7: direct test of an image-centre prior (19 Dec 2026, 07:12, before any run)

- **Question:** does the centre effect seen in an exploratory analysis of the Mars and Moon data also appear when the
  input image has no structure at all?
- **Stimuli,** all 512 × 512, grey repeated in 3 channels, uint8, clipped to [0, 255]:
  - one uniform grey image (value 128);
  - 10 white-noise images, N(128, 20²), seeds 0–9;
  - 10 smooth-noise images (Gaussian blur σ = 4 px, rescaled to SD 20), seeds 100–109.
- **Measure:** D = Pearson correlation between the plane-detrended predicted closeness and a centred dome (−r² inside
  the inscribed circle). D > 0 means the centre is predicted nearer.
- **Model score:** mean D over the 20 noise images, with a sign test. The uniform image is descriptive only.
- **Prediction:** the sign of D equals the sign of the same model's centre coefficient on the six new Mars sites.
  - Models with |t| ≥ 3 on Mars are eligible: 18 models.
  - Predicted positive: DA2-S/B/L, DA3-S/B/L, MoGe-2, MoGe-3 L/g, DPT-Hybrid, DP2-S/B/L/H.
  - Predicted negative: Marigold v1, UniDepth V2 S/B, Depth Pro.
  - Not eligible: DPT-Large, Marigold V2, UniDepth V2 L.
- **Rule:** the sign agrees in at least 15 of the 18 eligible models.

**Outcome: NOT CONFIRMED** (12 of 18 agree). This is reported as a negative result, in the appendix.

## VGGT-Omega: added after all pre-registrations (19 Dec 2026, 10:16, before any VGGT-Omega run)

- **Checkpoint:** one only, `vggt_omega_1b_512.pt`.
- **Settings:** MPS, float32 (the authors' autocast is CUDA-only), one image at a time, the authors' own preprocessing,
  depth negated.
- **How it is reported:**
  - The pre-registration 5 and 6 rules are applied to it at the model level only.
  - It is never added to any pre-registered count (the 17/21, 14/17 and 12/18 above).
  - Its centre test is descriptive.
  - It appears in separate rows labelled "added after pre-registration".

## Exploratory analyses (not pre-registered)

These are labelled exploratory wherever they appear:
- the synthetic tables beyond pre-registration 4 and the Mars t1–t3 results;
- the fix gain (top accuracy minus the mean over the 12 rotations);
- the cluster bootstrap and site sign test;
- the terrain-shape and centre covariates;
- the correlation between the synthetic and the real effect across models.

## Correction 1: Depth Pro sign (21 Dec 2026, found during Study 2, after all results above)

- **Error:** `pilot.py` negated the Hugging Face Depth Pro output as if it were metric depth. In fact
  `DepthProForDepthEstimation.predicted_depth` is canonical inverse depth (larger = closer): the library's own
  post-processing returns depth = 1 / predicted_depth, and on a test tile the raw output correlates +1.00 with the inverse
  of the official depth. Depth Pro's closeness was therefore inverted everywhere. The conventions of all other models
  were re-checked against their APIs and are correct.
- **Found by:** Depth Pro reached only about 10% sign accuracy on Earth terrain (Study 2), where most models exceed 90%.
- **Correction:** `pilot.py` now uses the output as is. The stored Depth Pro scores are negated by
  `fix_depthpro_sign.py`. This is exact, because every score is linear in the closeness map. The originals are kept in
  `results/superseded_depthpro_sign/`. No model was re-run.
- **Effect on the pre-registered decisions: none.**
  - Pre-registration 5: Depth Pro stays not confirmed (60 / 45, p = 0.17). The total stays 17 of 21.
  - Pre-registration 6: unchanged (14 of 17). Depth Pro is not in the denominator.
  - Pre-registration 7: the registered Depth Pro sign (negative) was computed from the inverted output. The same rule on
    the corrected output predicts positive (coefficient +7.4 points/SD, t = +4.3). D is +0.26, so it agrees: 12 of 18,
    NOT CONFIRMED, as before. With the sign as registered it would be 11 of 18, also NOT CONFIRMED.
- **Effect on exploratory numbers:** the Depth Pro rows, and the across-model correlations that include Depth Pro, change.
  - Synthetic vs real: Spearman +0.35 becomes +0.23.
  - Mars-2 vs Moon: +0.55 becomes +0.63.
  - The paper reports the corrected values.
