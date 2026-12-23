cd "$(dirname "$0")"; until grep -q helt natt/fp/fri.ferdig; do sleep 1; done
export CORES=F0; FP_FRI=1 python - <<'P' > natt/fp/fri_d1_sv250.log 2>&1
import fp_sddpcpu as SC
from fp_eksport import lag
if __name__=='__main__': SC.lag(lag('par',1,(5,)),250,48,log=50,lagre='kutt/fpr/par_n4_d1_5_%s.json',ved=(250,),maks=110)
P
echo d1sv250 >> natt/fp/fri.ferdig
