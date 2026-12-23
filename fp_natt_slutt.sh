cd "$(dirname "$0")"; export CORES=03 FP_FRI=1 FP_EKS=3; L=natt/fp/natt_d46.log; : > $L
until grep -qx HELT_FERDIG natt/fp/natt_gpu.log; do sleep 3; done
N(){ echo nett/fp8/par4_d$1_t10_s0.npy,nett/fp8/par4_d$1_t10_s1.npy,nett/fp8/par4_d$1_t10_s2.npy; }
GEN=4 python fp_dom2.py par 4 nivaa_d4 $(N 4) kutt/fpr/par_n4_d4_3x3x3x3_40.json,kutt/fpr/par_n4_d4_2x2x2x2_40.json,kutt/fpr/par_n4_d4_2x2x2x2_60.json >> $L 2>&1
GEN=4 python fp_dom2.py par 6 nivaa_d6 $(N 6) kutt/fpr/par_n4_d6_2x2x2x2x2x2_60.json >> $L 2>&1
echo ALT_FERDIG >> $L; echo 0.5 > natt/brems.txt
