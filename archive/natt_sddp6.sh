# Styrkeproeve: dobbelt saa lang SDDP (250 sveip = 12000 tilstandsbesoek/uke), uten 30 min-grensen for n=32
cd "$(dirname "$0")"
for m in par_n16_K5_W52 kas_n16_K5_W52 par_n32_K5_W52 kas_n32_K5_W52; do CORES=F0 python sddpcpu.py $m 250 48 log=25 maks=4500 "lagre='kutt/${m}_%s.json'" "ved=(250,)" > natt/sddp250_$m.log 2>&1; done
echo ferdig > natt/koe6.ferdig
