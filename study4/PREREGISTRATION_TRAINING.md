<!-- Transcription of the project log for release (the original is in English). Not listed: run times that led to no decision, and the scheduling and resuming of runs, which do not affect any result. The scripts code/run_pilot.sh, run_train_server.sh, run_rest_server.sh and run_tests_unet.sh, named in the log, only call the released train.py and test_net.py and are not included. The paths of the three result summaries are those of this repository. Nothing else is changed. SHA-256 of the original log at the time of release: fa54a518c4a21bc20a05180b80020e9b45c39c6ff3c10a2000b93e8acb4b76a4 -->

# Study 4 (training light): advance specification

Status: **approved by the first author on 2026-12-25 19:40 UTC** (decisions D1-D5 as proposed, all work on the Mac). At this
time no data had been downloaded and nothing had been rendered, trained or run. From now on this file is append-only:
corrections are new dated lines in the log at the end.

## 1. Question
Does the light direction seen in training set the direction of the light-from-above prior?
Studies 1-3 show that the prior exists and follows the light. They do not show where it comes from.

Known before this study: DA2-S has a strong prior on the test sets used here (Mars-2 images b/c = 176/4; Mars-2
renders 139/5), and so has DPT-Hybrid (139/15; 99/14). The test sets are therefore not new; the trained networks are.

## 2. Training data
- **Heights:** swisstopo swissALTI3D (bare earth), 2 m asset.
- **Blocks:** 10 km x 10 km blocks, drawn in the seed-2027 order of Study 2, continuing after its last tried candidate.
  Same acceptance rule (all 100 tiles exist; central 1 km tile has a plane-detrended SD of at least 20 m), computed on
  swissALTI3D. The 7 blocks of Study 2 (e0-e6) are excluded.
- First 40 accepted blocks: training. Next 5: validation. If fewer than 45 are accepted, the last 5 are validation and
  the rest training, with at least 25 training blocks; otherwise stop and revise before any training.
- **Windows:** as in Study 2 (363 x 363 px, 60th-percentile relief rule, at most 50 per block, seed 0).

## 3. Training images
- Lambertian renderer of Study 3 (attached shadows only), with, per image: light elevation uniform in 20-70 deg, ambient
  uniform in 0.05-0.3, a smooth random albedo field (range 0.5-1.0) and Gaussian noise (SD 0-0.03).
- **The terrain is rotated by a uniform random angle before rendering, in every condition.** The light azimuth is then
  drawn in the image frame, independently of the terrain. The conditions differ only in that draw.
- Central 256 x 256 crop, upsampled to 512 x 512, grey pipeline of Study 3. No flips or other augmentation.
- With the same seed, the three conditions share the terrain, rotations, order and all other random draws.

## 4. Conditions
| condition | light azimuth (clockwise from the image top) |
|---|---|
| Top | uniform in [-60, +60] deg |
| Bottom | uniform in [120, 240] deg |
| All | uniform in [0, 360) deg |
| None (part A only) | the released checkpoint, not trained |

Five seeds (0-4) per trained condition.

## 5. Networks
- **Part A (primary): DA2-S,** all weights trained from the released checkpoint. AdamW, learning rate 5e-6 (encoder) and
  5e-5 (decoder), weight decay 0.01, batch 8, 3000 steps, cosine decay.
- **Part A2: DPT-Hybrid,** same settings. Run only if H4a holds for DA2-S.
- **Part B (control): U-Net with a ResNet-18 encoder,** random initial weights. AdamW, learning rate 3e-4, batch 16,
  20000 steps, cosine decay.
- **Loss:** mean squared error between predicted closeness and true height, both plane-detrended and standardised per
  image. The last step is used; no checkpoint is selected.
- Batch size and number of steps may be changed once, after the pilot and before any confirmatory training, by a dated
  line in the log. They are the same for all conditions.

