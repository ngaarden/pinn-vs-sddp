cd "$(dirname "$0")"
until grep -q slutt natt/fp/sddp.ferdig; do sleep 2; done
export CORES=F0
for k in par kas; do python fp_eksport.py $k 1 5 60 48 900 > natt/fp/sddp_${k}_d1_5.log 2>&1; done
echo d1 >> natt/fp/sddp.ferdig
bash fp_fast.sh $1
