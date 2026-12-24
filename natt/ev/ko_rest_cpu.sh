# resten av CPU-jobbene (24.12). Maks fire kjerner. Kjoer: bash natt/ev/ko_rest_cpu.sh
export FP_FRI=1
for t in 60 300; do DEV=cpu CORES=F0 python -u ev.py tren $t 3,4 28 cpu4 > natt/ev/tren_cpu4b_$t.log 2>&1; done; echo "cpu4 ferdig $(date)"
CORES=08 SK="M=32" python -u ev_kas.py sddp 4 5x3x3x3 4 5000 2500 full > natt/ev/lat4_5333.log 2>&1 &
sleep 60; DEV=cpu CORES=04 python -u ev.py tren 240 0,1,2,3,4 28 cpu1 > natt/ev/tren_cpu1_240.log 2>&1; echo "cpu1 ferdig $(date)"
wait
CORES=F0 SK="M=32,tider=(1200,)" python -u ev_kas.py sddp 16 5 8 5000 2700 lang > natt/ev/sddp_n16_d1.log 2>&1; echo "n16 d1 ferdig $(date)"
echo "CPU ALT FERDIG $(date)"
