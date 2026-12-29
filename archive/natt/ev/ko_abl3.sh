export FP_FRI=1 FP_EKS=3 CORES=03 KUTT=kutt/evk/n16_3x5x3_lang_slutt.npz
TYPER=sddp python -u ablasjon.py 16x3 $KUTT natt/ev/kas_n16_d3.json 60 0,1,2 > natt/ev/abl_16x3_start.log 2>&1
for s in .003 .01; do SPR=$s SIG=.0003 LR=.5 ANT=3 python -u direkte.py 16x3 "nett/abl_16x3_sddp_s*.npy" 20 abl_sddp$s > natt/ev/abl_16x3_sddp$s.log 2>&1; done
echo FERDIG
