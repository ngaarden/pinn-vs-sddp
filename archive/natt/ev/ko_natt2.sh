# hoeyst fire kjerner om gangen, alt i rekkefoelge
export FP_FRI=1
CORES=F0 SK="M=96,seed=4,friske=0,nstopp=0,varm='kutt/ev/X13200_t9000.npz'" python -u ev.py sddp 3x5x5 52 4 5000 13200 Y13200 > natt/ev/sddp_Y13200.log 2>&1; echo "ev ferdig $(date)"
CORES=F0 SK="M=32,tider=(1200,)" python -u ev_kas.py sddp 32 5 8 5000 2700 lang > natt/ev/sddp_n32.log 2>&1; echo "n32 ferdig $(date)"
for t in 60 300; do DEV=cpu CORES=F0 python -u ev.py tren $t 3,4 28 cpu4 > natt/ev/tren_cpu4b_$t.log 2>&1; done; echo "cpu4 ferdig $(date)"
CORES=08 SK="M=32" python -u ev_kas.py sddp 4 5x3x3x3 4 5000 2500 full > natt/ev/lat4_5333.log 2>&1 &
sleep 60; DEV=cpu CORES=04 python -u ev.py tren 240 0,1,2,3,4 28 cpu1 > natt/ev/tren_cpu1_240.log 2>&1; echo "cpu1 ferdig $(date)"
wait; echo "ALT FERDIG $(date)"
