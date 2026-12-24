export FP_FRI=1 FP_EKS=3 CORES=03
while ! grep -q "beholder" natt/ev/abl_16x3_sddp.01.log 2>/dev/null || [ $(grep -c beholder natt/ev/abl_16x3_sddp.01.log) -lt 3 ] || [ ! -f kutt/ev/W6600_slutt.npz ]; do sleep 5; done; sleep 10
MERKE=_W6600 python -u ev_dom.py "nett/ev/t60_w28dirv_s*.npy" kutt/ev/V355_slutt.npz kutt/ev/W6600_slutt.npz > natt/ev/domH_W6600.log 2>&1
MERKE=_W6600dir BRUKPAR=_W6600 KUNSIM=1 python -u ev_dom.py "nett/ev/t60_w28dir_s*.npy" > natt/ev/domH_W6600dir.log 2>&1
echo FERDIG
