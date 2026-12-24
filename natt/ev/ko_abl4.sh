export FP_FRI=1 FP_EKS=3 CORES=03 KUTT=kutt/evk/n16_3x5x3_lang_slutt.npz
while ! grep -q "^froe 7: etter" natt/ev/dbell_kas32.log 2>/dev/null; do sleep 5; done; sleep 8
SPR=.01 SIG=.0003 LR=.5 ANT=3 python -u direkte.py 16x3 "nett/abl_16x3_sddp_s*.npy" 60 abl_sddp60r > natt/ev/abl_16x3_60r.log 2>&1
echo FERDIG
