# Study 4 (training light), part da2s: pre-specified analysis

## Entry condition (section 8)

| network | accuracy, light from top range | bottom range | all | own light >= 80% | output SD / released |
|---|---|---|---|---|---|
| da2s_released | 75% | 41% | 57% | — | 1.00 |
| da2s_top_s0 | 100% | 0% | 52% | yes | 3.87 |
| da2s_top_s1 | 100% | 0% | 54% | yes | 4.16 |
| da2s_top_s2 | 100% | 0% | 52% | yes | 3.95 |
| da2s_top_s3 | 100% | 1% | 54% | yes | 3.95 |
| da2s_top_s4 | 100% | 1% | 54% | yes | 4.04 |
| da2s_bottom_s0 | 0% | 100% | 55% | yes | 3.65 |
| da2s_bottom_s1 | 1% | 100% | 55% | yes | 3.35 |
| da2s_bottom_s2 | 0% | 100% | 55% | yes | 3.63 |
| da2s_bottom_s3 | 0% | 100% | 55% | yes | 3.51 |
| da2s_bottom_s4 | 0% | 100% | 55% | yes | 3.46 |
| da2s_all_s0 | 98% | 98% | 97% | yes | 4.76 |
| da2s_all_s1 | 99% | 98% | 97% | yes | 3.83 |
| da2s_all_s2 | 98% | 97% | 96% | yes | 4.49 |
| da2s_all_s3 | 98% | 98% | 97% | yes | 4.44 |
| da2s_all_s4 | 98% | 98% | 97% | yes | 4.11 |

## render_mars2 (PRIMARY decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| da2s_released | 139 / 5 | 4.5e-35 | 6 / 0 | +0.45 [+0.29, +0.56] | up | 75% / 31% | +11 deg (37 pts) |
| da2s_top_s0 | 300 / 0 | 9.8e-91 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +1 deg (62 pts) |
| da2s_top_s1 | 300 / 0 | 9.8e-91 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -5 deg (62 pts) |
| da2s_top_s2 | 299 / 0 | 2.0e-90 | 6 / 0 | +1.00 [+0.98, +1.00] | up | 100% / 0% | -6 deg (62 pts) |
| da2s_top_s3 | 299 / 0 | 2.0e-90 | 6 / 0 | +1.00 [+0.98, +1.00] | up | 100% / 0% | +1 deg (61 pts) |
| da2s_top_s4 | 300 / 0 | 9.8e-91 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +1 deg (62 pts) |
| da2s_bottom_s0 | 0 / 296 | 1.6e-89 | 0 / 6 | -0.99 [-1.00, -0.97] | down | 0% / 99% | +173 deg (62 pts) |
| da2s_bottom_s1 | 0 / 298 | 3.9e-90 | 0 / 6 | -0.99 [-1.00, -0.97] | down | 0% / 99% | +174 deg (62 pts) |
| da2s_bottom_s2 | 0 / 298 | 3.9e-90 | 0 / 6 | -0.99 [-1.00, -0.97] | down | 0% / 99% | -178 deg (62 pts) |
| da2s_bottom_s3 | 0 / 299 | 2.0e-90 | 0 / 6 | -1.00 [-1.00, -0.99] | down | 0% / 100% | +174 deg (62 pts) |
| da2s_bottom_s4 | 0 / 299 | 2.0e-90 | 0 / 6 | -1.00 [-1.00, -0.99] | down | 0% / 100% | +173 deg (61 pts) |
| da2s_all_s0 | 14 / 95 | 5.8e-16 | 0 / 6 | -0.27 [-0.37, -0.17] | down | 42% / 69% | +159 deg (6 pts) |
| da2s_all_s1 | 30 / 68 | 1.6e-04 | 1 / 5 | -0.13 [-0.28, +0.08] | down | 50% / 63% | -171 deg (7 pts) |
| da2s_all_s2 | 85 / 16 | 1.5e-12 | 6 / 0 | +0.23 [+0.10, +0.38] | up | 75% / 52% | -25 deg (25 pts) |
| da2s_all_s3 | 28 / 87 | 3.2e-08 | 2 / 4 | -0.20 [-0.37, -0.00] | down | 49% / 68% | -57 deg (6 pts) |
| da2s_all_s4 | 39 / 66 | 1.1e-02 | 2 / 4 | -0.09 [-0.24, +0.07] | — | 55% / 64% | +34 deg (14 pts) |

