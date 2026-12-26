#!/bin/bash
# Siste ledd i plan B, C og F: venter paa at begge SDDP-kjoeringene og 4-timerstuningen er ferdige, tuner paa treningsfroe og doemmer paa 131/137.
export FP_FRI=1 FP_EKS=3 CORES=0F PYTHONIOENCODING=utf-8; K=kutt/evk/n32_3x3x3x3; H=${K}_v2lang8t_slutt.npz; FI=kutt/evk/n32_3x5x3x3_v2fin_slutt.npz; R=v2/results; L=v2/logs; G="bash v2/experiments/gpu.sh timeout"
S=$R/par_n32_d4_240min_mag.json; T=0; while [ ! -f $H ] || [ ! -f $FI ] || [ ! -f $S ]; do sleep 15; T=$((T+15)); [ $T -gt 14400 ] && { echo "ga opp aa vente"; ls $H $FI $S; exit 1; }; done; sleep 20
mag(){ MAKSS=$3 PG=256 PV=512 $G 5400 python -u v2/experiments/tun_sddp_mag.py 32 4 $1 $H $4 $R/par_n32_d4_$2_mag.json 6 > $L/tun_n32_d4_$2_mag.log 2>&1; echo "tun $2 exit $?"; cat $L/tun_n32_d4_$2_mag.log; }
dom(){ $G 1200 python -u v2/experiments/kas_dom_v2.py n32_d4_$1_f131 32 4 131,137 1024 $R/par_n32_d4_$1.json "v2=v2/nett/kas/v2_n32_d4_s*.npy" > $L/kasdom_n32_d4_$1_f131.log 2>&1; echo "dom $1 exit $?"; cat $L/kasdom_n32_d4_$1_f131.log; }
mag $H 480min 2000 $S; STARTPAR=$R/par_n32_d4_240min.json $G 1800 python -u v2/experiments/tun_kas_sddp.py 32 4 $H 1 $H $R/par_n32_d4_480min.json > $L/tun_n32_d4_480min.log 2>&1; tail -1 $L/tun_n32_d4_480min.log
dom 480min_mag; dom 480min; dom 240min_mag; dom 240min
mag $FI fin 2000 $R/par_n32_d4_480min_mag.json; dom fin_mag
mag ${K}_v2lang8t_t21600.npz 360min 900 $R/par_n32_d4_480min_mag.json; dom 360min_mag; date