## 6. Test sets (none used in training)
- Mars-2 renders (300 tiles, Study 3): **primary**.
- Mars-2 images (300 tiles, 12 rotations): **second decision, reported separately**.
- Moon and Earth, renders and images: secondary, no decision. The Earth blocks are Swiss, like the training terrain,
  but disjoint from it.

## 7. Metric
As in Studies 1-3: b = sign correct with light from the top and wrong with light from the bottom; c = the reverse;
two-sided binomial test; NaN counts as a wrong sign. Net flip rate = (b - c)/n, with the two-stage cluster-bootstrap 95%
interval (sites, then tiles; 5000 resamples, seed 0).
Per network:
- **up:** p < 0.01, b > c, and b > c in at least 4 of 6 sites;
- **down:** p < 0.01, c > b, and c > b in at least 4 of 6 sites;
- **near zero:** the 95% interval lies inside [-0.15, +0.15]. (On the Mars-2 renders the net light-flip rate
  is at least 0.18 for the 17 Mars-2-confirmed models, 0.14 for Depth Pro, and 0.45 for DA2-S.)

## 8. Entry condition
Each network must reach a sign accuracy of at least 80% on the validation blocks, under the light of its own condition.
If fewer than 4 of the 5 networks of a condition do, every rule that uses this condition is **not testable**, and this
is reported as such. All networks are reported, whether or not they pass.

## 9. Decision rules (part A, DA2-S)
- **H4a, the training light sets the direction:** all 5 Top networks are up and all 5 Bottom networks are down.
- **H4b, varied light removes the prior:** at least 4 of the 5 All networks are near zero.
- **H4a is contradicted** if at least 4 of the 5 Bottom networks are still up.
- Anything else: **no claim**.

Each rule is applied to the Mars-2 renders (primary) and, separately, to the Mars-2 images. If it holds on the renders
only, the claim is limited to renders. The same rules are reported for parts A2 and B; they do not change the decision
of part A.

## 10. Secondary analyses (no decision)
1. Light tuning over the 12 azimuths: direction and size of the peak.
2. Sign accuracy with light from the top and from the bottom. A net rate near zero with an accuracy near 50% is a loss
   of ability, not a removed prior, and will be described so.
3. Size of the response: SD of the plane-detrended output, relative to the released checkpoint.
4. General ability: correlation with the released checkpoint's output on a fixed set of ordinary photographs, to be
   named in the log before training.

## 11. Pilot
Mars-1 tiles, DA2-S, seed 100 (not used later), Top and Bottom, 300 steps. Checks: the code runs, the light azimuth is as
stated, the loss falls, no NaN, time and memory. No pilot number enters a decision.

## 12. Machines
- **Everything runs on the Mac (M4 Max, 36 GB, MPS):** data preparation, pilot, training and testing. The released DA2-S
  and DPT-Hybrid were run on this Mac in Studies 1-3, so the new results are comparable with the earlier ones.
- **Testing** of all networks, including the released checkpoints, is always on this Mac.
- **Fallback for training only:** if the pilot shows that training on the Mac takes too long, all 15 networks of a part are
  trained on the GPU server (RTX A5000) instead, never a mixture. This is decided by the first author after the pilot and
  before any confirmatory training, and is logged.

## 13. Looks at the data
Until all 15 networks of a part are trained and scored, only quality checks are made (row counts, NaN, timing, entry
condition). The analysis script is hashed before its single run.

## 14. What a positive result would and would not show
It would show that the light direction in training is **sufficient** to keep or reverse the prior. It would not show that
the released models acquired theirs in this way.

## Decisions (approved)
- **D1** DA2-S as the primary network. **D2** Swiss bare-earth heights for training. **D3** Five seeds, all of which must agree
  in H4a. **D4** The +/-0.15 margin. **D5** Mars-2 renders primary, Mars-2 images as a separate decision.

