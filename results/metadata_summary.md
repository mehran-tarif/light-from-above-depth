# Robustness: light direction from acquisition metadata instead of the DTM fit (exploratory)

rotation sign check: median |fit(rot 30) - (fit(rot 0) - 30)| = 1.7 deg

## Sun azimuth per site (image frame, clockwise from top): metadata vs circular mean of the DTM fit at rotation 0

| site | metadata | DTM fit | difference |
|---|---|---|---|
| m1 | 243.2 | 248.9 | 5.7 |
| m2 | 90.4 | 86.2 | 4.1 |
| m3 | 303.1 | 297.5 | 5.6 |
| m4 | 143.8 | 153.0 | 9.2 |
| m5 | 40.7 | 43.3 | 2.6 |
| m6 | 69.9 | 65.7 | 4.2 |
| t1 | 255.9 | 274.4 | 18.5 |
| t2 | 279.4 | 287.8 | 8.4 |
| t3 | 293.0 | 290.3 | 2.7 |
| t4 | 68.6 | 49.0 | 19.6 |
| t5 | 68.2 | 81.5 | 13.3 |
| t6 | 278.8 | 284.3 | 5.5 |
| t7 | 283.6 | 292.7 | 9.1 |
| t8 | 284.5 | 279.1 | 5.4 |
| t9 | 277.8 | 281.6 | 3.8 |

## Mars-2 (6 sites; pre-reg 5 rule)

| model | b / c (fit) | confirmed | gain | b / c (metadata) | confirmed | gain |
|---|---|---|---|---|---|---|
| DA2-S | 176 / 4 | yes | +28.8 | 166 / 3 | yes | +26.1 |
| DA2-B | 109 / 12 | yes | +17.1 | 117 / 10 | yes | +18.8 |
| DA2-L | 80 / 11 | yes | +11.6 | 84 / 9 | yes | +11.3 |
| DA3-S | 76 / 34 | yes | +6.8 | 83 / 29 | yes | +8.5 |
| DA3-B | 86 / 32 | yes | +7.0 | 77 / 28 | yes | +7.0 |
| DA3-L | 100 / 28 | yes | +13.8 | 83 / 29 | yes | +11.5 |
| MoGe-2 | 65 / 12 | yes | +10.6 | 73 / 13 | yes | +11.0 |
| MoGe-3 L | 49 / 32 | no | +5.0 | 47 / 30 | no | +3.7 |
| MoGe-3 g | 142 / 13 | yes | +17.9 | 143 / 9 | yes | +18.9 |
| DPT-Hybrid | 139 / 15 | yes | +20.9 | 146 / 16 | yes | +19.9 |
| DPT-Large | 148 / 19 | yes | +23.9 | 152 / 11 | yes | +25.9 |
| Depth Pro | 60 / 45 | no | +3.9 | 60 / 45 | no | +1.6 |
| DP2-S | 57 / 39 | no | +3.3 | 54 / 31 | no | +4.3 |
| DP2-B | 53 / 51 | no | +1.1 | 60 / 50 | no | +3.1 |
| DP2-L | 73 / 10 | yes | +9.9 | 93 / 13 | yes | +14.2 |
| DP2-H | 129 / 11 | yes | +19.1 | 127 / 7 | yes | +19.7 |
| Marigold v1 (LCM) | 100 / 10 | yes | +12.6 | 102 / 14 | yes | +14.0 |
| Marigold V2 | 157 / 18 | yes | +22.2 | 162 / 17 | yes | +22.9 |
| UniDepth V2 S | 74 / 17 | yes | +6.6 | 66 / 23 | yes | +4.9 |
| UniDepth V2 B | 102 / 10 | yes | +14.6 | 91 / 17 | yes | +15.6 |
| UniDepth V2 L | 83 / 13 | yes | +9.0 | 94 / 13 | yes | +11.3 |
| VGGT-Ω 1B-512 (added after pre-registration) | 125 / 9 | yes | +16.1 | 126 / 10 | yes | +16.1 |

## Moon (6 sites; pre-reg 6 rule)

| model | b / c (fit) | confirmed | gain | b / c (metadata) | confirmed | gain |
|---|---|---|---|---|---|---|
| DA2-S | 128 / 8 | yes | +21.5 | 136 / 15 | yes | +22.6 |
| DA2-B | 115 / 9 | yes | +19.2 | 114 / 10 | yes | +17.3 |
| DA2-L | 93 / 5 | yes | +17.9 | 101 / 8 | yes | +19.4 |
| DA3-S | 65 / 21 | yes | +9.6 | 60 / 20 | yes | +9.6 |
| DA3-B | 67 / 19 | yes | +13.7 | 61 / 21 | yes | +13.0 |
| DA3-L | 77 / 30 | yes | +12.0 | 83 / 26 | yes | +13.9 |
| MoGe-2 | 37 / 13 | yes | +1.0 | 38 / 15 | yes | -1.9 |
| MoGe-3 L | 40 / 15 | yes | -0.5 | 41 / 16 | yes | -2.3 |
| MoGe-3 g | 116 / 9 | yes | +23.4 | 119 / 15 | yes | +24.5 |
| DPT-Hybrid | 88 / 37 | yes | +8.2 | 93 / 24 | yes | +12.6 |
| DPT-Large | 91 / 19 | yes | +16.5 | 98 / 22 | yes | +16.9 |
| Depth Pro | 32 / 56 | no | -7.2 | 38 / 47 | no | -5.7 |
| DP2-S | 41 / 41 | no | +0.9 | 39 / 33 | no | -0.2 |
| DP2-B | 40 / 45 | no | -1.2 | 41 / 41 | no | +0.7 |
| DP2-L | 39 / 13 | yes | +4.2 | 46 / 14 | yes | +3.9 |
| DP2-H | 129 / 6 | yes | +21.8 | 138 / 7 | yes | +25.9 |
| Marigold v1 (LCM) | 42 / 26 | no | -0.3 | 43 / 27 | no | +1.9 |
| Marigold V2 | 51 / 36 | no | +0.4 | 54 / 43 | no | -1.4 |
| UniDepth V2 S | 36 / 25 | no | -0.9 | 36 / 27 | no | +0.9 |
| UniDepth V2 B | 34 / 15 | yes | +1.2 | 34 / 22 | no | +0.8 |
| UniDepth V2 L | 46 / 19 | yes | +0.6 | 48 / 29 | no | -0.9 |
| VGGT-Ω 1B-512 (added after pre-registration) | 71 / 10 | yes | +11.1 | 83 / 6 | yes | +12.9 |

## Pre-registered decisions with each light source (21 models)

- fit: Mars-2 confirmed 17 of 21; Moon 14 of 17 = 82% (rule >= 70%)
- meta: Mars-2 confirmed 17 of 21; Moon 12 of 17 = 71% (rule >= 70%)
- same Mars-2 set: True; Moon lost with metadata: ['unid2b', 'unid2l']; gained: []
- fix gain, 21 models x 2 sets: Spearman(fit, metadata) = +0.97; max fit +28.8, max metadata +26.1
