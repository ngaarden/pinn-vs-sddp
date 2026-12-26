#!/bin/bash
# Plan G: n=4, 8, 16 med 1 faktor. SDDP tunes per magasin, v2 trenes med frosset oppsett, dom paa 131/137
export FP_FRI=1 FP_EKS=3 CORES=0F PYTHONIOENCODING=utf-8 LAMS="(1e-4,1e-3,1e-2,1e-1)"; V=../pinn_vs_sddp; R=v2/results; L=v2/logs; G="bash v2/experiments/gpu.sh timeout"
for x in "4 -3 kutt/kasL/kas_n4_d1_5_800.json dbell_kas4_P" "8 1 kutt/evk/n8_5_lang_slutt.npz b_kas8_P" "16 1 kutt/evk/n16_5_lang_slutt.npz dbell_kas16_T"; do set -- $x; n=$1
 MAKSS=900 $G 1500 python -u v2/experiments/tun_sddp_mag.py $n 1 $V/$3 $V/$3 $V/natt/ev/par_n${n}_frys.json $R/par_n${n}_d1_mag.json 15 $2 > $L/tun_n${n}_d1_mag.log 2>&1; echo "tun n$n exit $?"; tail -4 $L/tun_n${n}_d1_mag.log
 for s in 0 1 2 3 4; do SA=1$s BR=1. $G 600 python -u v2/experiments/c_adj_kas.py $n 1 nett/$4_s$s.npy v2_n${n}_d1_s$s 8 > $L/v2_n${n}_d1_s$s.log 2>&1; echo "exit $?"; tail -1 $L/v2_n${n}_d1_s$s.log; done
 $G 900 python -u v2/experiments/kas_dom_v2.py n${n}_d1_mag $n 1 131,137 1024 $R/par_n${n}_d1_mag.json "v1=nett/$4_s*.npy" "v2=v2/nett/kas/v2_n${n}_d1_s*.npy" > $L/kasdom_n${n}_d1_mag.log 2>&1; echo "dom exit $?"; cat $L/kasdom_n${n}_d1_mag.log; date
done
