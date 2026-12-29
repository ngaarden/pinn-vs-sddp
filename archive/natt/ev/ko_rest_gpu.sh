# resten av GPU-jobbene (24.12), en om gangen, venter paa filene fra ko_rest_cpu.sh. Hopper over Sira-Kvina naar par_Y13200.json finnes
export FP_FRI=1 FP_EKS=3 CORES=03; vent(){ while ! ls "$@" >/dev/null 2>&1; do sleep 10; done; sleep 8; }; E=kutt/evk
[ -s natt/ev/par_Y13200.json ] || TLA=-3 MERKE=_Y13200 python -u ev_dom.py "nett/ev/t60_w28dirv_s*.npy" kutt/ev/W6600_slutt.npz kutt/ev/Y13200_slutt.npz > natt/ev/domH_Y13200.log 2>&1; echo "Sira $(date)"
vent $E/n32_5_lang_slutt.npz
MERKE=_frys FROE=71 GEN=6 PT=256 PD=256 python -u kas_kontroll.py 32 "nett/b_kas32_P_s*.npy;nett/kas32_P_s*.npy" $E/n32_5_lang_slutt.npz $E/n32_5_lang_t1200.npz > natt/ev/frys_n32.log 2>&1; echo "n32 $(date)"
vent $E/n4_5x3x3x3_full_slutt.npz
for L in 1 -3; do LS=$L GEN=8 PT=512 PD=2048 MERKE=_full_LS$L python -u ev_kas.py dom 4 4 "" $E/n4_3x3x3x3_full_slutt.npz $E/n4_3x5x3x3_full_slutt.npz $E/n4_5x3x3x3_full_slutt.npz > natt/ev/dom_n4_d4_full_LS$L.log 2>&1; done; echo "gitter $(date)"
vent $E/n16_5_lang_slutt.npz
MERKE=_frys FROE=71 GEN=6 PT=512 PD=256 python -u kas_kontroll.py 16 "nett/dbell_kas16_T_s*.npy;nett/kas16_P_s*.npy" $E/n16_5_lang_slutt.npz $E/n16_5_lang_t1200.npz kutt/kasL/kas_n16_d1_5_slutt.json > natt/ev/frys_n16.log 2>&1; echo "n16 $(date)"
echo "GPU ALT FERDIG $(date)"
