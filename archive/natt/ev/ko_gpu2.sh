export FP_FRI=1 FP_EKS=3 CORES=03
while pgrep -f ko_abl.sh >/dev/null 2>&1 || ! grep -q "beholder" natt/ev/abl_ev_tilf.log 2>/dev/null; do sleep 5; done; sleep 8
for d in 3 4; do python -u ev_kas.py tren 16 $d 60 3,4 > natt/ev/ekstra_tren_d$d.log 2>&1; DK="N=8192,tau=.01,lmin=1e-5,vakt=2." python -u dbell_fler.py 16 $d "nett/evk/n16_d${d}_t60_w28_s[34].npy" 60 > natt/ev/ekstra_dbell_d$d.log 2>&1; done
KUTT=kutt/evk/n16_3x5x3_lang_slutt.npz SIG=.0003 LR=.5 ANT=2 python -u direkte.py 16x3 "nett/evk/b_n16_d3_t60_w28_s[34].npy" 20 v > natt/ev/ekstra_direkte_d3.log 2>&1
KUTT=kutt/evk/n16_3x3x3x3_lang_t1200.npz SIG=.0003 LR=.5 ANT=2 python -u direkte.py 16x4 "nett/evk/b_n16_d4_t60_w28_s[34].npy" 20 v > natt/ev/ekstra_direkte_d4.log 2>&1
TYPER=sddp python -u ablasjon.py 16x3 kutt/evk/n16_3x5x3_lang_slutt.npz natt/ev/kas_n16_d3.json 60 0,1,2 > natt/ev/abl_16x3_start.log 2>&1
for s in .003 .01; do KUTT=kutt/evk/n16_3x5x3_lang_slutt.npz SPR=$s SIG=.0003 LR=.5 ANT=3 python -u direkte.py 16x3 "nett/abl_16x3_sddp_s*.npy" 20 abl_sddp$s > natt/ev/abl_16x3_sddp$s.log 2>&1; done
echo FERDIG