- **H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)**
- **H4b NO CLAIM (All near zero 0/5)**

## image_mars2 (separate decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| da2s_released | 176 / 4 | 5.6e-47 | 6 / 0 | +0.57 [+0.41, +0.71] | up | 77% / 19% | +3 deg (29 pts) |
| da2s_top_s0 | 265 / 20 | 9.0e-56 | 6 / 0 | +0.82 [+0.59, +0.97] | up | 92% / 11% | -2 deg (50 pts) |
| da2s_top_s1 | 263 / 19 | 4.4e-56 | 6 / 0 | +0.81 [+0.61, +0.96] | up | 92% / 11% | -4 deg (50 pts) |
| da2s_top_s2 | 259 / 18 | 7.2e-56 | 6 / 0 | +0.80 [+0.54, +0.98] | up | 93% / 13% | +1 deg (49 pts) |
| da2s_top_s3 | 264 / 13 | 5.9e-62 | 6 / 0 | +0.84 [+0.63, +0.96] | up | 95% / 11% | -0 deg (49 pts) |
| da2s_top_s4 | 269 / 14 | 2.4e-62 | 6 / 0 | +0.85 [+0.66, +0.98] | up | 93% / 8% | +4 deg (51 pts) |
| da2s_bottom_s0 | 17 / 263 | 7.5e-58 | 0 / 6 | -0.82 [-0.96, -0.63] | down | 11% / 93% | +178 deg (48 pts) |
| da2s_bottom_s1 | 23 / 262 | 1.6e-52 | 0 / 6 | -0.80 [-0.96, -0.56] | down | 11% / 90% | +178 deg (45 pts) |
| da2s_bottom_s2 | 25 / 256 | 2.0e-49 | 0 / 6 | -0.77 [-0.96, -0.48] | down | 13% / 90% | -180 deg (46 pts) |
| da2s_bottom_s3 | 20 / 258 | 6.9e-54 | 0 / 6 | -0.79 [-0.96, -0.54] | down | 12% / 92% | +176 deg (47 pts) |
| da2s_bottom_s4 | 15 / 261 | 3.7e-59 | 0 / 6 | -0.82 [-0.96, -0.61] | down | 11% / 93% | +180 deg (47 pts) |
| da2s_all_s0 | 13 / 63 | 5.0e-09 | 0 / 6 | -0.17 [-0.26, -0.08] | down | 61% / 78% | -160 deg (7 pts) |
| da2s_all_s1 | 15 / 33 | 1.3e-02 | 1 / 5 | -0.06 [-0.13, +0.02] | near zero | 72% / 78% | +123 deg (1 pts) |
| da2s_all_s2 | 19 / 22 | 7.6e-01 | 3 / 3 | -0.01 [-0.09, +0.07] | near zero | 76% / 77% | +49 deg (2 pts) |
| da2s_all_s3 | 15 / 32 | 1.9e-02 | 3 / 3 | -0.06 [-0.14, +0.03] | near zero | 71% / 77% | -168 deg (4 pts) |
| da2s_all_s4 | 20 / 38 | 2.5e-02 | 1 / 4 | -0.06 [-0.15, +0.02] | near zero | 70% / 76% | -152 deg (2 pts) |

- **H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)**
- **H4b HOLDS: varied light removes the prior (All near zero 4/5)**

