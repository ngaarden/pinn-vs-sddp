# En GPU-jobb om gangen: tar linje for linje fra natt/gpuko.txt (kan fylles paa underveis). Linjen "slutt" avslutter.
cd "$(dirname "$0")";export CORES=03;i=1
while pgrep -f natt_pinn1.sh >/dev/null 2>&1 || [ ! -f natt/pinn1.ferdig ]; do sleep 3; done
while true; do l=$(sed -n "${i}p" natt/gpuko.txt); if [ -z "$l" ]; then sleep 3; continue; fi; [ "$l" = slutt ] && break
echo "### $(date +%H:%M:%S) $l" >> natt/gpuko.log; eval "$l" </dev/null >> natt/gpuko.log 2>&1; echo "### ferdig $i $(date +%H:%M:%S)" >> natt/gpuko.log; i=$((i+1)); done
