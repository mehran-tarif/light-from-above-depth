# Study 2, exploratory: more vs less tall cover

Tall cover = DSM - swissALTI3D DTM > 3 m. Share per tile over the central 256 x 256 px. Median share 0.24; more cover: 150 tiles (mean share 0.59), less cover: 150 tiles (mean share 0.03). Min DTM coverage 1.000.

Share by block: e1 0.43, e2 0.38, e3 0.63, e4 0.02, e5 0.04, e6 0.36

## Input: rgb

| model | less cover b/c (p) | net | more cover b/c (p) | net | higher in |
|---|---|---|---|---|---|
| DA2-S | 73/5 (1.5e-16) | +0.453 | 13/3 (2.1e-02) | +0.067 | less |
| DA2-B | 19/3 (8.6e-04) | +0.107 | 2/2 (1.0e+00) | +0.000 | less |
| DA2-L | 15/1 (5.2e-04) | +0.093 | 1/1 (1.0e+00) | +0.000 | less |
| DA3-S | 50/16 (3.3e-05) | +0.227 | 69/8 (3.1e-13) | +0.407 | more |
| DA3-B | 53/18 (3.9e-05) | +0.233 | 63/14 (1.4e-08) | +0.327 | more |
| DA3-L | 45/13 (3.0e-05) | +0.213 | 44/10 (3.4e-06) | +0.227 | more |
| MoGe-2 | 14/4 (3.1e-02) | +0.067 | 2/1 (1.0e+00) | +0.007 | less |
| MoGe-3 L | 9/3 (1.5e-01) | +0.040 | 3/0 (2.5e-01) | +0.020 | less |
| MoGe-3 g | 9/3 (1.5e-01) | +0.040 | 0/1 (1.0e+00) | -0.007 | less |
| DPT-Hybrid | 49/12 (2.0e-06) | +0.247 | 37/22 (6.7e-02) | +0.100 | less |
| DPT-Large | 66/13 (1.1e-09) | +0.353 | 30/15 (3.6e-02) | +0.100 | less |
| Depth Pro | 18/9 (1.2e-01) | +0.060 | 13/4 (4.9e-02) | +0.060 | equal |
| DP2-S | 50/21 (7.7e-04) | +0.193 | 54/14 (1.1e-06) | +0.267 | more |
| DP2-B | 23/15 (2.6e-01) | +0.053 | 34/17 (2.4e-02) | +0.113 | more |
| DP2-L | 81/5 (9.6e-19) | +0.507 | 40/8 (3.3e-06) | +0.213 | less |
| DP2-H | 41/2 (2.2e-10) | +0.260 | 13/7 (2.6e-01) | +0.040 | less |
| Marigold v1 (LCM) | 17/21 (6.3e-01) | -0.027 | 16/19 (7.4e-01) | -0.020 | more |
| Marigold V2 | 48/21 (1.6e-03) | +0.180 | 44/16 (3.9e-04) | +0.187 | more |
| UniDepth V2 S | 66/8 (1.8e-12) | +0.387 | 37/4 (1.0e-07) | +0.220 | less |
| UniDepth V2 B | 34/2 (1.9e-08) | +0.213 | 11/1 (6.3e-03) | +0.067 | less |
| UniDepth V2 L | 11/3 (5.7e-02) | +0.053 | 2/1 (1.0e+00) | +0.007 | less |
| VGGT-Ω (separate) | 21/6 (5.9e-03) | +0.100 | 5/1 (2.2e-01) | +0.027 | less |

- net flip rate higher in the less-covered half for 13 of 20 models with a difference (1 tied; two-sided sign test p = 0.263)

## Input: grey

| model | less cover b/c (p) | net | more cover b/c (p) | net | higher in |
|---|---|---|---|---|---|
| DA2-S | 65/9 (1.4e-11) | +0.373 | 24/2 (1.0e-05) | +0.147 | less |
| DA2-B | 20/3 (4.9e-04) | +0.113 | 3/4 (1.0e+00) | -0.007 | less |
| DA2-L | 16/2 (1.3e-03) | +0.093 | 1/6 (1.2e-01) | -0.033 | less |
| DA3-S | 42/16 (8.6e-04) | +0.173 | 50/12 (1.2e-06) | +0.253 | more |
| DA3-B | 48/12 (3.2e-06) | +0.240 | 53/18 (3.9e-05) | +0.233 | less |
| DA3-L | 55/16 (3.8e-06) | +0.260 | 28/23 (5.8e-01) | +0.033 | less |
| MoGe-2 | 17/5 (1.7e-02) | +0.080 | 6/4 (7.5e-01) | +0.013 | less |
| MoGe-3 L | 9/6 (6.1e-01) | +0.020 | 6/0 (3.1e-02) | +0.040 | more |
| MoGe-3 g | 20/2 (1.2e-04) | +0.120 | 2/2 (1.0e+00) | +0.000 | less |
| DPT-Hybrid | 61/7 (7.4e-12) | +0.360 | 39/14 (8.0e-04) | +0.167 | less |
| DPT-Large | 71/16 (2.0e-09) | +0.367 | 36/16 (7.8e-03) | +0.133 | less |
| Depth Pro | 48/5 (7.1e-10) | +0.287 | 20/12 (2.2e-01) | +0.053 | less |
| DP2-S | 41/26 (8.6e-02) | +0.100 | 39/25 (1.0e-01) | +0.093 | less |
| DP2-B | 32/8 (1.8e-04) | +0.160 | 23/25 (8.9e-01) | -0.013 | less |
| DP2-L | 56/4 (9.1e-13) | +0.347 | 49/10 (2.7e-07) | +0.260 | less |
| DP2-H | 41/4 (9.3e-09) | +0.247 | 20/9 (6.1e-02) | +0.073 | less |
| Marigold v1 (LCM) | 18/12 (3.6e-01) | +0.040 | 18/15 (7.3e-01) | +0.020 | less |
| Marigold V2 | 61/18 (1.3e-06) | +0.287 | 57/15 (6.5e-07) | +0.280 | less |
| UniDepth V2 S | 65/7 (7.0e-13) | +0.387 | 37/6 (1.6e-06) | +0.207 | less |
| UniDepth V2 B | 35/8 (4.2e-05) | +0.180 | 15/2 (2.3e-03) | +0.087 | less |
| UniDepth V2 L | 13/1 (1.8e-03) | +0.080 | 1/1 (1.0e+00) | +0.000 | less |
| VGGT-Ω (separate) | 20/5 (4.1e-03) | +0.100 | 6/3 (5.1e-01) | +0.020 | less |

- net flip rate higher in the less-covered half for 19 of 21 models with a difference (0 tied; two-sided sign test p = 0.000)

