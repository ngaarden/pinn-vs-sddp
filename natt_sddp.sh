# SDDP-koe: 4 CPU-traader (kjerne 4-7). 125 sveip x 48 tilstander = 6000 tilstandsbesoek per uke = 3000 SDDP.jl-iterasjoner a 104 uker
cd "$(dirname "$0")"
en(){ c=(10 20 40 80); CORES=${c[$S]} python sddpcpu.py $1 $2 48 log=25 "lagre='kutt/$1_%s.json'" "ved=(5,8,12,18,25,40,60,90,125,200)" $3 > natt/sddp_$1.log 2>&1; }; export -f en
printf '%s\n' par_n4_K5_W52 par_n8_K5_W52 kas_n4_K5_W52 kas_n8_K5_W52 par_n4_K9_W52 par_n4_K9_W104 par_n4_K15_W52 par_n8_K9_W52 par_n8_K9_W104 kas_n4_K9_W52 kas_n4_K9_W104 kas_n8_K9_W52 kas_n8_K9_W104 | xargs -P4 -I{} --process-slot-var=S bash -c 'en {} 125'
for m in kas_n16_K5_W52 par_n16_K5_W52 kas_n32_K5_W52 par_n32_K5_W52; do CORES=F0 python sddpcpu.py $m 125 48 log=25 maks=1800 "lagre='kutt/${m}_%s.json'" "ved=(5,8,12,18,25,40,60,90,125)" > natt/sddp_$m.log 2>&1; done
