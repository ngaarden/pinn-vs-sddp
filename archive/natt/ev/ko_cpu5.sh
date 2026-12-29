export FP_FRI=1
while ! ls kutt/evk/n32_5_lang_slutt.npz >/dev/null 2>&1; do sleep 5; done; sleep 5
for t in 60 300; do DEV=cpu CORES=F0 python -u ev.py tren $t 3,4 28 cpu4 > natt/ev/tren_cpu4b_$t.log 2>&1; done
echo FERDIG
