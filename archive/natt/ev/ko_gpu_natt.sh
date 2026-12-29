# tuning paa froe 7, parametrene lagres
export FP_FRI=1 FP_EKS=3 CORES=03 MERKE=_frys FROE=71 GEN=6 PD=256
PT=512 python -u kas_kontroll.py 8 "nett/b_kas8_P_s*.npy;nett/kas8_P_s*.npy" kutt/evk/n8_5_lang_slutt.npz > natt/ev/frys_n8.log 2>&1; echo "n8 $(date)"
PT=768 python -u kas_kontroll.py 4 "nett/dbell_kas4_P_s*.npy;nett/kas4_P_s*.npy" kutt/kasL/kas_n4_d1_5_800.json > natt/ev/frys_n4.log 2>&1; echo "n4 $(date)"
