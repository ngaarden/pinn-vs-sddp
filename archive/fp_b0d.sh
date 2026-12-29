cd "$(dirname "$0")"; export CORES=F0 FP_BETA=0,0
python fp_b0d.py M192 60 192 20 200 8 8 > natt/fp/diag_M192.log 2>&1; echo M192 >> natt/fp/diag.ferdig
python fp_b0d.py sv250 250 48 20 150 8 8 > natt/fp/diag_sv250.log 2>&1; echo sv250 >> natt/fp/diag.ferdig