## Log (append-only after approval)
- 2026-12-25 19:40 UTC: approved; status, section 12 (machines) and the heading of the decisions updated from the draft.
- 2026-12-25 19:47 UTC: block selection run (code/select_blocks.py; STAC metadata and central swissALTI3D tiles only). Ranks 25-193 of the
  seed-2027 order: 169 candidates, 100 incomplete, 24 rejected (central SD < 20 m), 45 accepted (central SD 20.3-124.5 m).
  Training s01-s40, validation v1-v5. No block is shared with Study 2; 7 (6 training, 1 validation) touch a Study 2 block
  at an edge or corner. Tile years 2019-2026. Full log: select_log.tsv; asset links: sites.json.
- 2026-12-25 20:14 UTC: data and code ready; no network trained. All 4500 swissALTI3D tiles of the 45 blocks downloaded and opened
  (500 x 500 px each); 2000 training and 250 validation windows cut (tiles.log).
  Implementation details fixed now, where sections 2-10 left them open: heights are rotated with a cubic spline in the
  363 px window, then rendered and cropped; albedo is Gaussian-smoothed white noise (SD uniform in 8-40 px) scaled to
  0.5-1.0; noise is added before the 2x upsampling; each tile is used once per epoch; input preprocessing is that of the
  released model; DA2-S and DPT-Hybrid are trained with dropout off and fixed normalisation statistics; no warm-up; the
  cosine decay ends at zero; float32. Entry condition: one image per validation window with the light of the network's
  own condition, r > 0. The bootstrap uses a new generator with seed 0 for every network and set.
  Checks (code/checks.py): with one key the three conditions differ only in the light azimuth; a light fit returns the
  intended azimuth (median deviation 2.0 deg); the training forward pass equals the test forward pass; gradients are
  finite for the three architectures on MPS (backward pass only, no optimizer step). The test code with the released
  DA2-S reproduces the stored results of Studies 1-3 exactly (3 tiles on each of 5 sets). analyze_study4.py was tried on
  made-up results only. Restarting an unfinished training run is not tested yet; it is checked in the pilot.
  Still open: the set of ordinary photographs for section 10, item 4, to be named here before any confirmatory training.
- 2026-12-25 20:41 UTC: pilot done (code/run_pilot.sh; DA2-S, seed 100, 300 steps, Top and Bottom, on the Mac). Checks only; no b, c, p or
  verdict was computed. Loss, mean of the first and last 50 steps: Top 0.41 -> 0.15, Bottom 0.68 -> 0.23. No NaN in
  training or scoring (Mars-1 renders and images, validation). The Bottom run was stopped at step 250 and resumed
  correctly. Entry-condition check on the validation windows (sign accuracy under own light): Top 100%, Bottom 99%; under
  the opposite light 1% and 2%. Batch size, steps and all settings stay as specified in section 5; training stays on the Mac.
- 2026-12-25 20:44 UTC: photographs for section 10, item 4: the 200 test images of BSDS500 (BSR_bsds500.tgz, UC Berkeley), central square
  crop, resized to 512 x 512. Per network: Pearson r between its output and that of the released checkpoint, per image.
  Confirmatory training of part A (DA2-S, 15 networks) starts after this entry, in the order seed 0-4 and, within a seed,
  Top, Bottom, All (code/run_main.sh). The runs compute no b, c or verdict.
- 2026-12-26 12:56 UTC: all 15 networks of part A trained (3000 steps each) and, with the released checkpoint, scored on every set; every run
  ended without error. Quality checks before the analysis: 128 result files, 300 / 273 / 300 tiles (Mars-2, Moon, Earth),
  250 validation windows and 200 photographs, identical rows for all networks, no NaN. Entry condition (section 8), sign
  accuracy under own light: Top 100% for all 5; Bottom 99.6-100%; All 95.6-97.2%; all 15 pass. No b, c or verdict was
  computed. Hashes: results_da2s.sha256 (SHA-256 33df052f23ec8af3a5f92f040b481fe5a6c934511d6d57ce6f085bd13141d0b9), nets_da2s.sha256.
  The single run of code/analyze_study4.py (hash unchanged) follows this entry.
