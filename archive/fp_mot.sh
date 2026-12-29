# Motproever til fordel for SDDP: 9 prisnoder (CPU), og 125 mot 250 sveip (GPU, en om gangen, etter ALT_FERDIG)
cd "$(dirname "$0")"; L=natt/fp/mot.log; : > $L
( export CORES=F0 FP_FRI=1 FP_UT=kutt/fpr/; for n in 4 8; do FP_N=$n python fp_eksport.py par 1 9 250 48 1500 > natt/fp/mot_par_n${n}_d1_9.log 2>&1; cp kutt/fpr/par_n${n}_d1_9_250.json kutt/fpr/par_n${n}_d1_9_250k9.json; done; echo ferdig > natt/fp/mot.cpu ) &
rm -f natt/fp/mot.cpu
until grep -qx ALT_FERDIG natt/fp/natt_d46.log; do sleep 2; done
echo 1.0 > natt/brems.txt; export CORES=03 FP_FRI=1 FP_EKS=3
for n in 4 8 16 32; do python fp_dom3.py $n 1 kutt/fpr/par_n${n}_d1_5_125.json "nett/fpr/P${n}_d1_s*.npy" >> $L 2>&1; done
wait
for n in 4 8; do python fp_dom3.py $n 1 kutt/fpr/par_n${n}_d1_9_250k9.json "nett/fpr/P${n}_d1_s*.npy" >> $L 2>&1; done
echo MOT_FERDIG >> $L; echo 0.5 > natt/brems.txt
