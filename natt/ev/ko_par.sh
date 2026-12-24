export FP_FRI=1 FP_EKS=3 CORES=03
while ! grep -q "^[0-9]* s$" natt/ev/domH_W6600dir.log 2>/dev/null; do sleep 5; done; sleep 8
STARTPAR=_W6600 python -u ev_pareto.py "nett/ev/t60_w28L_s*.npy;nett/ev/t60_w28dir_s*.npy;nett/ev/t60_w28dirv_s*.npy" kutt/ev/U335_t200.npz kutt/ev/U335_t400.npz kutt/ev/U335_t800.npz kutt/ev/V355_25.npz kutt/ev/V355_t2500.npz kutt/ev/V355_slutt.npz kutt/ev/W6600_t4500.npz kutt/ev/W6600_slutt.npz > natt/ev/pareto_ev.log 2>&1
echo FERDIG
