> **Oppdatert 2026-12-22:** nyeste og gjeldende tall står i `NATT_RAPPORT.md`. Resultatene her er mot SDDP.jl; den nye sammenligningen er mot den sterkere C++-koden.

# PINN mot tunet SDDP: oppsummering (21.12.2026)

**Rent PINN slår SDDP.jl som er tunet med 7 parametere, ved både 4 og 8 magasiner, for alle treningsfrø.**
Gevinsten er liten, men statistisk klar. Samtidig viser testene at den *gamle* gevinsten i repoet skyldtes simulatoren.

## Hovedresultat

Diskontert verdi over 40 år, parvis test, frø 31, 37 og 47 (1152 baner). Frøene er ikke brukt til tuning eller valg. Testfrø 99 er ikke rørt.

| | 4 magasiner | 8 magasiner |
|---|---|---|
| Utunet SDDP mot tunet SDDP | −0,186 % | −0,349 % |
| **PINN mot tunet SDDP** | **+0,070 til +0,078 %** (5 av 5 frø) | **+0,094 til +0,100 %** (3 av 3 frø) |
| **PINN trent helt uten SDDP, mot tunet SDDP** | **+0,078 og +0,079 %** (2 av 2 frø) | **+0,098 og +0,104 %** (2 av 2 frø) |
| PINN mot utunet SDDP | +0,26 % | +0,45 % |
| Standardfeil | 0,002 | 0,002 |

Kontroller:
- Uavhengig torch-simulator med andre tilfeldige tall (20 år): +0,066 % (n=4) og +0,085 % (n=8).
- Fire ganger finere tidssteg (15 år): +0,053 til +0,057 % (n=4) og +0,08 til +0,10 % (n=8). Vanlig steg med samme horisont gir +0,058 til +0,060 % ved n=4.
- Kaldstart: `COLD=1` starter fra en grov heuristikk, W = 0,5 − (S − 0,5), som selv er 3,7–3,9 % dårligere enn tunet SDDP. Nettet ender likevel på samme nivå som når det starter fra SDDP.
- n=16 er ikke målt. SDDP-referansen der er ikke ferdig evaluert.

## Viktig: simulatoren manglet en veggregel

Når et magasin er fullt, bør vannet kjøres gjennom turbinen i stedet for å renne over: `u >= min(q, u_maks)` ved S=1.
HJB-ligningen har regelen, men `judge` i `floquet/system.py` har den ikke. Uten den spiller SDDP bort mye vann.

| Mot utunet SDDP | Uten regel | Med regel for begge |
|---|---|---|
| Lagret PINN, n=4 (arm1 / arm2) | +0,27 / +0,34 % | **−0,10 / −0,04 %** |
| Lagret PINN, n=8 (arm1 / arm2) | +0,38 / +0,42 % | **−0,06 / −0,03 %** |
| Ny PINN, n=4 | +0,14 % | **+0,27 %** |

De lagrede nettene er testet på frø 17 med 256 baner over 20 år (standardfeil 0,013–0,018), ett nett per celle. Forspranget er altså borte, men −0,03 og −0,04 % er for lite til å kalle et sikkert tap.

Regelen alene gir SDDP +0,36 % ved n=4. Den beste kombinasjonen av alle som er prøvd ved n=4, er ny PINN med regel (13,5230), foran tunet SDDP med regel (13,5125) og tunet SDDP uten regel (13,5047).

**Følge:** Tabellene i repoet som viser at PINN slår SDDP, må kjøres på nytt med regelen før de brukes i en artikkel.

## Hva som fikk PINN til å virke

