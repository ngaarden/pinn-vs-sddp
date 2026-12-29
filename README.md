# Water values from a periodic HJB-PINN: policy value and computing cost against tuned SDDP

> **Read the paper:** [**`report/main.pdf`**](report/main.pdf) (26 pages, compiled from [`report/main.tex`](report/main.tex))

A small physics-informed neural network (PINN) trained on the periodic Hamilton–Jacobi–Bellman (HJB) equation — refined on the discrete Bellman equation and by adjoint training of water values weighted by economic sensitivity $\tfrac{1}{2} e^\top M_t e$ — compared against a purpose-built, strongly tuned C++ SDDP baseline (`72–94x` faster than `SDDP.jl` in development tests) under a common daily/step simulator and paired random paths.

## Headline results

| System | Random factors | v2 gain over stronger SDDP (95 % CI) | PINN training (all stages) | SDDP time (4 CPU cores) |
|---|---:|---:|---:|---:|
| **Sira–Kvina** ($n=4$, equal-hardware CPU stage 1) | 3 | **+0.016 to +0.018 %** (5/5 seeds ahead) | **5 min** (same 4 CPU cores) | 220 min |
| **Sira–Kvina** ($n=4$, wide v2 adjoint) | 3 | **+0.085 ± 0.004 %** (~4.7M EUR modelled PV) | GPU wide net (see §7.5) | 220 min |
| Cascade, $n=4$ | 1 | **+0.007 ± 0.001 %** | — | 10 min |
| Cascade, $n=8$ | 1 | **+0.016 ± 0.001 %** | 1.6 min (GPU) | 45 min |
| Cascade, $n=16$ | 1 | **+0.022 ± 0.002 %** | 2.9 min (GPU) | 45 min |
| Cascade, $n=32$ | 1 | **+0.040 ± 0.009 %** | 8.7 min (GPU) | 45 min |
| Cascade, $n=16$ | 3 | **+0.094 ± 0.002 %** | 7.4 min (GPU) | 60 min |
| Cascade, $n=16$ | 4 | **+0.113 ± 0.004 %** | 7.6 min (GPU) | 60 min |
| **Cascade, $n=32$** | **4** | **+0.109 ± 0.007 %** | **8.2 min (GPU)** | **481 min** (8 h) |

- **Model-error robustness (Sira–Kvina, no retraining):** v2 stays ahead of SDDP across all 6 perturbed worlds (`+0.041 %` to `+0.191 %`).
- **Statistical dual upper bound (information relaxation, Clarabel):** estimated gap of `0.16 %` (SE `0.016 %`) on a two-year Sira–Kvina problem.
- **No SDDP needed for training:** repeating stage 3 on $n=16$ (3 and 4 factors) directly from SDDP-free discrete Bellman networks gives identical results (`+0.095 ± 0.002 %` and `+0.112 ± 0.004 %`).
- **Related reusable PyTorch engine:** The Forward Laplacian + damped Gauss–Newton / Levenberg–Marquardt core has been extracted into a standalone PyPI package: [`forward-laplacian-torch`](https://github.com/PinnSpace/forward-laplacian-torch) (`pip install forward-laplacian-torch`).

## Where to look

| Path | Description |
|---|---|
| [`report/main.pdf`](report/main.pdf) | Full 26-page paper (all methods, proofs, tables, limitations and negative findings) |
| [`report/lag_figurer.py`](report/lag_figurer.py) | Regenerates all paper figures directly from stored raw result files |
| [`v2/`](v2/) | Version 2 adjoint-training code, stronger SDDP tuning and control-seed results |
| [`archive/FORHAANDSPLAN.md`](archive/FORHAANDSPLAN.md) | Pre-registered experimental protocol written before the locked test (Norwegian) |
| [`archive/PUBLISERING_KLAR.md`](archive/PUBLISERING_KLAR.md) | Consolidated Norwegian summary of results and caveats |

> **Note on repository layout:** On `main`, all original root scripts, batch logs, pre-registered plans and historical experiment files are organized under [`archive/`](archive/) to keep the top level clean. **To run or reproduce any v2 or v1 experiment in place with original relative paths**, check out branch [`v2-matte`](https://github.com/PinnSpace/pinn-vs-sddp/tree/v2-matte) (or tag [`v1-frozen`](https://github.com/PinnSpace/pinn-vs-sddp/tree/v1-frozen), commit `a26b041`, for the locked v1 test).
2-matte](https://github.com/PinnSpace/pinn-vs-sddp/tree/v2-matte) (or tag [
1-frozen](https://github.com/PinnSpace/pinn-vs-sddp/tree/v1-frozen), commit 26b041, for the locked v1 test).
2-matte](https://github.com/PinnSpace/pinn-vs-sddp/tree/v2-matte) (or tag [
1-frozen](https://github.com/PinnSpace/pinn-vs-sddp/tree/v1-frozen) for the locked v1 test). Tag [`v1-frozen`](https://github.com/PinnSpace/pinn-vs-sddp/tree/v1-frozen) (`a26b041`) corresponds to the locked v1 test; branch `v2-matte` contains version 2 and the current paper.

## Running locally

Requires Windows, an NVIDIA GPU, `g++` on `PATH` (MSYS2 `ucrt64`), and Python with `torch` (CUDA), `jax`, `numpy`, and `scipy`. The C++ and CUDA kernels compile on first run:

```powershell
git checkout v2-matte
python bygg.py
python test_frittstaaende.py
```

SDDP cut files (`kutt/`, several GB) are not tracked in git and must be recomputed before re-running the full evaluation (exact commands in `natt/ev/ko_*.sh`; `sha256` checksums in `natt/ev/slutt_kontroll.json`).

### Key source files in the root archive

| File(s) | Role |
|---|---|
| `fp_sim.cu`, `fp_vegg.h`, `fp_gpuk.py` | Simulator, water balance, HJB operator and common judge |
| `ev_sddp.py`, `ekte_sddpkjerne.cpp`, `ev_sddpkjerne.cpp` | Purpose-built C++ Mehrotra IPM SDDP baseline |
| `ev.py`, `ekte_vaer.py`, `ekte_data.py` | Sira–Kvina model and NVE / NO2 calibration |
| `fp_gnk.py`, `dbell.py`, `direkte.py` | Stage 1 HJB Gauss–Newton, stage 2 discrete Bellman and income polish |
| `hale.py`, `ev_dom.py`, `ev_kas.py`, `kas_kontroll.py` | End-of-horizon water value, baseline tuning and paired evaluation |
| `laast_sluttest.py` | Locked v1 evaluation harness (seeds 101 and 103) |

## Data sources

Inflow gauges: NVE (Jogla, Gjuvvatn, Årdal, 1991–2020). Hydropower stations: NVE hydropower database. Power prices: Energinet NO2 (2013–2025). The required extracts are stored in `data_ekte/raa/`.