- 2026-12-26 12:56 UTC: single run of the analysis made; output results/results_summary_study4_da2s.md (SHA-256 1529ab8ebb8f056999aed80971cadd81909343fa0c22c93aa05a5d5b812c5719).
  Mars-2 renders (primary): H4a holds (Top up 5/5, Bottom down 5/5); H4b no claim (near zero 0/5; net rates of the All
  networks -0.27 to +0.23, three down, one up, one neither). Mars-2 images (separate decision): H4a holds; H4b holds (4/5).
  Secondary sets: H4a pattern on all four; H4b pattern on the Earth renders only (5/5; Moon renders 3/5, Moon images 3/5,
  Earth images 2/5). Section 10.2: accuracy of the All networks with light from the top / bottom is 99-100% / 99-100% on the
  Earth renders, 42-75% / 52-69% on the Mars-2 renders and 10-18% / 9-19% on the Moon renders, so a near-zero net rate on
  the Moon is not evidence of a removed prior with intact ability. Section 10.3: median output SD 3.4-4.8 times that of
  the released checkpoint. Section 10.4: median r with the released checkpoint on the 200 photographs 0.92-0.96.
  The condition for part A2 (H4a holds for DA2-S) is met; A2 and B are not started.
- 2026-12-26 13:35 UTC: part A2 (DPT-Hybrid), check before training; no b, c or verdict of a fine-tuned network was computed.
  Timing run with seed 100 (not used later), Top, 300 steps: loss, mean of the first and last 50 steps, 0.81 -> 0.37; no
  NaN; sign accuracy on the validation windows 98% under own light and 4% under the opposite light. The test code with the released DPT-Hybrid reproduces the stored results of Studies
  1-3 exactly (3 tiles on each of the 6 sets). All settings and rules stay as specified; the results of part A were known.
  Confirmatory training of part A2 (15 networks) starts after this entry with code/run_main.sh, in the same order.
- 2026-12-27 10:19 UTC: all 15 networks of part A2 (DPT-Hybrid) trained (3000 steps each) and, with the released checkpoint, scored on every
  set; every run ended without error. Quality checks before the analysis: 128 result files, 300 / 273 / 300 tiles, 250
  validation windows, 200 photographs, identical rows for all networks, no NaN. Entry condition, sign accuracy under own
  light: Top 99.2-100%, Bottom 100%, All 89.2-93.2%; all 15 pass. No b, c or verdict was computed.
  Hashes: results_dpt_hybrid.sha256 (SHA-256 2cdf4745a5976e4464789cb3ba77931e04e60acfcc086945c8bef6ae4824d682), nets_dpt_hybrid.sha256.
  The single run of code/analyze_study4.py for this part (hash unchanged) follows this entry.
- 2026-12-27 10:19 UTC: single run of the analysis for part A2 made; output results/results_summary_study4_dpt_hybrid.md (SHA-256
  90151be61ca15e234757f457cc5df6178b1ca5dc5fa225eea831cef5a52542f0).
  Mars-2 renders (primary): H4a holds (Top up 5/5, Bottom down 5/5); H4b no claim (near zero 0/5; the 5 All networks are
  up, net rates +0.10 to +0.19, released checkpoint +0.28). Mars-2 images (separate decision): H4a holds; H4b no claim
  (1/5). Secondary sets: H4a pattern on all four; H4b pattern on the Earth renders and images (5/5 each), not on the Moon
  renders (3/5) or images (1/5). Section 10.2: accuracy of the All networks with light from the top / bottom is 94-97% /
  91-96% on the Earth renders, 70-73% / 53-60% on the Mars-2 renders and 36-43% / 34-42% on the Moon renders.
  Section 10.3: median output SD 2.0-3.0 times that of the released checkpoint. Section 10.4: median r with the released
  checkpoint on the 200 photographs 0.85-0.93. These results do not change the decision of part A. Part B is not started.
