cd /home/stoch/Desktop/pinn_vs_sddp_v2
for s in 0 3 4 2; do SA=$((s+1)) ~/venvs/sciml/bin/python v2/experiments/c_adj.py nett/ev/t60_w28dir_s$s.npy adjS$s 6 768 6 300000 > v2/logs/c_adjS$s.log 2>&1; done
