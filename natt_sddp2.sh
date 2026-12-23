# Koe 2: venter paa koe 1, saa sterk fallhoeyde (kaskade) og K9 for n=16/32
cd "$(dirname "$0")"
en(){ c=(10 20 40 80); CORES=${c[$S]} python sddpcpu.py $1 125 48 log=25 "lagre='kutt/$1_%s.json'" "ved=(5,8,12,18,25,40,60,90,125)" > natt/sddp_$1.log 2>&1; }; export -f en
while ! grep -q "sveip 125\|tidsgrense" natt/sddp_par_n32_K5_W52.log 2>/dev/null; do sleep 15; done
printf '%s\n' kas_n4_K9_W52_b0.3_1 kas_n8_K9_W52_b0.3_1 kas_n4_K9_W52_b0.5_1.5 kas_n8_K9_W52_b0.5_1.5 | xargs -P4 -I{} --process-slot-var=S bash -c 'en {}'
for m in kas_n16_K9_W52 par_n16_K9_W52 kas_n32_K9_W52 par_n32_K9_W52; do CORES=F0 python sddpcpu.py $m 125 48 log=25 maks=1800 "lagre='kutt/${m}_%s.json'" "ved=(5,8,12,18,25,40,60,90,125)" > natt/sddp_$m.log 2>&1; done
echo ferdig > natt/koe2.ferdig
