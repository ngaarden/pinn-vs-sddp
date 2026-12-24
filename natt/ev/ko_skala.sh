export FP_FRI=1 FP_EKS=3 CORES=03
while ! grep -q "^[0-9]* s$" natt/ev/domH_W6600dir.log 2>/dev/null; do sleep 5; done; sleep 8
# samme oppskrift som n=16 (merke T)
for n in 8 32; do DK="N=$([ $n = 8 ] && echo 12288 || echo 8192),tau=.01,lmin=1e-5,vakt=2." python -u dbell_fler.py $n 1 "nett/kas${n}_P_s*.npy" 40 > natt/ev/dbell_kas$n.log 2>&1; done
echo FERDIG
