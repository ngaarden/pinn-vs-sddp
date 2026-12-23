# ALLE GPU-jobber i ett loep, en om gangen
cd "$(dirname "$0")"; export CORES=03 FP_FRI=1; L=natt/fp/natt_gpu.log; : > $L
python fp_skal.py par 4 8 3 6 5 7 >> natt/fp/skal.log 2>&1
python fp_tren_n.py 4,1,5 8,1,5 4,2,5 8,2,5 16,1,5 32,1,5 >> $L 2>&1
dom(){ until grep -q "par n$1 d$2 $3 " natt/fp/natt.ferdig; do sleep 2; done; FP_EKS=3 python fp_dom3.py $1 $2 "$(ls kutt/fpr/par_n$1_d$2_$3_250.json kutt/fpr/par_n$1_d$2_$3_slutt.json 2>/dev/null | head -1)" "nett/fpr/P$1_d$2_s*.npy" >> $L 2>&1; }
dom 4 1 5; dom 8 1 5; dom 4 2 3x3; dom 16 1 5
python fp_skal.py kas 1 2 4 8 >> natt/fp/skal.log 2>&1
dom 8 2 3x3; dom 32 1 5
echo HELT_FERDIG >> $L
