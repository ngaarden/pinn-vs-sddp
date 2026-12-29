cd "$(dirname "$0")"; until grep -q slutt natt/fp/fri.ferdig; do sleep 1; done
export CORES=F0; FP_FRI=1 FP_UT=kutt/fpr/ python - <<'P' > natt/fp/fri_sv200.log 2>&1
import fp_sddpcpu as SC
from fp_eksport import lag
if __name__=='__main__': SC.lag(lag('par',2,(3,3)),200,48,log=20,lagre='kutt/fpr/par_n4_d2_3x3_%s.json',ved=(60,200),maks=110)
P
echo sv200 >> natt/fp/fri.ferdig
for a in "3 100" "4 100"; do timeout 130 $1 fp_fast.py $a 4 90 2>&1 | grep noder >> natt/fp/fast90.log; done
echo helt >> natt/fp/fri.ferdig
