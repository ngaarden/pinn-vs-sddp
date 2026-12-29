until grep -q "tidsgrense\|sveip 400 " natt/fp/ekte_sddp33.log; do sleep 1; done; sleep 3
CORES=F0 FP_FRI=1 FP_UT=kutt/kasL/ FP_N=16 python fp_eksport.py kas 1 5 800 48 1060 > natt/fp/kasL_n16.log 2>&1
