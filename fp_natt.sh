cd "$(dirname "$0")"; export CORES=F0 FP_FRI=1 FP_UT=kutt/fpr/; : > natt/fp/natt.ferdig
kj(){ FP_N=$1 python fp_eksport.py par $2 $3 $4 48 $5 > natt/fp/natt_par_n$1_d$2_$3.log 2>&1; echo "par n$1 d$2 $3 $(date +%H:%M:%S)" >> natt/fp/natt.ferdig; }
kj 4 1 5 250 900; kj 8 1 5 250 1200; kj 4 4 2x2x2x2 60 400; kj 4 6 2x2x2x2x2x2 60 700; kj 4 2 3x3 250 900; kj 16 1 5 250 1800; kj 8 2 3x3 250 1500; kj 32 1 5 250 4200
echo slutt >> natt/fp/natt.ferdig
