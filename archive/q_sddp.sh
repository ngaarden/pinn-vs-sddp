# venter paa kaskade n=4 (samme kjerner), deretter Sira-Kvina
until grep -q "tidsgrense\|sveip 800 " natt/fp/kasL_n4.log; do sleep 2; done; sleep 3
CORES=F0 FP_FRI=1 python ekte.py sddp 3x3 400 330 > natt/fp/ekte_sddp33.log 2>&1
