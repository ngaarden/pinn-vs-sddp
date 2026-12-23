# etter q2: dom kaskade n=4, trening Sira-Kvina
export FP_FRI=1 CORES=03
until [ -f natt/fp/q2.ferdig ]; do sleep 1; done
FP_EKS=3 GEN=6 TO=1 python kas_dom.py 4 "nett/fp/kas4_d1_t20_s*.npy;nett/kas4_P_s*.npy;nett/kas4_PP_s*.npy" kutt/kasL/kas_n4_d1_5_250.json kutt/kasL/kas_n4_d1_5_500.json kutt/kasL/kas_n4_d1_5_800.json > natt/fp/kasdom_n4.log 2>&1
python ekte.py tren 20 0,1 > natt/fp/ekte_tren20.log 2>&1
python ekte.py tren 60 0 > natt/fp/ekte_tren60.log 2>&1
echo Q3 > natt/fp/q3.ferdig
