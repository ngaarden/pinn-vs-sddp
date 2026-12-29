cd "$(dirname "$0")"; export CORES=F0 FP_BETA=0,0 FP_UT=kutt/fp0/
python fp_eksport.py par 1 5 60 48 900 > natt/fp/b0_par_d1.log 2>&1; python fp_eksport.py par 2 3x7 60 48 900 > natt/fp/b0_par_d2.log 2>&1; echo par > natt/fp/b0.ferdig
