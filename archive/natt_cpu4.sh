cd "$(dirname "$0")";export DEV=cpu
(CORES=80 python -u ntren.py par 4 cpu30 0,1,2,3,4 "sek=30,N0=2048,N1=4096,E=4096,lslutt=1e-5"; CORES=80 python -u ntren.py par 8 cpu90 0,1,2,3,4 "sek=90,N0=3072,N1=4096,E=4096,lslutt=1e-5") &
CORES=40 python -u ntren.py kas 4 cpuV200 0,1,2,3,4 "sek=200,N0=4096,N1=4096,E=6144,lslutt=1e-5,vakt=4." &
wait; echo ferdig > natt/cpu4.ferdig
