export FP_FRI=1; vent(){ while ! ls "$@" >/dev/null 2>&1; do sleep 10; done; sleep 8; }
vent kutt/evk/n4_5x3x3x3_full_slutt.npz nett/ev/t240_w28cpu1_s4.npy
CORES=F0 SK="M=32,tider=(1200,)" python -u ev_kas.py sddp 16 5 8 5000 2700 lang > natt/ev/sddp_n16_d1.log 2>&1; echo "n16 d1 ferdig $(date)"
