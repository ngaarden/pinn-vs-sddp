# Overlevering

Branch `v2-matte`. v1-filene er uendret. Les `RESULTS.md`, så `RESEARCH_LOG.md`.

## Viktigste neste steg: dom mot W6600 på PC #1
Krever `kutt/ev/W6600_slutt.npz`. Bruker v1 sin egen dommer og ferdig tunede SDDP-parametre (frø 71/73). Ikke prøvekjørt, siden kuttene mangler her.
```powershell
$env:FP_FRI="1"; $env:FP_EKS="3"; $env:BRUKPAR="_W6600"; $env:KUNSIM="1"; $env:MERKE="_v2W"; python ev_dom.py "v2/nett/v2W_w56_s*.npy"
$env:MERKE="_v2S"; python ev_dom.py "v2/nett/v2S_w28_s*.npy"
```
Forventet: v2W ca. +0,089 %, v2S i snitt ca. +0,082 %. Døm også mot `Y13200` når den er tunet.

## Linux/GTX 960
`v2/plattform.py` må importeres først; den oversetter DLL-navn, bygger C++ som .so og kompilerer CUDA for sm_52. Python: `~/venvs/sciml/bin/python`. QP-løseren ligger i `v2/bygg/qpenv` (`uv venv`, så `numpy scipy clarabel`). Samme frø gir andre baner enn på PC #1.

## Gjenta
```bash
python v2/sddp_kjor.py 3x3x5 10 1e9 prove96 96 0 - 8 8 5          # restvannverdi, 77 s
python v2/experiments/c_adj.py START.npy ut 3                      # grov fase, kappa=1
KAP=.97 python v2/experiments/c_adj.py v2/checkpoints/ut_it2.npy ut2 4 1024 6 400000
python v2/experiments/evaluer.py 7 1024 merke s1=... navn=fil.npy  # vekter velges bare på frø 7
```
Kommandoene bak hvert nett står i `logs/ko_fro.sh`, `logs/ko_kap.sh` og loggen. Bredt nett: `konkat.union` av to smale, så `HW=56 KAP=.95`.

## Filer
`motor.py` simulator med Gram-matrise · `blanding.py` simpleks-QP · `adjungert.py` trening · `konkat.py` union/utvidelse · `experiments/h_*.py` øvre grense · `nett/` ferdige nett.

Frø 7, 71 og 73 er brukt, og nå også 79 og 83. Nye metoder trenger nye kontrollfrø.
