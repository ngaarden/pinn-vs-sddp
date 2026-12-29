export FP_FRI=1 CORES=03 FP_EKS=3
until [ -f natt/fp/q4.ferdig ]; do sleep 1; done
python dual_stram.py par 8 nett/fpr/P8_d1_s0.npy 80 > natt/fp/dual_par8.log 2>&1
python dual_stram.py kas 8 nett/kas8_PP_s0.npy 100 > natt/fp/dual_kas8.log 2>&1
echo Q5 > natt/fp/q5.ferdig
until grep -q "tidsgrense\|sveip 800 " natt/fp/kasL_n16.log; do sleep 1; done; sleep 4
TO= GEN=4 python kas_dom.py 16 "nett/kas16_P_s*.npy" kutt/kasL/kas_n16_d1_5_250.json kutt/kasL/kas_n16_d1_5_slutt.json > natt/fp/kasdom_n16.log 2>&1
echo Q5B > natt/fp/q5b.ferdig
