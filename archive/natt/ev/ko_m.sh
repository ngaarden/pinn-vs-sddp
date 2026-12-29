export FP_FRI=1
python - <<'P'
import os
P
cat > natt/ev/sterk.py <<'P'
import sys;sys.path.insert(0,'.')
import cpu
from ev import modell,ev_sy
import ev_sddp as SC
M,sek,me=int(sys.argv[1]),float(sys.argv[2]),sys.argv[3];SC.lag(modell(ev_sy(),(3,1,3),52,4),100000,M=M,Jm=1024,gen=int(sys.argv[4]),log=20,lagre='kutt/ev/st_%s_%%s.npz'%me,maks=sek,tider=(100,300))
P
CORES=08 python -u natt/ev/sterk.py 48 900 M48 20 > natt/ev/st_M48.log 2>&1 &
CORES=04 python -u natt/ev/sterk.py 256 900 M256 20 > natt/ev/st_M256.log 2>&1 &
wait; echo FERDIG
