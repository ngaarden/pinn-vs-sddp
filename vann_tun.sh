# ett GPU-program om gangen: vent til vann.py er ferdig
sleep 15; until ! powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \"name='python.exe'\").CommandLine" | grep -q "vann.py"; do sleep 3; done; sleep 3
until ! powershell -NoProfile -Command "(Get-CimInstance Win32_Process -Filter \"name='python.exe'\").CommandLine" | grep -q "vann.py"; do sleep 3; done
export FP_FRI=1 FP_EKS=3 CORES=03 VANN=4 KUNSIM=1 GEN=12 MERKE=_betalt; python ekte_dom.py "nett/ekte_t*_w28_s*.npy" kutt/ekte/sk_3x3_400.json > natt/fp/ekte_dom_betalt.log 2>&1
