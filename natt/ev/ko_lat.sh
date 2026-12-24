# betyr finere prisgitter noe naar SDDP faar regne ferdig? n=4, fire faktorer, omtrent like mange sveip per gitter
export CORES=08 FP_FRI=1
SK="M=32" python -u ev_kas.py sddp 4 3x3x3x3 4 5000 1500 full > natt/ev/lat4_3333.log 2>&1
SK="M=32" python -u ev_kas.py sddp 4 3x5x3x3 4 5000 2500 full > natt/ev/lat4_3533.log 2>&1
SK="M=32" python -u ev_kas.py sddp 4 5x3x3x3 4 5000 2500 full > natt/ev/lat4_5333.log 2>&1
echo FERDIG
