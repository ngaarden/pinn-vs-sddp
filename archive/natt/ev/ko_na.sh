export FP_FRI=1 FP_EKS=3 CORES=03
for t in sddp.0015 sddp.005 sddp.015 regel.005 tilf; do MERKE=_abl_$t BRUKPAR=_W6600 KUNSIM=1 python -u ev_dom.py "nett/ev/abl_w28_${t}_s*.npy" > natt/ev/domH_abl_$t.log 2>&1; done
for t in 60 300; do MERKE=_cpu4_$t BRUKPAR=_W6600 KUNSIM=1 python -u ev_dom.py "nett/ev/t${t}_w28cpu4_s*.npy" > natt/ev/domH_cpu4_$t.log 2>&1; done
echo "abl og cpu ferdig"
GEN=6 PT=512 PD=2048 MERKE=_ny python -u kas_kontroll.py 8 "nett/b_kas8_P_s*.npy;nett/kas8_P_s*.npy" kutt/evk/n8_5_lang_slutt.npz kutt/evk/n8_5_lang_t1200.npz kutt/evk/n8_5_lang_t600.npz > natt/ev/kontroll_n8.log 2>&1; echo "n8 ferdig"
STARTPAR=_W6600 GEN=3 python -u ev_pareto.py "nett/ev/t60_w28L_s*.npy;nett/ev/t60_w28dirv_s*.npy;nett/ev/t60_w28cpu4_s*.npy;nett/ev/t300_w28cpu4_s*.npy" kutt/ev/U335_t200.npz kutt/ev/U335_t400.npz kutt/ev/U335_t800.npz kutt/ev/V355_t2500.npz kutt/ev/W6600_slutt.npz > natt/ev/pareto_ev.log 2>&1; echo FERDIG
