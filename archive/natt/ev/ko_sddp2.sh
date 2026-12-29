export CORES=F0 FP_FRI=1
while ! ls kutt/ev/W6600_slutt.npz >/dev/null 2>&1; do sleep 10; done; sleep 15
T4=kutt/evk/n16_3x3x3x3_lang_slutt.npz; T3=kutt/evk/n16_3x5x3_lang_slutt.npz
SK="M=32,tider=(2400,)" python -u ev_kas.py sddp 16 3x5x3x3 4 5000 3600 fin $T4 > natt/ev/sddp_n16_3533_fin.log 2>&1; echo "ferdig 3x5x3x3"
SK="M=32,friske=0,nstopp=0" python -u ev_kas.py sddp 16 3x3x3x3 4 5000 3600 lang3600 $T4 > natt/ev/sddp_n16_3333_3600.log 2>&1; echo "ferdig 3x3x3x3"
SK="M=32,tider=(2400,)" python -u ev_kas.py sddp 16 5x5x3 4 5000 3600 fin $T3 > natt/ev/sddp_n16_553_fin.log 2>&1; echo "ferdig 5x5x3"
SK="M=32,friske=0,nstopp=0" python -u ev_kas.py sddp 16 3x5x3 4 5000 3600 lang3600 $T3 > natt/ev/sddp_n16_353_3600.log 2>&1; echo "ferdig 3x5x3"
