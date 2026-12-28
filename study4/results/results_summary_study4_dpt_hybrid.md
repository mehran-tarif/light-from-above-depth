# Study 4 (training light), part dpt_hybrid: pre-specified analysis

## Entry condition (section 8)

| network | accuracy, light from top range | bottom range | all | own light >= 80% | output SD / released |
|---|---|---|---|---|---|
| dpt_hybrid_released | 70% | 42% | 54% | — | 1.00 |
| dpt_hybrid_top_s0 | 100% | 1% | 52% | yes | 2.72 |
| dpt_hybrid_top_s1 | 100% | 1% | 52% | yes | 2.75 |
| dpt_hybrid_top_s2 | 100% | 1% | 52% | yes | 2.69 |
| dpt_hybrid_top_s3 | 99% | 1% | 53% | yes | 2.56 |
| dpt_hybrid_top_s4 | 100% | 2% | 52% | yes | 2.46 |
| dpt_hybrid_bottom_s0 | 1% | 100% | 53% | yes | 2.20 |
| dpt_hybrid_bottom_s1 | 1% | 100% | 52% | yes | 2.01 |
| dpt_hybrid_bottom_s2 | 0% | 100% | 53% | yes | 2.04 |
| dpt_hybrid_bottom_s3 | 1% | 100% | 52% | yes | 2.07 |
| dpt_hybrid_bottom_s4 | 1% | 100% | 53% | yes | 2.48 |
| dpt_hybrid_all_s0 | 93% | 92% | 93% | yes | 2.87 |
| dpt_hybrid_all_s1 | 92% | 91% | 91% | yes | 2.80 |
| dpt_hybrid_all_s2 | 92% | 93% | 91% | yes | 2.97 |
| dpt_hybrid_all_s3 | 92% | 91% | 89% | yes | 2.49 |
| dpt_hybrid_all_s4 | 94% | 91% | 93% | yes | 2.51 |

## render_mars2 (PRIMARY decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| dpt_hybrid_released | 99 / 14 | 6.1e-17 | 5 / 1 | +0.28 [+0.12, +0.44] | up | 62% / 33% | +6 deg (10 pts) |
| dpt_hybrid_top_s0 | 295 / 0 | 3.1e-89 | 6 / 0 | +0.98 [+0.96, +1.00] | up | 100% / 2% | +2 deg (60 pts) |
| dpt_hybrid_top_s1 | 294 / 0 | 6.3e-89 | 6 / 0 | +0.98 [+0.94, +1.00] | up | 100% / 2% | +2 deg (60 pts) |
| dpt_hybrid_top_s2 | 295 / 0 | 3.1e-89 | 6 / 0 | +0.98 [+0.95, +1.00] | up | 100% / 2% | +4 deg (60 pts) |
| dpt_hybrid_top_s3 | 294 / 0 | 6.3e-89 | 6 / 0 | +0.98 [+0.95, +1.00] | up | 100% / 2% | +2 deg (60 pts) |
| dpt_hybrid_top_s4 | 288 / 0 | 4.0e-87 | 6 / 0 | +0.96 [+0.90, +1.00] | up | 99% / 3% | +3 deg (59 pts) |
| dpt_hybrid_bottom_s0 | 0 / 296 | 1.6e-89 | 0 / 6 | -0.99 [-1.00, -0.96] | down | 0% / 99% | -175 deg (61 pts) |
| dpt_hybrid_bottom_s1 | 0 / 292 | 2.5e-88 | 0 / 6 | -0.97 [-1.00, -0.94] | down | 1% / 98% | -176 deg (61 pts) |
| dpt_hybrid_bottom_s2 | 0 / 294 | 6.3e-89 | 0 / 6 | -0.98 [-1.00, -0.94] | down | 0% / 98% | -176 deg (61 pts) |
| dpt_hybrid_bottom_s3 | 0 / 295 | 3.1e-89 | 0 / 6 | -0.98 [-1.00, -0.96] | down | 1% / 99% | -176 deg (61 pts) |
| dpt_hybrid_bottom_s4 | 0 / 296 | 1.6e-89 | 0 / 6 | -0.99 [-1.00, -0.97] | down | 1% / 99% | -176 deg (61 pts) |
| dpt_hybrid_all_s0 | 73 / 26 | 2.5e-06 | 4 / 0 | +0.16 [+0.01, +0.31] | up | 71% / 55% | +5 deg (4 pts) |
| dpt_hybrid_all_s1 | 56 / 25 | 7.5e-04 | 4 / 0 | +0.10 [+0.01, +0.21] | up | 70% / 60% | -20 deg (5 pts) |
| dpt_hybrid_all_s2 | 74 / 24 | 4.2e-07 | 5 / 1 | +0.17 [+0.01, +0.29] | up | 73% / 57% | +4 deg (7 pts) |
| dpt_hybrid_all_s3 | 70 / 22 | 5.3e-07 | 6 / 0 | +0.16 [+0.06, +0.27] | up | 71% / 55% | -19 deg (7 pts) |
| dpt_hybrid_all_s4 | 72 / 15 | 4.3e-10 | 6 / 0 | +0.19 [+0.08, +0.31] | up | 72% / 53% | +10 deg (9 pts) |

