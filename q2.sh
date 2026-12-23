export FP_FRI=1 CORES=03
python dual_stram.py kas 4 nett/fp8/kas4_d1_t90_s10.npy 100 nett/dual_kas4.npy > natt/fp/dual_kas4.log 2>&1
python dual_stram.py par 4 nett/fp8/par4_d1_t60_s10.npy 60 nett/dual_par4.npy > natt/fp/dual_par4.log 2>&1
python dual_stram.py par 1 nett/dual_par1_pol.npy 40 > natt/fp/dual_par1.log 2>&1
echo Q2 > natt/fp/q2.ferdig
