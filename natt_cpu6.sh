# PINN paa 1 CPU-kjerne, n=16. Venter til 250-sveips-SDDP er ferdig.
cd "$(dirname "$0")";export DEV=cpu;S="N0=4096,N1=6144,E=4096,adv=2,lslutt=1e-5,tau=.3"
until [ -f natt/koe6.ferdig ]; do sleep 2; done
CORES=80 python -u ntren.py par 16 cpuP300 0,1,2 "sek=300,$S" > natt/cpu6_par.log 2>&1 &
CORES=20 python -u ntren.py kas 16 cpuP900 0 "sek=900,$S" > natt/cpu6_kas.log 2>&1 &
wait; echo ferdig > natt/cpu6.ferdig
