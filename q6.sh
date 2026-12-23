export FP_FRI=1 CORES=03 FP_EKS=3
until [ -f natt/fp/q5.ferdig ]; do sleep 1; done
for m in 365 1460; do python ekte_dt.py "nett/ekte_t*_w28_s*.npy" kutt/ekte/sk_3x3_400.json $m; done > natt/fp/ekte_dt.log 2>&1
