export FP_FRI=1
while ! ls kutt/evk/n16_3x5x3_lang3600_slutt.npz >/dev/null 2>&1; do sleep 5; done; sleep 5
# samme maskinvare: PINN paa de samme fire kjernene som SDDP
for t in 60 300; do DEV=cpu CORES=F0 python -u ev.py tren $t 0,1,2 28 cpu4 > natt/ev/tren_cpu4_$t.log 2>&1; done
CORES=F0 SK="M=96,seed=3,friske=0,nstopp=0,varm='kutt/ev/W6600_slutt.npz',tider=(9000,)" python -u ev.py sddp 3x5x5 52 4 5000 13200 X13200 > natt/ev/sddp_X13200.log 2>&1
CORES=F0 SK="M=32,tider=(1200,)" python -u ev_kas.py sddp 32 5 8 5000 2700 lang > natt/ev/sddp_n32.log 2>&1
echo FERDIG
