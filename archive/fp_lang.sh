# Lengre SDDP: n=4 til 1000 sveip, n=16 til tidsgrense (ca. 480-500 sveip). Dommen for n=4 gaar mens n=16 regner paa andre kjerner.
cd "$(dirname "$0")"; L=natt/fp/lang.log; : > $L; e(){ CORES=F0 FP_FRI=1 FP_UT=kutt/fprL/ FP_N=$1 python fp_eksport.py par 1 5 $2 48 $3 > natt/fp/lang_par_n$1.log 2>&1; }
d(){ CORES=03 FP_FRI=1 FP_EKS=3 python fp_dom3.py $1 1 $2 "nett/fpr/P$1_d1_s*.npy" >> $L 2>&1; }
e 4 1000 780
( e 16 500 1750 ) &
for f in 500 1000 slutt; do [ -f kutt/fprL/par_n4_d1_5_$f.json ] && cp kutt/fprL/par_n4_d1_5_$f.json kutt/fprL/par_n4_d1_5_L$f.json && d 4 kutt/fprL/par_n4_d1_5_L$f.json; done
wait
f=$(ls -t kutt/fprL/par_n16_d1_5_{500,slutt}.json 2>/dev/null | head -1); cp $f kutt/fprL/par_n16_d1_5_Lmaks.json; d 16 kutt/fprL/par_n16_d1_5_Lmaks.json
echo LANG_FERDIG >> $L
