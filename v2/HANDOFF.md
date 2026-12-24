# Overlevering

Branch `v2-matte`. v1-filene er uendret. Les `RESULTS.md`, så `RESEARCH_LOG.md`.

## Status 24.12.2026 kveld
Dommen mot `Y13200` og skaleringen til n = 16 og n = 32 er gjort, se `V2_SKALERING.md`. Punktet under er historikk. Frø 89 og 97 er brukt opp på alle systemer. Bare låst frø 99 gjenstår.

## Tidligere neste steg (gjort): dom mot W6600 på PC #1
Krever `kutt/ev/W6600_slutt.npz`. Dommeren er prøvekjørt her med et kort lokalt kutt, men ikke på Windows.
```powershell
python v2/experiments/dom_mot_sddp.py kutt/ev/W6600_slutt.npz 71,73 1024
```
Den bruker tunede SDDP-parametre fra `natt/ev/par_W6600.json`, LA=-3, og W6600 som restvannverdi for alle. Se tabellen «MOT TUNET SDDP». Forventet: s1 +0,068 %, eW1-3 ca. +0,089 til +0,092 %, blandingen ca. +0,092 %.

Uavhengig kontroll med v1 sin egen dommer (de brede nettene uten E):
```powershell
$env:FP_FRI="1"; $env:FP_EKS="3"; $env:BRUKPAR="_W6600"; $env:KUNSIM="1"; $env:MERKE="_v3W"; python ev_dom.py "v2/nett/v3W_w56_s*.npy"
```
Døm også mot `Y13200` når den er tunet. Det er den sterkeste SDDP-en, og den er aldri dømt.

## Linux/GTX 960
`v2/plattform.py` må importeres først; den oversetter DLL-navn, bygger C++ som .so og kompilerer CUDA for sm_52. Python: `~/venvs/sciml/bin/python`. QP-løseren ligger i `v2/bygg/qpenv` (`uv venv`, så `numpy scipy clarabel`). Samme frø gir andre baner enn på PC #1.

## Gjenta
```bash
python v2/sddp_kjor.py 3x3x5 10 1e9 prove96 96 0 - 8 8 5          # restvannverdi, 77 s
python v2/experiments/c_adj.py START.npy ut 3                      # grov fase, kappa=1
KAP=.97 python v2/experiments/c_adj.py v2/checkpoints/ut_it2.npy ut2 4 1024 6 400000
python v2/experiments/evaluer.py 7 1024 merke s1=... navn=fil.npy  # vekter velges bare på frø 7
```
Treneren bruker nå eksakt gradient (KAP=.99). Runde 1 brukte den frosne varianten, se commit 5caa020. Kommandoene bak hvert nett står i `logs/ko_fro.sh`, `logs/ko_kap.sh`, `logs/ko_brede.sh` og loggen. Bredt nett: `konkat.union` av to smale, så `HW=56 KAP=.95`.

## Filer
`motor.py` simulator med Gram-matrise · `blanding.py` simpleks-QP · `adjungert.py` trening · `konkat.py` union/utvidelse · `experiments/e_korr.py` E · `experiments/g_adaptiv.py` G · `experiments/h_*.py` øvre grense · `nett/` ferdige nett.

Frø 7, 71, 73, 79, 83, 89 og 97 er brukt. Nye metoder trenger nye kontrollfrø.
