export FP_FRI=1 CORES=03 FP_EKS=3
until [ -f natt/fp/q3.ferdig ]; do sleep 1; done
python ekte_test.py gpu nett/ekte_t20_w28_s0.npy > natt/fp/ekte_test.log 2>&1
GEN=5 MERKE=_dag python ekte_dom.py "nett/ekte_t*_w28_s*.npy" kutt/ekte/sk_3x3_125.json kutt/ekte/sk_3x3_400.json > natt/fp/ekte_dom.log 2>&1
echo Q4 > natt/fp/q4.ferdig
until [ $(date +%H%M) -ge 2057 ] || [ -f natt/fp/n16.klar ]; do sleep 1; done
