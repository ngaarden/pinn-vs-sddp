# samledom paa 71/73 for systemene som manglet, og en-kjernes CPU-nett. Kjoeres etter ko_rest_gpu.sh
export FP_FRI=1 FP_EKS=3 CORES=03
python -u laast_sluttest.py kontroll "Sira-Kvina" "n=16, 1 faktor" "n=32, 1 faktor" > natt/ev/slutt_kontroll_b.log 2>&1; echo "kontroll kode $? $(date)"
BRUKPAR=_Y13200 KUNSIM=1 MERKE=_cpu1 python -u ev_dom.py "nett/ev/t240_w28cpu1_s*.npy" > natt/ev/domH_cpu1.log 2>&1; echo "cpu1 kode $? $(date)"
