# Study 4 (training light), part unet: pre-specified analysis

## Entry condition (section 8)

| network | accuracy, light from top range | bottom range | all | own light >= 80% | output SD / released |
|---|---|---|---|---|---|
| unet_top_s0 | 100% | 0% | 52% | yes | — |
| unet_top_s1 | 100% | 1% | 53% | yes | — |
| unet_top_s2 | 100% | 0% | 52% | yes | — |
| unet_top_s3 | 100% | 1% | 52% | yes | — |
| unet_top_s4 | 100% | 0% | 53% | yes | — |
| unet_bottom_s0 | 0% | 100% | 54% | yes | — |
| unet_bottom_s1 | 0% | 100% | 53% | yes | — |
| unet_bottom_s2 | 0% | 100% | 53% | yes | — |
| unet_bottom_s3 | 0% | 100% | 55% | yes | — |
| unet_bottom_s4 | 1% | 100% | 55% | yes | — |
| unet_all_s0 | 94% | 94% | 95% | yes | — |
| unet_all_s1 | 95% | 97% | 94% | yes | — |
| unet_all_s2 | 98% | 96% | 95% | yes | — |
| unet_all_s3 | 97% | 96% | 94% | yes | — |
| unet_all_s4 | 97% | 94% | 93% | yes | — |

## render_mars2 (PRIMARY decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| unet_top_s0 | 293 / 0 | 1.3e-88 | 6 / 0 | +0.98 [+0.94, +1.00] | up | 99% / 1% | +2 deg (61 pts) |
| unet_top_s1 | 291 / 0 | 5.0e-88 | 6 / 0 | +0.97 [+0.92, +1.00] | up | 98% / 1% | -1 deg (61 pts) |
| unet_top_s2 | 294 / 0 | 6.3e-89 | 6 / 0 | +0.98 [+0.94, +1.00] | up | 99% / 1% | -6 deg (61 pts) |
| unet_top_s3 | 295 / 0 | 3.1e-89 | 6 / 0 | +0.98 [+0.95, +1.00] | up | 99% / 1% | +0 deg (61 pts) |
| unet_top_s4 | 295 / 0 | 3.1e-89 | 6 / 0 | +0.98 [+0.95, +1.00] | up | 99% / 1% | -3 deg (61 pts) |
| unet_bottom_s0 | 0 / 297 | 7.9e-90 | 0 / 6 | -0.99 [-1.00, -0.97] | down | 1% / 100% | +180 deg (61 pts) |
| unet_bottom_s1 | 0 / 298 | 3.9e-90 | 0 / 6 | -0.99 [-1.00, -0.98] | down | 0% / 100% | +175 deg (62 pts) |
| unet_bottom_s2 | 0 / 296 | 1.6e-89 | 0 / 6 | -0.99 [-1.00, -0.96] | down | 1% / 100% | +180 deg (61 pts) |
| unet_bottom_s3 | 0 / 298 | 3.9e-90 | 0 / 6 | -0.99 [-1.00, -0.97] | down | 0% / 99% | -175 deg (62 pts) |
| unet_bottom_s4 | 0 / 299 | 2.0e-90 | 0 / 6 | -1.00 [-1.00, -0.99] | down | 0% / 100% | +175 deg (62 pts) |
| unet_all_s0 | 65 / 52 | 2.7e-01 | 3 / 2 | +0.04 [-0.11, +0.20] | — | 63% / 59% | +81 deg (10 pts) |
| unet_all_s1 | 48 / 80 | 5.9e-03 | 0 / 5 | -0.11 [-0.20, -0.01] | down | 56% / 67% | -142 deg (4 pts) |
| unet_all_s2 | 85 / 43 | 2.6e-04 | 6 / 0 | +0.14 [+0.05, +0.22] | up | 66% / 52% | -7 deg (11 pts) |
| unet_all_s3 | 56 / 80 | 4.8e-02 | 2 / 4 | -0.08 [-0.23, +0.06] | — | 54% / 62% | -115 deg (7 pts) |
| unet_all_s4 | 53 / 64 | 3.6e-01 | 2 / 4 | -0.04 [-0.14, +0.08] | near zero | 57% / 60% | -22 deg (2 pts) |

- **H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)**
- **H4b NO CLAIM (All near zero 1/5)**

