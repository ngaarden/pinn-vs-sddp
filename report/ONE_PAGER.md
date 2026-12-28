# Water values from a periodic HJB-PINN, compared with tuned SDDP

*Ole Morten Gården, independent researcher (gardenolemorten@gmail.com). One-page summary, 28 December 2026. Paper: [main.pdf](main.pdf). Code and raw data: https://github.com/PinnSpace/pinn-vs-sddp (branch `v2-matte`).*

**The question.** Hydropower producers use SDDP to compute water values, the price of using a cubic metre now instead of later. Can a small neural network that solves the underlying Hamilton–Jacobi–Bellman equation do the job with less computing?

**The method.** A network with 2213 to 7561 weights starts from random values and learns the seasonal value function in three stages: the continuous equation, the discrete Bellman equation, and an adjoint step that weights each price error by what it costs in income.

**The comparison.** The baseline is our own C++ SDDP with a tuned correction. The locked test used 11 tuned parameters. We later found that this tuning was too weak on the cascades and gave SDDP separate values for each reservoir (the "stronger SDDP"). In development tests it was 72 to 94 times faster than SDDP.jl at equal quality. Both methods face the same simulator, random paths and end value. The systems are a stylised Sira–Kvina model (4 reservoirs, calibrated to NVE inflow and NO2 prices) and synthetic cascades with up to 32 reservoirs.

| Main results | PINN against SDDP |
|---|---|
| Locked final test, run once, 7 systems (v1, 11-parameter SDDP) | better on 6 by 0.01 to 0.09 %, tie on 1 |
| The same 7 systems against the stronger SDDP (v1) | clearly better on 5, tie on 2 |
| Same four CPU cores, Sira–Kvina (v1) | +0.018 % after 5 min, against SDDP after 220 min |
| Sira–Kvina with adjoint training (v2) | +0.085 ± 0.004 % |
| 4 / 8 / 16 / 32 reservoirs, 1 price factor (v2) | +0.007 / +0.016 / +0.022 / +0.040 % |
| 16 reservoirs, 3 / 4 price factors (v2) | +0.094 ± 0.002 % / +0.113 ± 0.004 % |
| 32 reservoirs, 4 price factors (v2) | +0.109 ± 0.007 % against 8 hours of SDDP |
| Six kinds of model error, Sira–Kvina (v2) | ahead in all six, +0.041 to +0.191 % |
| Distance to the optimum, Sira–Kvina (v2) | estimated dual upper bound 0.16 % (SE 0.016), two-year problem |

**What we claim.** Comparable or slightly better policies in minutes instead of hours. On Sira–Kvina the network passed the SDDP policy with 1/44 of its computing budget on the same processor cores. We do not claim a decisive gain in income.

**What to keep in mind**

- All v2 rows are against the stronger SDDP. Stronger tuning removed 0.005 to 0.022 percentage points of the lead on the cascades, and more may disappear against a still better SDDP.
- For 32 reservoirs and 4 factors, SDDP had not converged after 8 hours. The lead fell from +0.301 % against 30 minutes of SDDP. We do not know where it would end.
- SDDP uses weekly stages and a coarse price grid. Quantised grids have not been tested.
- The network still has far more adjustable parameters than the SDDP correction. Trained on the continuous equation alone, it *loses* on all four single-factor cascades.
- The v2 results come from separate control seeds, not from a locked test. Apart from the CPU row, PINN times are on a GPU.
- The model is simpler than ProdRisk: no Kvina branch, pumping, minimum flow or reserve markets, and one weather factor for all inflow. The cascades are synthetic.
- On observed 2021–2025 data the gain is +1.00 ± 0.81 %. Five years and one price history support the result but do not prove it.

**What we are looking for.** Critical readers, a test against ProdRisk or a similar industrial model, and a stronger SDDP baseline. The same approach could later be tried on gas storage and batteries.
