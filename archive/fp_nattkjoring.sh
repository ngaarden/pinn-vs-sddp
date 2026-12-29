#!/bin/bash
# ADVARSEL 23.12.2026: Sira-Kvina-delen (ekte.py/ekte_dom.py) bruker gammel tilsigsmodell der simulatoren gir gratis vann. Bytt modell foerst.
# NATTKJOERING (startes for haand):  cd pinn_vs_sddp && bash fp_nattkjoring.sh
# Rekkefoelge etter viktighet. CPU-koe (4 kjerner, F0) og GPU-koe (en jobb om gangen, dempet til 50 % av brems.txt) gaar side om side. Laaste froe 99/101/103 roeres ikke.
cd "$(dirname "$0")"; export FP_FRI=1; mkdir -p kutt/natt2 kutt/ekte; echo 0.5 > natt/brems.txt; rm -f natt/fp/n2_*.ferdig; L=natt/fp/n2_gpu.log; : > $L
cpu(){ export CORES=F0
 python ekte.py sddp 5x3 500 1500 > natt/fp/n2_ekte53.log 2>&1; python ekte.py sddp 3x3 1500 1800 > natt/fp/n2_ekte33.log 2>&1; touch natt/fp/n2_a.ferdig
 FP_UT=kutt/natt2/ FP_N=16 python fp_eksport.py kas 1 5 1000 48 6000 > natt/fp/n2_kas16.log 2>&1; touch natt/fp/n2_b.ferdig
 FP_UT=kutt/natt2/ FP_N=8 python fp_eksport.py kas 1 5 1000 48 2700 > natt/fp/n2_kas8.log 2>&1; touch natt/fp/n2_c.ferdig
 FP_UT=kutt/natt2/ FP_N=4 python fp_eksport.py kas 1 5 2500 48 3000 > natt/fp/n2_kas4.log 2>&1; touch natt/fp/n2_d.ferdig; }
vent(){ until [ -f natt/fp/n2_$1.ferdig ]; do sleep 5; done; }
sist(){ ls -t $1 | head -1; }
cpu & export CORES=03 FP_EKS=3
# strammere garanti: lengre ettertrening, n = 4 og 8
python dual_stram.py kas 4 nett/fp8/kas4_d1_t90_s10.npy 900 nett/dual_kas4.npy >> $L 2>&1
python dual_stram.py par 4 nett/fp8/par4_d1_t60_s10.npy 600 nett/dual_par4.npy >> $L 2>&1
python dual_stram.py par 8 nett/fpr/P8_d1_s0.npy 900 >> $L 2>&1; python dual_stram.py kas 8 nett/kas8_P_s0.npy 900 >> $L 2>&1
# Sira-Kvina: fem froe, lengre trening og bredere nett
python ekte.py tren 120 0,1,2,3,4 >> $L 2>&1; python ekte.py tren 300 0,1 48 >> $L 2>&1; vent a
A="kutt/ekte/sk_3x3_250.json $(sist 'kutt/ekte/sk_5x3_*.json') $(sist 'kutt/ekte/sk_3x3_*.json')"
GEN=30 MERKE=_n120 python ekte_dom.py "nett/ekte_t120_w28_s*.npy" $A >> $L 2>&1
WID=48 GEN=30 MERKE=_n300 python ekte_dom.py "nett/ekte_t300_w48_s*.npy" $A >> $L 2>&1
export FP_EKS=3 TO=1 GEN=8
vent b; MERKE=_natt python kas_dom.py 16 "nett/kas16_P_s*.npy" kutt/kasL/kas_n16_d1_5_250.json $(sist 'kutt/natt2/kas_n16_*.json') >> $L 2>&1
vent c; MERKE=_natt python kas_dom.py 8 "nett/kas8_P_s*.npy;nett/kas8_PP_s*.npy" kutt/natt2/kas_n8_d1_5_250.json $(sist 'kutt/natt2/kas_n8_*.json') >> $L 2>&1
vent d; MERKE=_natt python kas_dom.py 4 "nett/fp/kas4_d1_t20_s*.npy;nett/kas4_P_s*.npy;nett/kas4_PP_s*.npy" kutt/kasL/kas_n4_d1_5_800.json $(sist 'kutt/natt2/kas_n4_*.json') >> $L 2>&1
wait; echo NATT_FERDIG >> $L
