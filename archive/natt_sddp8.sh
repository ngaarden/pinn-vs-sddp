cd "$(dirname "$0")"
for m in kas_n4_K9_W52_b0.3_1 kas_n4_K9_W52_b0.5_1.5; do CORES=0F python sddpcpu.py $m 250 48 log=25 maks=300 "lagre='kutt/${m}_%s.json'" "ved=(250,)" > natt/sddp250_$m.log 2>&1; done
echo ferdig > natt/koe8.ferdig
