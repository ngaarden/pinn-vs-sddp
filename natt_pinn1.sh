cd "$(dirname "$0")";export CORES=03
python -u ntren.py kas 8 A 0,1,2,3,4 "sek=20,N0=4096,N1=6144,lslutt=1e-5"
python -u ntren.py kas 8 B 0,1,2,3,4 "sek=60,N0=4096,N1=12288,lslutt=1e-5"
python -u ntren.py kas 16 A 0,1,2,3,4 "sek=40,N0=4096,N1=6144,lslutt=1e-5,adv=3"