1. **Falsk løsning oppdaget.** Gauss-Newton kan finne en løsning med svært lavt residual, men negativ vannverdi. V ble ca. 18 i stedet for 15,7, og policyen ble 21 % dårligere. Lavt residual er altså ikke bevis på riktig løsning. Dette er trolig også årsaken til kollapsen på −18,7 % i GN-testen med bredde 40.
2. **Homotopi.** Treningen starter med å evaluere den tunede SDDP-policyen og går gradvis over til nettets egen. Da holder nettet seg på riktig gren. Ved n=8 beholdes 5–20 % SDDP i policyen under trening.
3. **Robust vekting (Huber)**, så noen få ekstreme punkter ikke styrer treningen.
4. **Grenselag-innganger** `exp(-(1-S)/0,08)` og `exp(-S/0,08)`, med tettere punkter ved veggene.

## Speedup

| Del | Før | Nå | Faktor |
|---|---|---|---|
| GN-steg, n=4 (1 kjerne, N=4096) | 0,69 s | 0,29 s | 2,3x |
| GN-steg, n=8 (1 kjerne, N=4096) | 0,78 s | 0,35 s | 2,2x |
| Simulator, per policy og kjerne | ca. 26 s | ca. 5,7 s | ca. 4,6x |

- Hele generatoren føres forlengs gjennom nettet, så Jacobi-matrisen trenger bare én revers-derivasjon. Kontrollert mot autodiff: avvik 1e-14.
- Float32 i Jacobi- og Gram-matrisen, float64 i løseren.
- Halv Gram-matrise og Cholesky. Alle policyer simuleres samtidig med felles tilfeldige tall.
- Kaldstart brukte 4,5 min (n=4) og 5,5 min (n=8) på én CPU-kjerne. SDDP-loggene (3000 iterasjoner, seriell) summerer til ca. 90 min og 2 timer, altså omtrent 20 ganger mer.
- Forbehold: SDDP med færre iterasjoner er ikke målt med veggregelen, så 20x er ikke en ferdig sammenligning av tid til samme kvalitet.

## Det som mangler før artikkelen er sterk

1. **Sterkere SDDP.** Referansen har ukesteg og 5 pristilstander. Flere pristilstander eller finere steg kan spise opp 0,08–0,10 %. Dette er den viktigste testen.
2. **Tid til samme kvalitet.** Mål SDDP ved 100, 400, 1000 og 3000 iterasjoner med veggregelen, mot PINN ved ulik treningstid.
3. **Frosset protokoll.** Lås kode og oppsett, og kjør så én gang på et nytt testfrø. Frø 99 er brukt i mange runder tidligere.
4. **Større og mer realistisk system.** Magasinene her er syntetiske og ikke koblet i kaskade. «Industristandard» må derfor formuleres forsiktig.
5. **Hovedvinkel.** Falsk gren og homotopi, veggregelen og presise vannverdier er sterkere enn en ren «vi vinner»-artikkel.

## Kjøring

Fra denne mappen. `CORES` er en maske for hvilke CPU-kjerner som brukes (`0F` = fire kjerner).

```
CORES=0F python sjekk.py                                        # residual og vannverdi mot autodiff
RULE=1 CORES=0F python tuneR.py 4 9                             # tuner SDDP med veggregel (frø 7)
RULE=1 HUB=2.5 FEAT=1 FR=.75,.15,.10 TAG=L CORES=01 python train.py 4 28 0 300 3 0
RULE=1 HUB=2.5 FEAT=1 FR=.7,.2,.1 KA=.35 K1=.1 TAG=M CORES=01 python train.py 8 28 2 400 2 0
RULE=1 HUB=2.5 FEAT=1 COLD=1 KA=.3 REF=.45 FR=.75,.15,.10 TAG=K CORES=01 python train.py 4 28 0 270 2 0   # uten SDDP
RULE=1 CORES=0F python slutt.py 4 384 31,37,47 4_w28_s0L        # endelig test
```

`train.py` lagrer `net_*.npy` i mappen den kjøres fra. Nettene fra disse kjøringene ligger i `nett/`; kopier dem hit for å teste dem. Rådata ligger i `resultater/`.
