cd /home/stoch/Desktop/pinn_vs_sddp_v2; PY=~/venvs/sciml/bin/python; C=v2/checkpoints
for s in 0 3 4 2; do SA=$((20+s)) KAP=.97 $PY v2/experiments/c_adj.py $C/adjS${s}_it5.npy kapS$s 4 1024 6 400000 > v2/logs/c_kapS$s.log 2>&1; done
SA=21 KAP=.97 $PY v2/experiments/c_adj.py $C/adjK97_it2.npy kapS1 3 1024 6 400000 > v2/logs/c_kapS1.log 2>&1
HW=56 SA=30 KAP=.95 LAMS="(1e-3,1e-2,1e-1)" $PY v2/experiments/c_adj.py $C/adjW_HW56_it0.npy kapW_HW56 3 1024 6 240000 > v2/logs/c_kapW.log 2>&1
