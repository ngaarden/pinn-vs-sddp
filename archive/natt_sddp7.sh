# 250 sveip ogsaa for n=4 og 8 (4 traader), deretter PINN paa 1 CPU-kjerne for n=16
cd "$(dirname "$0")"
until [ -f natt/koe6.ferdig ]; do sleep 1; done
for m in kas_n4_K5_W52 par_n4_K5_W52 kas_n8_K5_W52 par_n8_K5_W52; do CORES=F0 python sddpcpu.py $m 250 48 log=25 maks=900 "lagre='kutt/${m}_%s.json'" "ved=(250,)" > natt/sddp250_$m.log 2>&1; done
echo ferdig > natt/koe7.ferdig
export DEV=cpu;S="N0=4096,N1=6144,E=4096,adv=2,lslutt=1e-5,tau=.3"
CORES=80 python -u ntren.py par 16 cpuP300 0 "sek=300,$S" > natt/cpu6_par.log 2>&1 &
CORES=20 python -u ntren.py kas 16 cpuP500 0 "sek=500,$S" > natt/cpu6_kas.log 2>&1 &
wait; echo ferdig > natt/cpu6.ferdig
