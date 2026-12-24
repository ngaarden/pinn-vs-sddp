cd /home/stoch/Desktop/pinn_vs_sddp_v2; PY=~/venvs/sciml/bin/python; C=v2/checkpoints
$PY - <<'P'
import sys;sys.path.insert(0,'v2')
from konkat import *
C='v2/checkpoints/';L=lambda f:les(f)
np.save(C+'W2start_HW56.npy',flat(union([L(C+'v2_S0.npy'),L(C+'v2_S4.npy')],[.5,.5])))
np.save(C+'W3start_HW56.npy',flat(union([L(C+'v2_S2.npy'),L(C+'v2_S3.npy')],[.5,.5])))
np.save(C+'v1union_HW56.npy',flat(union([L('nett/ev/t60_w28dir_s1.npy'),L('nett/ev/t60_w28dir_s0.npy')],[.6,.4])))
P
export KAP=.99 HW=56
for k in 2 3; do SA=$((60+k)) LAMS="(1e-3,1e-2,1e-1)" $PY v2/experiments/c_adj.py $C/W${k}start_HW56.npy eksW${k}_HW56 4 1024 6 240000 > v2/logs/c_eksW$k.log 2>&1; done
SA=5 $PY v2/experiments/e_korr.py $C/v1union_HW56.npy e_v1union 2 > v2/logs/e_v1union.log 2>&1
for k in 2 3; do SA=$((6+k)) $PY v2/experiments/e_korr.py $C/eksW${k}_HW56_it3.npy e_W$k 2 > v2/logs/e_W$k.log 2>&1; done
echo ferdig
