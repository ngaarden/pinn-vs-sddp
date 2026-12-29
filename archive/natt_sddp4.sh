cd "$(dirname "$0")"
while [ ! -f natt/koe3.ferdig ]; do sleep 10; done
for m in kas_n32_K5_W52 par_n32_K5_W52; do CORES=F0 python sddpcpu.py $m 125 48 log=25 maks=1800 "lagre='kutt/${m}_%s.json'" "ved=(5,8,12,18,25,40,60,90,125)" > natt/sddp_$m.log 2>&1; done
echo ferdig > natt/koe4.ferdig