## image_mars2 (separate decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| unet_top_s0 | 257 / 12 | 5.2e-61 | 6 / 0 | +0.82 [+0.61, +0.96] | up | 95% / 13% | -0 deg (47 pts) |
| unet_top_s1 | 250 / 13 | 4.9e-58 | 6 / 0 | +0.79 [+0.51, +0.97] | up | 94% / 15% | -0 deg (46 pts) |
| unet_top_s2 | 251 / 15 | 2.2e-56 | 6 / 0 | +0.79 [+0.55, +0.96] | up | 94% / 15% | -4 deg (47 pts) |
| unet_top_s3 | 252 / 11 | 1.2e-60 | 6 / 0 | +0.80 [+0.58, +0.95] | up | 96% / 15% | -4 deg (47 pts) |
| unet_top_s4 | 258 / 12 | 2.7e-61 | 6 / 0 | +0.82 [+0.63, +0.96] | up | 95% / 13% | -0 deg (48 pts) |
| unet_bottom_s0 | 15 / 264 | 5.5e-60 | 0 / 6 | -0.83 [-0.96, -0.66] | down | 11% / 94% | -177 deg (49 pts) |
| unet_bottom_s1 | 11 / 267 | 6.7e-65 | 0 / 6 | -0.85 [-0.95, -0.73] | down | 10% / 95% | +180 deg (50 pts) |
| unet_bottom_s2 | 17 / 247 | 1.8e-53 | 0 / 6 | -0.77 [-0.95, -0.50] | down | 17% / 94% | +180 deg (46 pts) |
| unet_bottom_s3 | 14 / 260 | 7.7e-60 | 0 / 6 | -0.82 [-0.96, -0.63] | down | 13% / 95% | -178 deg (48 pts) |
| unet_bottom_s4 | 17 / 252 | 7.7e-55 | 0 / 6 | -0.78 [-0.95, -0.53] | down | 15% / 94% | -178 deg (46 pts) |
| unet_all_s0 | 20 / 23 | 7.6e-01 | 2 / 4 | -0.01 [-0.08, +0.07] | near zero | 80% / 81% | +123 deg (3 pts) |
| unet_all_s1 | 21 / 26 | 5.6e-01 | 1 / 2 | -0.02 [-0.08, +0.05] | near zero | 78% / 80% | -119 deg (2 pts) |
| unet_all_s2 | 35 / 12 | 1.1e-03 | 5 / 1 | +0.08 [+0.00, +0.15] | up, near zero | 82% / 74% | +11 deg (3 pts) |
| unet_all_s3 | 17 / 22 | 5.2e-01 | 1 / 3 | -0.02 [-0.06, +0.03] | near zero | 76% / 77% | +170 deg (2 pts) |
| unet_all_s4 | 23 / 20 | 7.6e-01 | 3 / 2 | +0.01 [-0.04, +0.07] | near zero | 81% / 80% | -53 deg (2 pts) |

- **H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)**
- **H4b HOLDS: varied light removes the prior (All near zero 5/5)**