- 2026-12-28 00:02 UTC: part B (U-Net), checks and decisions before training; no b, c or verdict of a U-Net was computed. The results of parts
  A and A2 were known. Timing runs with seed 100 (not used later), 500 steps. Mac, Top: mean loss of steps 1-250 and
  251-500 0.83 and 0.55, no NaN; sign accuracy on the validation windows 97.6% under own light, 2.0% under the opposite
  light, 48% over all azimuths; 0.84 s per step, about 70 h for 15 networks. GPU server, both cards at once, Top and Bottom:
  loss 0.82 and 0.56 for each, no NaN; 0.26 s per step, about 12 h for 15 networks.
  Machine (section 12): training on the Mac takes too long, so the first author decided that all 15 U-Nets are trained on
  the GPU server (two RTX A5000), none on the Mac. All testing stays on the Mac. Code and training tiles on the server have the
  same SHA-256 as on the Mac, and 12 training images made on both machines are identical. Software on the server: Python
  3.12.3, PyTorch 2.10.0 (CUDA 12.8), NumPy 2.4.2, SciPy 1.17.0; on the Mac: PyTorch 2.15.0, NumPy 2.5.5, SciPy 1.18.1.
  Section 10, items 3 and 4 do not apply to part B: a U-Net has no released checkpoint to compare with. Any photograph
  scores that code/run_main.sh writes for the U-Nets are not used. Batch size, steps and all other settings and rules stay
  as specified. Confirmatory training of part B (15 networks) starts after this entry with code/run_train_server.sh, in
  the order seed 0-4 and, within a seed, Top, Bottom, All, alternating between the two cards.
- 2026-12-28 00:10 UTC: part B, order of the runs only; no U-Net is trained to the end or tested yet. The open runs are done on
  whichever of the two cards is free. Each network is tested on the Mac as soon as it is trained, without photographs; no
  b, c or verdict is computed before all 15 are trained and scored.
- 2026-12-28 14:03 UTC: all 15 networks of part B (U-Net) trained on the GPU server (20000 steps each) and scored on every set on the
  Mac; every run ended without error. Quality checks before the analysis: 105 result files, 300 / 273 / 300 tiles, 250
  validation windows, identical rows for all networks, no NaN. Entry condition, sign accuracy under own light: Top 100% for
  all 5; Bottom 99.6-100%; All 92.8-95.2%; all 15 pass. No b, c or verdict was computed.
  Hashes: results_unet.sha256 (SHA-256 8cad86a966604aaf757b6fe87f59f778f13c1f4b40e450b650f5cbb5b783ca38), nets_unet.sha256.
  The single run of code/analyze_study4.py for this part (hash unchanged) follows this entry.
- 2026-12-28 14:03 UTC: single run of the analysis for part B made; output results/results_summary_study4_unet.md (SHA-256
  526f521e41e9d7d788f5f9738f48f71c96f3f4e642a131201e53ccbfa638f4bb).
  Mars-2 renders (primary): H4a holds (Top up 5/5, Bottom down 5/5); H4b no claim (near zero 1/5; net rates of the All
  networks -0.11 to +0.14, one up, one down, one near zero, two neither). Mars-2 images (separate decision): H4a holds;
  H4b holds (5/5). Secondary sets: H4a pattern on all four; H4b pattern on the Moon images (5/5), Earth renders (5/5) and
  Earth images (4/5), not on the Moon renders (3/5). Section 10.2: accuracy of the All networks with light from the top /
  bottom is 93-99% / 95-99% on the Earth renders, 54-66% / 52-67% on the Mars-2 renders and 19-29% / 13-33% on the Moon
  renders. Sections 10.3 and 10.4 do not apply. These results do not change the decision of part A. All parts are done.
