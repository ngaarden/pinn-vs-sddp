export FP_FRI=1 CORES=03
python dual_bred.py kas 4 nett/fp8/kas4_d1_t90_s10.npy 48 45 80 > natt/fp/dual_kas4.log 2>&1
python dual_bred.py par 4 nett/fp8/par4_d1_t60_s10.npy 48 30 60 > natt/fp/dual_par4.log 2>&1
python dual_bred.py par 1 nett/dual_par1_pol.npy 40 15 30 > natt/fp/dual_par1.log 2>&1
