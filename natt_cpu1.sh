cd "$(dirname "$0")"
for m in kas_n4_K5_W52 par_n4_K5_W52 kas_n8_K5_W52 par_n8_K5_W52; do CORES=10 python sddpcpu.py $m 125 48 log=1 > natt/en_kjerne_$m.log 2>&1; done
for m in kas_n16_K5_W52 par_n16_K5_W52; do CORES=10 python sddpcpu.py $m 40 48 log=1 > natt/en_kjerne_$m.log 2>&1; done
echo ferdig > natt/cpu1.ferdig
