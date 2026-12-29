cd "$(dirname "$0")";export DEV=cpu
S="N0=2048,N1=4096,E=4096,lmin=1e-5,flk=.3"
(CORES=40 python -u ntren.py kas 4 cpuC60 0,1,2,3,4 "sek=60,$S"; CORES=40 python -u ntren.py kas 4 cpuC180 0,1,2,3,4 "sek=180,$S") &
(CORES=80 python -u ntren.py par 4 cpuC30 0,1,2,3,4 "sek=30,$S"; CORES=80 python -u ntren.py kas 8 cpuC400 0,1,2 "sek=400,N0=4096,N1=6144,E=4096,lmin=1e-5,flk=.3") &
wait; echo ferdig > natt/cpu3.ferdig