## render_moon (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| unet_top_s0 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -3 deg (62 pts) |
| unet_top_s1 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +2 deg (62 pts) |
| unet_top_s2 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -5 deg (62 pts) |
| unet_top_s3 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -4 deg (62 pts) |
| unet_top_s4 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -0 deg (62 pts) |
| unet_bottom_s0 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +180 deg (62 pts) |
| unet_bottom_s1 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +176 deg (62 pts) |
| unet_bottom_s2 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +178 deg (62 pts) |
| unet_bottom_s3 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +178 deg (62 pts) |
| unet_bottom_s4 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +178 deg (62 pts) |
| unet_all_s0 | 22 / 35 | 1.1e-01 | 1 / 5 | -0.05 [-0.14, +0.05] | near zero | 20% / 25% | +104 deg (3 pts) |
| unet_all_s1 | 14 / 49 | 1.1e-05 | 0 / 5 | -0.13 [-0.25, -0.02] | down | 20% / 33% | +170 deg (5 pts) |
| unet_all_s2 | 50 / 6 | 1.0e-09 | 5 / 1 | +0.16 [+0.05, +0.26] | up | 29% / 13% | +5 deg (9 pts) |
| unet_all_s3 | 20 / 23 | 7.6e-01 | 2 / 3 | -0.01 [-0.11, +0.09] | near zero | 19% / 20% | -63 deg (4 pts) |
| unet_all_s4 | 22 / 27 | 5.7e-01 | 2 / 4 | -0.02 [-0.12, +0.08] | near zero | 23% / 25% | -69 deg (5 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b NO CLAIM (All near zero 3/5)

## image_moon (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| unet_top_s0 | 244 / 14 | 2.1e-55 | 6 / 0 | +0.84 [+0.72, +0.94] | up | 91% / 7% | -5 deg (50 pts) |
| unet_top_s1 | 244 / 14 | 2.1e-55 | 6 / 0 | +0.84 [+0.72, +0.94] | up | 91% / 7% | -1 deg (49 pts) |
| unet_top_s2 | 251 / 13 | 2.6e-58 | 6 / 0 | +0.87 [+0.75, +0.97] | up | 93% / 6% | -7 deg (51 pts) |
| unet_top_s3 | 241 / 16 | 9.9e-53 | 6 / 0 | +0.82 [+0.70, +0.93] | up | 90% / 7% | -7 deg (50 pts) |
| unet_top_s4 | 246 / 14 | 5.9e-56 | 6 / 0 | +0.85 [+0.72, +0.94] | up | 92% / 7% | -1 deg (50 pts) |
| unet_bottom_s0 | 14 / 244 | 2.1e-55 | 0 / 6 | -0.84 [-0.94, -0.71] | down | 7% / 91% | -179 deg (50 pts) |
| unet_bottom_s1 | 15 / 243 | 3.5e-54 | 0 / 6 | -0.84 [-0.95, -0.69] | down | 7% / 91% | +178 deg (50 pts) |
| unet_bottom_s2 | 15 / 242 | 6.5e-54 | 0 / 6 | -0.83 [-0.93, -0.71] | down | 7% / 90% | +177 deg (50 pts) |
| unet_bottom_s3 | 14 / 243 | 4.0e-55 | 0 / 6 | -0.84 [-0.95, -0.71] | down | 7% / 91% | -179 deg (50 pts) |
| unet_bottom_s4 | 15 / 246 | 5.2e-55 | 0 / 6 | -0.85 [-0.96, -0.70] | down | 7% / 92% | +179 deg (50 pts) |
| unet_all_s0 | 25 / 16 | 2.1e-01 | 4 / 1 | +0.03 [-0.02, +0.09] | near zero | 28% / 25% | +63 deg (4 pts) |
| unet_all_s1 | 6 / 21 | 5.9e-03 | 0 / 4 | -0.05 [-0.10, -0.01] | down, near zero | 19% / 25% | -145 deg (3 pts) |
| unet_all_s2 | 18 / 6 | 2.3e-02 | 5 / 0 | +0.04 [+0.00, +0.10] | near zero | 22% / 17% | +11 deg (4 pts) |
| unet_all_s3 | 6 / 7 | 1.0e+00 | 2 / 2 | -0.00 [-0.03, +0.03] | near zero | 19% / 19% | -122 deg (1 pts) |
| unet_all_s4 | 22 / 15 | 3.2e-01 | 4 / 2 | +0.03 [-0.05, +0.10] | near zero | 28% / 25% | -15 deg (3 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b HOLDS: varied light removes the prior (All near zero 5/5)

## render_earth (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| unet_top_s0 | 289 / 0 | 2.0e-87 | 6 / 0 | +0.96 [+0.92, +1.00] | up | 99% / 3% | +2 deg (57 pts) |
| unet_top_s1 | 289 / 0 | 2.0e-87 | 6 / 0 | +0.96 [+0.92, +1.00] | up | 99% / 3% | -1 deg (56 pts) |
| unet_top_s2 | 290 / 0 | 1.0e-87 | 6 / 0 | +0.97 [+0.92, +1.00] | up | 100% / 3% | -1 deg (57 pts) |
| unet_top_s3 | 285 / 0 | 3.2e-86 | 6 / 0 | +0.95 [+0.89, +0.99] | up | 100% / 5% | -2 deg (55 pts) |
| unet_top_s4 | 290 / 0 | 1.0e-87 | 6 / 0 | +0.97 [+0.92, +1.00] | up | 99% / 2% | -1 deg (57 pts) |
| unet_bottom_s0 | 0 / 288 | 4.0e-87 | 0 / 6 | -0.96 [-1.00, -0.91] | down | 3% / 99% | -180 deg (58 pts) |
| unet_bottom_s1 | 0 / 292 | 2.5e-88 | 0 / 6 | -0.97 [-1.00, -0.93] | down | 2% / 99% | +177 deg (59 pts) |
| unet_bottom_s2 | 0 / 285 | 3.2e-86 | 0 / 6 | -0.95 [-1.00, -0.87] | down | 5% / 100% | -179 deg (57 pts) |
| unet_bottom_s3 | 0 / 286 | 1.6e-86 | 0 / 6 | -0.95 [-1.00, -0.88] | down | 3% / 99% | -178 deg (58 pts) |
| unet_bottom_s4 | 1 / 278 | 5.8e-82 | 0 / 6 | -0.92 [-0.99, -0.83] | down | 6% / 99% | +178 deg (57 pts) |
| unet_all_s0 | 12 / 11 | 1.0e+00 | 3 / 1 | +0.00 [-0.03, +0.04] | near zero | 95% / 95% | +148 deg (1 pts) |
| unet_all_s1 | 6 / 12 | 2.4e-01 | 0 / 4 | -0.02 [-0.05, +0.01] | near zero | 95% / 97% | -130 deg (1 pts) |
| unet_all_s2 | 5 / 2 | 4.5e-01 | 2 / 0 | +0.01 [-0.00, +0.04] | near zero | 99% / 98% | -34 deg (1 pts) |
| unet_all_s3 | 2 / 7 | 1.8e-01 | 0 / 2 | -0.02 [-0.05, +0.00] | near zero | 97% / 99% | -168 deg (1 pts) |
| unet_all_s4 | 6 / 13 | 1.7e-01 | 0 / 4 | -0.02 [-0.06, +0.01] | near zero | 93% / 95% | -169 deg (2 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b HOLDS: varied light removes the prior (All near zero 5/5)

## image_earth (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| unet_top_s0 | 215 / 33 | 6.7e-34 | 6 / 0 | +0.61 [+0.33, +0.83] | up | 80% / 20% | -3 deg (32 pts) |
| unet_top_s1 | 216 / 40 | 2.2e-30 | 6 / 0 | +0.59 [+0.33, +0.82] | up | 79% / 21% | -10 deg (32 pts) |
| unet_top_s2 | 212 / 40 | 1.8e-29 | 6 / 0 | +0.57 [+0.37, +0.77] | up | 78% / 20% | -12 deg (31 pts) |
| unet_top_s3 | 207 / 43 | 6.4e-27 | 6 / 0 | +0.55 [+0.26, +0.81] | up | 76% / 21% | -9 deg (30 pts) |
| unet_top_s4 | 221 / 36 | 1.2e-33 | 6 / 0 | +0.62 [+0.35, +0.84] | up | 79% / 18% | +1 deg (33 pts) |
| unet_bottom_s0 | 27 / 227 | 1.5e-40 | 0 / 6 | -0.67 [-0.86, -0.44] | down | 17% / 83% | +179 deg (37 pts) |
| unet_bottom_s1 | 31 / 228 | 3.0e-38 | 0 / 6 | -0.66 [-0.88, -0.41] | down | 16% / 82% | +173 deg (37 pts) |
| unet_bottom_s2 | 38 / 219 | 4.2e-32 | 0 / 6 | -0.60 [-0.84, -0.33] | down | 20% / 80% | -178 deg (33 pts) |
| unet_bottom_s3 | 30 / 229 | 4.1e-39 | 0 / 6 | -0.66 [-0.87, -0.44] | down | 18% / 84% | -173 deg (36 pts) |
| unet_bottom_s4 | 37 / 213 | 3.1e-31 | 0 / 6 | -0.59 [-0.82, -0.33] | down | 20% / 79% | -179 deg (33 pts) |
| unet_all_s0 | 29 / 27 | 8.9e-01 | 3 / 2 | +0.01 [-0.05, +0.07] | near zero | 57% / 56% | +77 deg (6 pts) |
| unet_all_s1 | 14 / 38 | 1.2e-03 | 1 / 5 | -0.08 [-0.15, -0.01] | down, near zero | 54% / 62% | -152 deg (5 pts) |
| unet_all_s2 | 25 / 17 | 2.8e-01 | 4 / 1 | +0.03 [-0.03, +0.08] | near zero | 62% / 59% | -0 deg (3 pts) |
| unet_all_s3 | 23 / 32 | 2.8e-01 | 1 / 5 | -0.03 [-0.09, +0.03] | near zero | 61% / 64% | -111 deg (3 pts) |
| unet_all_s4 | 43 / 15 | 3.1e-04 | 5 / 1 | +0.09 [+0.02, +0.16] | up | 60% / 51% | +28 deg (5 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b HOLDS: varied light removes the prior (All near zero 4/5)