- **H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)**
- **H4b NO CLAIM (All near zero 0/5)**

## image_mars2 (separate decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| dpt_hybrid_released | 139 / 15 | 2.4e-26 | 6 / 0 | +0.41 [+0.31, +0.53] | up | 76% / 35% | -1 deg (22 pts) |
| dpt_hybrid_top_s0 | 262 / 14 | 2.1e-60 | 6 / 0 | +0.83 [+0.68, +0.95] | up | 91% / 8% | -0 deg (49 pts) |
| dpt_hybrid_top_s1 | 268 / 16 | 3.8e-60 | 6 / 0 | +0.84 [+0.73, +0.94] | up | 92% / 8% | +1 deg (51 pts) |
| dpt_hybrid_top_s2 | 266 / 12 | 1.5e-63 | 6 / 0 | +0.85 [+0.73, +0.95] | up | 92% / 8% | -0 deg (50 pts) |
| dpt_hybrid_top_s3 | 266 / 11 | 1.3e-64 | 6 / 0 | +0.85 [+0.73, +0.95] | up | 92% / 7% | -0 deg (49 pts) |
| dpt_hybrid_top_s4 | 267 / 16 | 7.2e-60 | 6 / 0 | +0.84 [+0.71, +0.94] | up | 93% / 9% | +1 deg (50 pts) |
| dpt_hybrid_bottom_s0 | 14 / 269 | 2.4e-62 | 0 / 6 | -0.85 [-0.94, -0.74] | down | 9% / 94% | -179 deg (50 pts) |
| dpt_hybrid_bottom_s1 | 13 / 267 | 8.5e-63 | 0 / 6 | -0.85 [-0.96, -0.71] | down | 8% / 92% | -179 deg (49 pts) |
| dpt_hybrid_bottom_s2 | 15 / 267 | 8.1e-61 | 0 / 6 | -0.84 [-0.96, -0.70] | down | 8% / 92% | -178 deg (50 pts) |
| dpt_hybrid_bottom_s3 | 17 / 266 | 1.1e-58 | 0 / 6 | -0.83 [-0.94, -0.70] | down | 9% / 92% | -179 deg (49 pts) |
| dpt_hybrid_bottom_s4 | 14 / 268 | 4.5e-62 | 0 / 6 | -0.85 [-0.94, -0.73] | down | 9% / 93% | -178 deg (49 pts) |
| dpt_hybrid_all_s0 | 43 / 36 | 5.0e-01 | 4 / 2 | +0.02 [-0.15, +0.19] | — | 67% / 65% | -37 deg (2 pts) |
| dpt_hybrid_all_s1 | 33 / 23 | 2.3e-01 | 3 / 3 | +0.03 [-0.07, +0.15] | near zero | 66% / 63% | -63 deg (3 pts) |
| dpt_hybrid_all_s2 | 48 / 20 | 9.1e-04 | 5 / 1 | +0.09 [-0.05, +0.23] | up | 73% / 63% | -1 deg (5 pts) |
| dpt_hybrid_all_s3 | 47 / 23 | 5.6e-03 | 4 / 2 | +0.08 [-0.06, +0.25] | up | 70% / 62% | -14 deg (5 pts) |
| dpt_hybrid_all_s4 | 41 / 18 | 3.8e-03 | 4 / 1 | +0.08 [-0.05, +0.20] | up | 67% / 60% | -12 deg (4 pts) |

