export FP_FRI=1
while ! ls kutt/evk/n4_5x3x3x3_full_slutt.npz >/dev/null 2>&1; do sleep 5; done; sleep 4
DEV=cpu CORES=08 python -u ev.py tren 240 0,1,2 28 cpu1 > natt/ev/tren_cpu1_240.log 2>&1
echo FERDIG
