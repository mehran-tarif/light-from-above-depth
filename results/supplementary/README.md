# Supplementary result files

- `pilot_marigold_n100.csv`: the pre-registration-4 pilot run of Marigold v1 (LCM) on the first 100 synthetic images
  (Marigold was later run on all 500; see `../marigold.csv`). Same columns as the synthetic CSVs.
- `crosscheck_gpu_real2_<model>_n50.csv`: DA2-S and MoGe-2 re-run on the GPU server (CUDA) on the first 50 Mars-2
  tiles (site t4), to compare with the Mac (MPS) rows in `../real2_<model>.csv`. Same columns as the real CSVs.
