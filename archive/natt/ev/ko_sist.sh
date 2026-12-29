export FP_FRI=1 FP_EKS=3 CORES=03
while ! grep -q "^[0-9]* s$" natt/ev/domH_X13200plain.log 2>/dev/null; do sleep 5; done; sleep 8
GEN=6 PT=512 PD=2048 MERKE=_ny python -u kas_kontroll.py 8 "nett/b_kas8_P_s*.npy;nett/kas8_P_s*.npy" kutt/evk/n8_5_lang_slutt.npz kutt/evk/n8_5_lang_t1200.npz kutt/evk/n8_5_lang_t600.npz > natt/ev/kontroll_n8.log 2>&1; echo "n8 ferdig"
while ! ls kutt/evk/n32_5_lang_slutt.npz >/dev/null 2>&1; do sleep 5; done; sleep 10
GEN=6 PT=256 PD=1024 MERKE=_ny python -u kas_kontroll.py 32 "nett/b_kas32_P_s*.npy;nett/kas32_P_s*.npy" kutt/evk/n32_5_lang_slutt.npz kutt/evk/n32_5_lang_t1200.npz > natt/ev/kontroll_n32.log 2>&1; echo "n32 ferdig"
STARTPAR=_X13200 GEN=3 python -u ev_pareto.py "nett/ev/t60_w28L_s*.npy;nett/ev/t60_w28dirv_s*.npy;nett/ev/t300_w28cpu4_s*.npy" kutt/ev/U335_t200.npz kutt/ev/U335_t800.npz kutt/ev/V355_t2500.npz kutt/ev/X13200_slutt.npz > natt/ev/pareto_ev.log 2>&1
echo FERDIG
