export FP_FRI=1 FP_EKS=3 CORES=03
while ! ls kutt/ev/X13200_slutt.npz >/dev/null 2>&1 || ! grep -q "^[0-9]* s$" natt/ev/pareto_ev.log; do sleep 5; done; sleep 15
TLA=-3 MERKE=_X13200 python -u ev_dom.py "nett/ev/t60_w28dirv_s*.npy" kutt/ev/W6600_slutt.npz kutt/ev/X13200_slutt.npz > natt/ev/domH_X13200.log 2>&1
MERKE=_X13200dir BRUKPAR=_X13200 KUNSIM=1 python -u ev_dom.py "nett/ev/t60_w28dir_s*.npy" > natt/ev/domH_X13200dir.log 2>&1
MERKE=_X13200cpu BRUKPAR=_X13200 KUNSIM=1 python -u ev_dom.py "nett/ev/t300_w28cpu4_s*.npy" > natt/ev/domH_X13200cpu.log 2>&1
MERKE=_X13200plain BRUKPAR=_X13200 KUNSIM=1 python -u ev_dom.py "nett/ev/t60_w28L_s*.npy" > natt/ev/domH_X13200plain.log 2>&1
echo FERDIG
while ! ls kutt/evk/n32_5_lang_slutt.npz >/dev/null 2>&1; do sleep 5; done; sleep 10
GEN=6 PT=256 PD=1024 MERKE=_ny python -u kas_kontroll.py 32 "nett/b_kas32_P_s*.npy;nett/kas32_P_s*.npy" kutt/evk/n32_5_lang_slutt.npz kutt/evk/n32_5_lang_t1200.npz > natt/ev/kontroll_n32.log 2>&1; echo "n32 ferdig"
