cd "$(dirname "$0")"; export CORES=F0
python fp_eksport.py kas 4 3x3x3x3 40 48 400 > natt/fp/sddp_kas_d4_3x3x3x3.log 2>&1; echo kas4 >> natt/fp/ko5.ferdig