## render_moon (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| da2s_released | 167 / 6 | 5.9e-42 | 6 / 0 | +0.59 [+0.47, +0.70] | up | 75% / 16% | -2 deg (38 pts) |
| da2s_top_s0 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -3 deg (62 pts) |
| da2s_top_s1 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -4 deg (62 pts) |
| da2s_top_s2 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -3 deg (62 pts) |
| da2s_top_s3 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | -1 deg (62 pts) |
| da2s_top_s4 | 273 / 0 | 1.3e-82 | 6 / 0 | +1.00 [+1.00, +1.00] | up | 100% / 0% | +1 deg (62 pts) |
| da2s_bottom_s0 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +174 deg (62 pts) |
| da2s_bottom_s1 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +175 deg (62 pts) |
| da2s_bottom_s2 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +177 deg (62 pts) |
| da2s_bottom_s3 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +174 deg (62 pts) |
| da2s_bottom_s4 | 0 / 273 | 1.3e-82 | 0 / 6 | -1.00 [-1.00, -1.00] | down | 0% / 100% | +176 deg (62 pts) |
| da2s_all_s0 | 6 / 33 | 1.4e-05 | 1 / 5 | -0.10 [-0.19, -0.02] | down | 10% / 19% | -145 deg (4 pts) |
| da2s_all_s1 | 10 / 8 | 8.1e-01 | 3 / 1 | +0.01 [-0.04, +0.05] | near zero | 12% / 12% | +115 deg (2 pts) |
| da2s_all_s2 | 28 / 2 | 8.7e-07 | 5 / 1 | +0.10 [+0.03, +0.20] | up | 18% / 9% | -17 deg (8 pts) |
| da2s_all_s3 | 4 / 17 | 7.2e-03 | 2 / 4 | -0.05 [-0.13, +0.01] | down, near zero | 10% / 14% | +117 deg (2 pts) |
| da2s_all_s4 | 14 / 11 | 6.9e-01 | 3 / 2 | +0.01 [-0.05, +0.08] | near zero | 14% / 12% | +36 deg (4 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b NO CLAIM (All near zero 3/5)

## image_moon (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| da2s_released | 128 / 8 | 5.8e-29 | 6 / 0 | +0.44 [+0.32, +0.55] | up | 65% / 21% | +4 deg (21 pts) |
| da2s_top_s0 | 253 / 11 | 6.2e-61 | 6 / 0 | +0.89 [+0.79, +0.97] | up | 95% / 6% | -4 deg (52 pts) |
| da2s_top_s1 | 251 / 10 | 1.9e-61 | 6 / 0 | +0.88 [+0.78, +0.97] | up | 94% / 6% | -6 deg (52 pts) |
| da2s_top_s2 | 254 / 11 | 3.2e-61 | 6 / 0 | +0.89 [+0.79, +0.97] | up | 95% / 6% | -6 deg (53 pts) |
| da2s_top_s3 | 257 / 9 | 2.8e-64 | 6 / 0 | +0.91 [+0.81, +0.99] | up | 96% / 5% | -4 deg (53 pts) |
| da2s_top_s4 | 250 / 11 | 4.4e-60 | 6 / 0 | +0.88 [+0.77, +0.96] | up | 94% / 7% | -0 deg (52 pts) |
| da2s_bottom_s0 | 18 / 248 | 7.0e-53 | 0 / 6 | -0.84 [-0.94, -0.73] | down | 8% / 92% | +175 deg (51 pts) |
| da2s_bottom_s1 | 19 / 247 | 9.2e-52 | 0 / 6 | -0.84 [-0.94, -0.72] | down | 8% / 92% | +175 deg (50 pts) |
| da2s_bottom_s2 | 16 / 251 | 1.8e-55 | 0 / 6 | -0.86 [-0.96, -0.75] | down | 7% / 93% | +178 deg (51 pts) |
| da2s_bottom_s3 | 15 / 248 | 1.5e-55 | 0 / 6 | -0.85 [-0.95, -0.75] | down | 8% / 93% | +175 deg (51 pts) |
| da2s_bottom_s4 | 17 / 246 | 3.3e-53 | 0 / 6 | -0.84 [-0.94, -0.71] | down | 7% / 91% | +176 deg (50 pts) |
| da2s_all_s0 | 6 / 57 | 1.6e-11 | 0 / 6 | -0.19 [-0.32, -0.08] | down | 16% / 34% | -155 deg (8 pts) |
| da2s_all_s1 | 13 / 27 | 3.8e-02 | 2 / 4 | -0.05 [-0.14, +0.03] | near zero | 19% / 25% | +149 deg (2 pts) |
| da2s_all_s2 | 12 / 18 | 3.6e-01 | 3 / 2 | -0.02 [-0.09, +0.03] | near zero | 19% / 22% | +30 deg (0 pts) |
| da2s_all_s3 | 11 / 57 | 1.3e-08 | 0 / 6 | -0.17 [-0.29, -0.08] | down | 17% / 34% | +169 deg (7 pts) |
| da2s_all_s4 | 11 / 23 | 5.8e-02 | 1 / 4 | -0.04 [-0.11, +0.01] | near zero | 17% / 22% | -159 deg (2 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b NO CLAIM (All near zero 3/5)

## render_earth (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| da2s_released | 108 / 4 | 2.5e-27 | 6 / 0 | +0.35 [+0.15, +0.55] | up | 92% / 58% | +10 deg (20 pts) |
| da2s_top_s0 | 289 / 0 | 2.0e-87 | 6 / 0 | +0.96 [+0.91, +1.00] | up | 100% / 4% | -1 deg (57 pts) |
| da2s_top_s1 | 290 / 0 | 1.0e-87 | 6 / 0 | +0.97 [+0.90, +1.00] | up | 100% / 3% | -1 deg (54 pts) |
| da2s_top_s2 | 292 / 0 | 2.5e-88 | 6 / 0 | +0.97 [+0.93, +1.00] | up | 100% / 3% | -3 deg (56 pts) |
| da2s_top_s3 | 287 / 0 | 8.0e-87 | 6 / 0 | +0.96 [+0.89, +1.00] | up | 100% / 4% | +0 deg (52 pts) |
| da2s_top_s4 | 298 / 0 | 3.9e-90 | 6 / 0 | +0.99 [+0.97, +1.00] | up | 100% / 1% | +1 deg (57 pts) |
| da2s_bottom_s0 | 0 / 283 | 1.3e-85 | 0 / 6 | -0.94 [-1.00, -0.84] | down | 6% / 100% | +179 deg (55 pts) |
| da2s_bottom_s1 | 0 / 286 | 1.6e-86 | 0 / 6 | -0.95 [-1.00, -0.86] | down | 5% / 100% | -180 deg (55 pts) |
| da2s_bottom_s2 | 0 / 287 | 8.0e-87 | 0 / 6 | -0.96 [-1.00, -0.88] | down | 4% / 100% | -178 deg (57 pts) |
| da2s_bottom_s3 | 0 / 281 | 5.1e-85 | 0 / 6 | -0.94 [-1.00, -0.83] | down | 6% / 100% | +178 deg (54 pts) |
| da2s_bottom_s4 | 0 / 287 | 8.0e-87 | 0 / 6 | -0.96 [-1.00, -0.88] | down | 4% / 100% | +178 deg (54 pts) |
| da2s_all_s0 | 2 / 2 | 1.0e+00 | 1 / 1 | +0.00 [-0.02, +0.02] | near zero | 99% / 99% | +92 deg (0 pts) |
| da2s_all_s1 | 1 / 4 | 3.8e-01 | 0 / 2 | -0.01 [-0.03, +0.01] | near zero | 99% / 100% | +111 deg (1 pts) |
| da2s_all_s2 | 2 / 2 | 1.0e+00 | 1 / 1 | +0.00 [-0.02, +0.02] | near zero | 99% / 99% | -57 deg (0 pts) |
| da2s_all_s3 | 1 / 2 | 1.0e+00 | 1 / 2 | -0.00 [-0.02, +0.01] | near zero | 99% / 99% | -175 deg (0 pts) |
| da2s_all_s4 | 1 / 1 | 1.0e+00 | 1 / 1 | +0.00 [-0.01, +0.01] | near zero | 100% / 100% | +93 deg (1 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b HOLDS: varied light removes the prior (All near zero 5/5)

## image_earth (secondary, no decision)

| network | b / c | p | sites up / down | net [95% CI] | verdict | accuracy light top / bottom | tuning peak (amp.) |
|---|---|---|---|---|---|---|---|
| da2s_released | 86 / 8 | 1.2e-17 | 6 / 0 | +0.26 [+0.11, +0.44] | up | 93% / 67% | -1 deg (13 pts) |
| da2s_top_s0 | 245 / 10 | 9.6e-60 | 6 / 0 | +0.78 [+0.62, +0.91] | up | 96% / 17% | -7 deg (46 pts) |
| da2s_top_s1 | 245 / 8 | 5.3e-62 | 6 / 0 | +0.79 [+0.65, +0.90] | up | 96% / 17% | -7 deg (45 pts) |
| da2s_top_s2 | 248 / 10 | 1.4e-60 | 6 / 0 | +0.79 [+0.62, +0.93] | up | 96% / 17% | -3 deg (46 pts) |
| da2s_top_s3 | 255 / 7 | 4.3e-66 | 6 / 0 | +0.83 [+0.67, +0.94] | up | 97% / 15% | -1 deg (46 pts) |
| da2s_top_s4 | 252 / 11 | 1.2e-60 | 6 / 0 | +0.80 [+0.64, +0.93] | up | 96% / 16% | +5 deg (47 pts) |
| da2s_bottom_s0 | 20 / 249 | 1.8e-51 | 0 / 6 | -0.76 [-0.91, -0.58] | down | 17% / 93% | +166 deg (42 pts) |
| da2s_bottom_s1 | 21 / 248 | 2.1e-50 | 0 / 6 | -0.76 [-0.88, -0.60] | down | 16% / 92% | +174 deg (37 pts) |
| da2s_bottom_s2 | 17 / 233 | 1.1e-49 | 0 / 6 | -0.72 [-0.88, -0.51] | down | 20% / 92% | -179 deg (38 pts) |
| da2s_bottom_s3 | 21 / 238 | 9.6e-48 | 0 / 6 | -0.72 [-0.88, -0.54] | down | 19% / 92% | +168 deg (38 pts) |
| da2s_bottom_s4 | 19 / 245 | 3.2e-51 | 0 / 6 | -0.75 [-0.89, -0.57] | down | 17% / 93% | +177 deg (38 pts) |
| da2s_all_s0 | 11 / 28 | 9.5e-03 | 3 / 2 | -0.06 [-0.16, +0.02] | — | 88% / 93% | +118 deg (3 pts) |
| da2s_all_s1 | 23 / 26 | 7.8e-01 | 2 / 3 | -0.01 [-0.07, +0.04] | near zero | 83% / 84% | -72 deg (1 pts) |
| da2s_all_s2 | 58 / 6 | 9.0e-12 | 6 / 0 | +0.17 [+0.08, +0.27] | up | 94% / 77% | +1 deg (9 pts) |
| da2s_all_s3 | 15 / 24 | 2.0e-01 | 1 / 4 | -0.03 [-0.10, +0.03] | near zero | 87% / 90% | -88 deg (1 pts) |
| da2s_all_s4 | 34 / 10 | 3.9e-04 | 5 / 0 | +0.08 [+0.02, +0.16] | up | 90% / 82% | +17 deg (6 pts) |

- H4a HOLDS: the training light sets the direction (Top up 5/5, Bottom down 5/5, Bottom still up 0/5)
- H4b NO CLAIM (All near zero 2/5)

