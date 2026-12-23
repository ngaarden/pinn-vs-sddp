> **Oppdatert 2026-12-22:** nyeste og gjeldende tall står i `NATT_RAPPORT.md`. 25 sveip er ikke fullt konvergert; tallene mot PINN under er erstattet. Kaskadetallene her er før SDDP ble tunet.

# Rask SDDP (2026-12-22)
`sddpkjerne.cpp` + `sddpcpu.py`. Samme ukemodell som SDDP.jl-skriptet, én CPU-tråd. Alle verdier: 40 år, 1024 baner, kontrollfrø 31, felles tilfeldige tall.

| | SDDP.jl, 3000 it | Rask SDDP (25 sveip, 48 tilstander/uke) | Raskere | Rå kutt | Begge tunet |
|---|---|---|---|---|---|
| n=4 | 5394 s | 57 s | 94x | +0,090 % | +0,005 % |
| n=8 | 7149 s | 99 s | 72x | +0,253 % | -0,005 % |

Kaskade n=4: 46 s, +0,16 % (rå) mot SDDP.jl 600 it (485 s). Lettere oppsett (16 tilstander, 6-32 s) gir n=4 raatt -0,02 til -0,18 %: bedre enn 1000 it (1050 s, -0,23 %), litt under 3000 it.

## Hva som gjør den rask
1. Egen indrepunktsløser for den eksakte QP-en: ca. 9 µs per ukeproblem (n=4), mot ca. 190 µs med HiGHS/JuMP og 125 tangentplan.
2. 48 tilstander per uke i hver bakoverfeiing. Tilstandene er en flokk som følger gjeldende policy.
3. Nivået hoppes til fikspunktet de første 8 sveipene; disse kuttene kastes, og resten kjøres uten hopp. Uten kasting flatet kvaliteten ut 0,2-0,4 % for lavt.

## Kontroller (`sddpcpu_test.py`)
Verdi mot HiGHS: 1,6e-7. Stigning mot numerisk derivasjon: 8e-8 (95 %). 600 000 tilfeldige ukeproblemer: alle konvergerte.

## PINN mot rask, tunet SDDP
| | PINN | Merknad |
|---|---|---|
| n=4 | +0,070 til +0,073 % | 5 nett |
| n=8 | +0,095 til +0,105 % | 5 nett |
| kaskade n=4, 85 s | +0,139 / +0,154 % | 2 nett; SDDP beste av 8 faste korreksjoner, ikke tunet |

## Forbehold
- Hovedoppsettet er kjørt med ett frø. Kuttene er etter nivåhoppet ikke en bevist øvre grense; kvaliteten er målt ved simulering.
- Tidene er tatt med fire kjøringer samtidig. Tuning kommer i tillegg (ca. 2 min på GPU).
- Horisonten må være lang: 8 år ga motsatt fortegn for PINN mot SDDP (-0,13 %), fordi nedtapping mot slutten ser gunstig ut.
- PINN-ens fartsfordel krymper fra rundt tusen ganger til rundt ti (5 s GPU mot 57 s på én CPU-tråd).
