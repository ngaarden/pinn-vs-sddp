cd "$(dirname "$0")";export CORES=40 DEV=cpu
S="N0=2048,N1=4096,E=4096,lslutt=1e-5"
python -u ntren.py par 4 cpu60 0,1,2 "sek=60,$S"; python -u ntren.py kas 4 cpu60 0,1,2 "sek=60,$S"
python -u ntren.py par 4 cpu180 0,1,2 "sek=180,$S"; python -u ntren.py kas 4 cpu180 0,1,2 "sek=180,$S"
python -u ntren.py par 8 cpu180 0,1,2 "sek=180,$S"; python -u ntren.py kas 8 cpu400 0,1,2 "sek=400,N0=4096,N1=6144,E=4096,lslutt=1e-5"
echo ferdig > natt/cpu2.ferdig
