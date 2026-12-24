# samme oppsett som nattens dom: LS=1 GEN=8 PT=256 PD=1024
export FP_FRI=1 FP_EKS=3 CORES=03 LS=1 GEN=8 PT=256 PD=1024 MERKE=_fin
E=kutt/evk
python -u ev_kas.py dom 16 4 "nett/direkte_kas16x4_v_s*.npy;nett/evk/b_n16_d4_t60_w28_s*.npy" $E/n16_3x3x3x3_lang3600_slutt.npz $E/n16_3x3x3x3_lang_slutt.npz $E/n16_3x5x3x3_fin_slutt.npz > natt/ev/dom_n16_d4_fin.log 2>&1; echo "d4 ferdig"
python -u ev_kas.py dom 16 3 "nett/direkte_kas16x3_v_s*.npy;nett/evk/b_n16_d3_t60_w28_s*.npy;nett/direkte_kas16x3_abl_sddp60r_s*.npy" $E/n16_3x5x3_lang3600_slutt.npz $E/n16_3x5x3_lang_slutt.npz $E/n16_5x5x3_fin_slutt.npz > natt/ev/dom_n16_d3_fin.log 2>&1; echo "d3 ferdig"
