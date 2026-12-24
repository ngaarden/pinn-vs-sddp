export FP_FRI=1 FP_EKS=3 CORES=03 SIG=.0003 LR=.5
for s in .0015 .005 .015; do SPR=$s ANT=3 python -u direkte.py ev "nett/abl_ev_sddp_s*.npy" 20 abl_sddp$s > natt/ev/abl_ev_sddp$s.log 2>&1; done
for s in .005 .05 .3; do SPR=$s ANT=1 python -u direkte.py ev "nett/abl_ev_regel_s*.npy" 60 abl_regel$s > natt/ev/abl_ev_regel$s.log 2>&1; done
SPR=.3 ANT=1 python -u direkte.py ev "nett/abl_ev_tilf_s*.npy" 60 abl_tilf > natt/ev/abl_ev_tilf.log 2>&1
echo FERDIG