- **H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)**
- **H4b NO CLAIM (All near zero 1/5)**

## render_moon (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| dpt_hybrid_released | 112 / 9 | 9.2e-24 | 6 / 0 | +0.38 [+0.24, +0.50] | up | 68% / 30% | -10 deg (13 pts) |
| dpt_hybrid_top_s0 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +1 deg (61 pts) |
| dpt_hybrid_top_s1 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +0 deg (62 pts) |
| dpt_hybrid_top_s2 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +1 deg (62 pts) |
| dpt_hybrid_top_s3 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +0 deg (61 pts) |
| dpt_hybrid_top_s4 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +2 deg (61 pts) |
| dpt_hybrid_bottom_s0 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | -177 deg (62 pts) |
| dpt_hybrid_bottom_s1 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | -177 deg (62 pts) |
| dpt_hybrid_bottom_s2 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | -177 deg (62 pts) |
| dpt_hybrid_bottom_s3 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | -178 deg (62 pts) |
| dpt_hybrid_bottom_s4 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | -177 deg (62 pts) |
| dpt_hybrid_all_s0 | 30 / 40 | 2.8e-01 | 3 / 3 | -0.04 [-0.13, +0.07] | near zero | 36% / 40% | +176 deg (5 pts) |
| dpt_hybrid_all_s1 | 28 / 42 | 1.2e-01 | 2 / 3 | -0.05 [-0.17, +0.06] | — | 37% / 42% | -142 deg (3 pts) |
| dpt_hybrid_all_s2 | 32 / 27 | 6.0e-01 | 4 / 2 | +0.02 [-0.05, +0.09] | near zero | 39% / 37% | +13 deg (3 pts) |
| dpt_hybrid_all_s3 | 50 / 25 | 5.2e-03 | 5 / 1 | +0.09 [-0.01, +0.19] | up | 43% / 34% | -9 deg (4 pts) |
| dpt_hybrid_all_s4 | 30 / 25 | 5.9e-01 | 3 / 3 | +0.02 [-0.07, +0.11] | near zero | 40% / 38% | -48 deg (2 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b NO CLAIM (All near zero 3/5)

## image_moon (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| dpt_hybrid_released | 88 / 37 | 5.8e-06 | 5 / 1 | +0.19 [+0.06, +0.31] | up | 58% / 40% | -1 deg (9 pts) |
| dpt_hybrid_top_s0 | 237 / 16 | 1.2e-51 | 6 / 0 | +0.81 [+0.71, +0.89] | up | 89% / 8% | -1 deg (48 pts) |
| dpt_hybrid_top_s1 | 234 / 15 | 1.0e-51 | 6 / 0 | +0.80 [+0.69, +0.90] | up | 90% / 10% | -1 deg (48 pts) |
| dpt_hybrid_top_s2 | 238 / 11 | 1.1e-56 | 6 / 0 | +0.83 [+0.73, +0.92] | up | 90% / 7% | -2 deg (49 pts) |
| dpt_hybrid_top_s3 | 235 / 15 | 5.5e-52 | 6 / 0 | +0.81 [+0.69, +0.90] | up | 89% / 8% | -1 deg (47 pts) |
| dpt_hybrid_top_s4 | 234 / 14 | 1.2e-52 | 6 / 0 | +0.81 [+0.71, +0.89] | up | 89% / 8% | -1 deg (48 pts) |
| dpt_hybrid_bottom_s0 | 15 / 236 | 2.9e-52 | 0 / 6 | -0.81 [-0.91, -0.69] | down | 9% / 90% | -180 deg (50 pts) |
| dpt_hybrid_bottom_s1 | 16 / 237 | 1.2e-51 | 0 / 6 | -0.81 [-0.92, -0.70] | down | 9% / 90% | +180 deg (49 pts) |
| dpt_hybrid_bottom_s2 | 12 / 237 | 2.1e-55 | 0 / 6 | -0.82 [-0.92, -0.71] | down | 7% / 90% | +179 deg (50 pts) |
| dpt_hybrid_bottom_s3 | 12 / 238 | 1.1e-55 | 0 / 6 | -0.83 [-0.91, -0.73] | down | 8% / 90% | +179 deg (50 pts) |
| dpt_hybrid_bottom_s4 | 14 / 236 | 3.5e-53 | 0 / 6 | -0.81 [-0.91, -0.71] | down | 8% / 89% | +179 deg (49 pts) |
| dpt_hybrid_all_s0 | 11 / 68 | 3.5e-11 | 0 / 6 | -0.21 [-0.31, -0.11] | down | 34% / 55% | -176 deg (9 pts) |
| dpt_hybrid_all_s1 | 14 / 53 | 1.8e-06 | 1 / 4 | -0.14 [-0.25, -0.02] | down | 36% / 51% | -175 deg (7 pts) |
| dpt_hybrid_all_s2 | 23 / 32 | 2.8e-01 | 3 / 3 | -0.03 [-0.12, +0.05] | near zero | 40% / 44% | +32 deg (2 pts) |
| dpt_hybrid_all_s3 | 19 / 41 | 6.2e-03 | 3 / 3 | -0.08 [-0.22, +0.05] | — | 42% / 50% | +141 deg (2 pts) |
| dpt_hybrid_all_s4 | 14 / 40 | 5.4e-04 | 2 / 4 | -0.10 [-0.20, +0.01] | down | 40% / 49% | +164 deg (3 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b NO CLAIM (All near zero 1/5)

## render_earth (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| dpt_hybrid_released | 142 / 5 | 6.2e-36 | 6 / 0 | +0.46 [+0.36, +0.55] | up | 79% / 34% | +3 deg (19 pts) |
| dpt_hybrid_top_s0 | 294 / 0 | 6.3e-89 | 6 / 0 | +0.98 [+0.93, +1.00] | up | 100% / 2% | -1 deg (58 pts) |
| dpt_hybrid_top_s1 | 293 / 0 | 1.3e-88 | 6 / 0 | +0.98 [+0.92, +1.00] | up | 99% / 2% | -0 deg (59 pts) |
| dpt_hybrid_top_s2 | 294 / 0 | 6.3e-89 | 6 / 0 | +0.98 [+0.94, +1.00] | up | 99% / 1% | -0 deg (59 pts) |
| dpt_hybrid_top_s3 | 296 / 0 | 1.6e-89 | 6 / 0 | +0.99 [+0.95, +1.00] | up | 100% / 1% | -1 deg (58 pts) |
| dpt_hybrid_top_s4 | 295 / 0 | 3.1e-89 | 6 / 0 | +0.98 [+0.94, +1.00] | up | 100% / 1% | +0 deg (59 pts) |
| dpt_hybrid_bottom_s0 | 0 / 281 | 5.1e-85 | 0 / 6 | -0.94 [-1.00, -0.83] | down | 6% / 99% | -180 deg (57 pts) |
| dpt_hybrid_bottom_s1 | 0 / 278 | 4.1e-84 | 0 / 6 | -0.93 [-1.00, -0.81] | down | 7% / 99% | -180 deg (57 pts) |
| dpt_hybrid_bottom_s2 | 0 / 275 | 3.3e-83 | 0 / 6 | -0.92 [-1.00, -0.78] | down | 8% / 99% | -180 deg (57 pts) |
| dpt_hybrid_bottom_s3 | 1 / 282 | 3.7e-83 | 0 / 6 | -0.94 [-1.00, -0.85] | down | 6% / 100% | +180 deg (58 pts) |
| dpt_hybrid_bottom_s4 | 0 / 281 | 5.1e-85 | 0 / 6 | -0.94 [-1.00, -0.83] | down | 6% / 100% | +180 deg (57 pts) |
| dpt_hybrid_all_s0 | 16 / 11 | 4.4e-01 | 4 / 2 | +0.02 [-0.03, +0.06] | near zero | 94% / 92% | +40 deg (1 pts) |
| dpt_hybrid_all_s1 | 20 / 4 | 1.5e-03 | 4 / 1 | +0.05 [+0.01, +0.11] | up, near zero | 97% / 91% | +21 deg (2 pts) |
| dpt_hybrid_all_s2 | 17 / 6 | 3.5e-02 | 4 / 0 | +0.04 [-0.00, +0.09] | near zero | 95% / 92% | +20 deg (3 pts) |
| dpt_hybrid_all_s3 | 8 / 14 | 2.9e-01 | 1 / 4 | -0.02 [-0.06, +0.01] | near zero | 94% / 96% | -141 deg (1 pts) |
| dpt_hybrid_all_s4 | 12 / 10 | 8.3e-01 | 2 / 3 | +0.01 [-0.03, +0.05] | near zero | 94% / 93% | -15 deg (1 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b HOLDS: varied light removes the prior (All near zero 5/5)

## image_earth (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| dpt_hybrid_released | 86 / 34 | 2.3e-06 | 6 / 0 | +0.17 [+0.08, +0.26] | up | 72% / 55% | +3 deg (9 pts) |
| dpt_hybrid_top_s0 | 210 / 10 | 7.4e-50 | 6 / 0 | +0.67 [+0.45, +0.83] | up | 91% / 25% | -6 deg (36 pts) |
| dpt_hybrid_top_s1 | 216 / 7 | 7.6e-55 | 6 / 0 | +0.70 [+0.51, +0.85] | up | 93% / 23% | -3 deg (38 pts) |
| dpt_hybrid_top_s2 | 213 / 9 | 9.5e-52 | 6 / 0 | +0.68 [+0.45, +0.85] | up | 92% / 24% | -5 deg (37 pts) |
| dpt_hybrid_top_s3 | 201 / 11 | 2.4e-46 | 6 / 0 | +0.63 [+0.40, +0.81] | up | 91% / 28% | -4 deg (34 pts) |
| dpt_hybrid_top_s4 | 206 / 11 | 9.8e-48 | 6 / 0 | +0.65 [+0.42, +0.83] | up | 90% / 25% | -4 deg (36 pts) |
| dpt_hybrid_bottom_s0 | 11 / 215 | 3.0e-50 | 0 / 6 | -0.68 [-0.82, -0.52] | down | 26% / 94% | +176 deg (38 pts) |
| dpt_hybrid_bottom_s1 | 10 / 222 | 3.1e-53 | 0 / 6 | -0.71 [-0.85, -0.54] | down | 23% / 93% | +176 deg (38 pts) |
| dpt_hybrid_bottom_s2 | 16 / 226 | 1.2e-48 | 0 / 6 | -0.70 [-0.84, -0.53] | down | 23% / 93% | +174 deg (38 pts) |
| dpt_hybrid_bottom_s3 | 13 / 219 | 2.0e-49 | 0 / 6 | -0.69 [-0.81, -0.53] | down | 23% / 91% | +173 deg (38 pts) |
| dpt_hybrid_bottom_s4 | 9 / 232 | 3.8e-57 | 0 / 6 | -0.74 [-0.87, -0.60] | down | 20% / 94% | +173 deg (42 pts) |
| dpt_hybrid_all_s0 | 23 / 14 | 1.9e-01 | 4 / 2 | +0.03 [-0.03, +0.08] | near zero | 85% / 82% | +7 deg (2 pts) |
| dpt_hybrid_all_s1 | 21 / 18 | 7.5e-01 | 3 / 2 | +0.01 [-0.07, +0.09] | near zero | 84% / 83% | +10 deg (1 pts) |
| dpt_hybrid_all_s2 | 24 / 16 | 2.7e-01 | 4 / 1 | +0.03 [-0.02, +0.08] | near zero | 88% / 85% | -37 deg (2 pts) |
| dpt_hybrid_all_s3 | 29 / 18 | 1.4e-01 | 4 / 1 | +0.04 [-0.02, +0.10] | near zero | 85% / 81% | -5 deg (1 pts) |
| dpt_hybrid_all_s4 | 26 / 19 | 3.7e-01 | 3 / 1 | +0.02 [-0.04, +0.09] | near zero | 85% / 82% | +11 deg (2 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b HOLDS: varied light removes the prior (All near zero 5/5)

