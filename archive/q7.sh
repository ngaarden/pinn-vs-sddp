export FP_FRI=1 CORES=03 FP_EKS=3
until [ $(grep -c "my=" natt/fp/ekte_dt.log 2>/dev/null) -ge 2 ]; do sleep 1; done; sleep 2
GEN=4 MERKE=_t90 python kas_dom.py 4 "nett/fp8/kas4_d1_t90_s1*.npy" kutt/kasL/kas_n4_d1_5_800.json > natt/fp/kasdom_n4_t90.log 2>&1
