# PINN mot tunet SDDP for vannkraft

En periodisk HJB-PINN og en egen, rask SDDP løser samme vannkraftproblem og dømmes av samme simulator på samme tilfeldige tall.

- **Resultater og forbehold:** [PUBLISERING_KLAR.md](PUBLISERING_KLAR.md)
- **Regler skrevet før kjøringene:** [FORHAANDSPLAN.md](FORHAANDSPLAN.md)
- **Tidligere arbeid:** [LITTERATUR.md](LITTERATUR.md)

De andre rapportene (`NATT_RAPPORT.md`, `KASKADE.md`, `PRISFAKTOR_*.md`, `RASK_SDDP.md`, `STERKERE_SDDP.md`, `OPPSUMMERING.md`) er historikk. Tallene der er erstattet og skal ikke siteres.

## Kjøre selv

Repoet kjører alene. Krever Windows, NVIDIA-kort, `g++` i PATH (MSYS2 ucrt64), og Python med `torch` (CUDA), `jax`, `numpy` og `scipy`. C++-kjernene og CUDA-koden bygges ved første kjøring.

```powershell
python bygg.py
```

```powershell
python test_frittstaaende.py
```

SDDP-kuttene (`kutt/`, flere GB) ligger ikke i git. De må regnes ut på nytt før dommen kan kjøres, se `natt/ev/ko_*.sh` for nøyaktige kommandoer. `sha256` for kuttfilene som ble brukt, står i `natt/ev/slutt_kontroll.json`.

| Fil | Innhold |
|---|---|
| `fp_sim.cu`, `fp_vegg.h`, `fp_gpuk.py` | Simulator, vannbalanse, HJB-likning og felles dommer |
| `ev_sddp.py`, `ekte_sddpkjerne.cpp`, `ev_sddpkjerne.cpp` | SDDP |
| `ev.py`, `ekte_vaer.py`, `ekte_data.py` | Sira–Kvina-modellen og kalibreringen |
| `fp_gnk.py`, `dbell.py`, `direkte.py` | Trening, diskret Bellman og finpuss på inntekt |
| `hale.py`, `ev_dom.py`, `ev_kas.py`, `kas_kontroll.py` | Restvannverdi, tuning og dom |
| `laast_sluttest.py` | Samledommer uten tuning. Låst test på 101 og 103 kan bare kjøres én gang |
| `floquet/` | Liten, uendret kopi av systemdefinisjonen fra det eldre prosjektet |

Skriptene `gamle_nett.py`, `kryss.py`, `judge.py`, `tun_alle.py`, `gpuk_test.py`, `ekte_se.py` og `kask_fasit.py` leser filer fra det eldre prosjektet og er bare historikk. Ingen tall i rapporten bygger på dem.

## Datakilder

Tilsig: NVE, 2026-seriene (Jogla, Gjuvvatn, Årdal). Kraftverk: NVEs vannkraftdatabase. Priser: Energinet, NO2. Utdraget som trengs, ligger i `data_ekte/raa/`.
