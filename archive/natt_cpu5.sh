cd "$(dirname "$0")";export DEV=cpu;S="E=4096,lslutt=1e-5,tau=.3"
(CORES=80 python -u ntren.py kas 4 cpuP60 0,1,2,3,4 "sek=60,N0=2048,N1=4096,$S"; CORES=80 python -u ntren.py kas 4 cpuP180 0,1,2,3,4 "sek=180,N0=4096,N1=4096,$S") &
CORES=40 python -u ntren.py kas 8 cpuP400 0,1,2,3,4 "sek=400,N0=4096,N1=6144,$S" &
wait; echo ferdig > natt/cpu5.ferdig
