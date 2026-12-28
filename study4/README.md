# Training light (Study 4): does the light seen in training set the direction of the prior?

DA2-S and DPT-Hybrid are fine-tuned, and a U-Net is trained from random weights, on renders of Swiss bare-earth terrain
that differ only in the light azimuth: around the image top (Top), around the bottom (Bottom) or over the full circle
(All). Five seeds per condition, 45 networks. Each network is scored on the Mars-2, Moon and Earth tiles, as real images
and as renders. Specified in advance (`PREREGISTRATION_TRAINING.md`); the test tiles and the prior of the two released
models were already known.

| Set | Rule | DA2-S | DPT-Hybrid | U-Net |
|---|---|---|---|---|
| Mars-2 renders (primary) | training light sets the direction | holds | holds | holds |
| | varied light removes the prior (at least 4 of 5) | no claim (0/5) | no claim (0/5) | no claim (1/5) |
| Mars-2 images (separate) | training light sets the direction | holds | holds | holds |
| | varied light removes the prior (at least 4 of 5) | holds (4/5) | no claim (1/5) | holds (5/5) |

DA2-S is the primary network. The result shows that the training light is sufficient to set the direction, not how the
released models acquired theirs.

| Path | What |
|---|---|
| `PREREGISTRATION_TRAINING.md` | Advance specification, decisions and dated log |
| `selection/` | The 45 blocks (`sites.json`, with the swisstopo links; `select_log.tsv`) and the position of every window (`windows.csv`: block, first row and column in the 5000 x 5000 px block mosaic) |
| `code/` | `select_blocks.py`, `download_blocks.py`, `prepare_tiles.py` (data); `stimuli.py`, `nets.py`, `train.py` (training); `test_net.py` (scoring); `run_main.sh` (all runs of one model); `checks.py` (checks before the pilot); `analyze_study4.py` (the pre-specified analysis); `make_study4_tex.py` (paper numbers and tables) |
| `results/<set>/` | Per-image CSVs, one per network: `render_*` and `image_*` for the six test sets, `val` (250 validation windows), `photos` (correlation with the released checkpoint on 200 BSDS500 photographs; not for the U-Net) |
| `results/results_summary_study4_*.md` | Output of the single analysis run per model |
| `results_*.sha256`, `nets_*.sha256` | SHA-256 of the result files and of the trained networks, recorded before each analysis run |

The trained networks are not distributed (about 10 GB).

## Recompute the analysis (no GPU)

```bash
cd study4/code                       # needs numpy and scipy only
for a in da2s dpt_hybrid unet; do python analyze_study4.py --arch $a --results ../results --out /tmp/$a.md; done
diff /tmp/da2s.md ../results/results_summary_study4_da2s.md      # identical
```

`analyze_study4.py` is the file that was hashed before the runs, unchanged; it names the specification by its original
file name, `PREREG_STUDY4.md`.

## Train and test again

```bash
cd study4/code
python download_blocks.py ../data ../selection/sites.json
python prepare_tiles.py ../data ../selection/sites.json          # -> ../data/tiles_train.npz, tiles_val.npz
bash run_main.sh da2s                                            # or dpt_hybrid, unet; writes to ../nets and ../rerun
```

The tests also need the planetary tiles (`../DATA.md`), the Earth tiles rebuilt with `../study2/`, and for `photos` the
BSDS500 test images in `../data/bsds500/test`. DA2-S and DPT-Hybrid were trained on a Mac (MPS, PyTorch 2.15.0,
transformers 5.27.1), the U-Nets on an RTX A5000 (PyTorch 2.10.0). All tests ran on the Mac. Training on other hardware or
software versions will not give bit-identical networks.

swissALTI3D: (c) swisstopo, free geodata, not redistributed. Licences: code MIT, results CC BY 4.0.
