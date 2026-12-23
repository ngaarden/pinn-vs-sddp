# Hurtigpilot: 1–4 prisfaktorer på n = 4

22. desember 2026, kl. 14.36–15.12. Modell og plan står i [PRISFAKTOR_PLAN.md](PRISFAKTOR_PLAN.md). Dette er en pilot, ikke et artikkelresultat.

## Kort svar

- **PINN trener stabilt i 1–4 prisfaktorer.** Budsjettet er det samme for alle, og de tre treningsfrøene lander innen 0,01 % av hverandre på parallellmodellen.
- **Parallellmodellen:** PINN slår SDDP med +0,06 % ved én faktor og +0,22 % ved to. Gapet på +0,22 % er ikke forklart ennå.
- **Kaskaden:** SDDP er 0,03 % foran PINN ved to faktorer. Med samme korreksjonslag på begge er PINN 0,05 % foran.
- **SDDP bryter ikke sammen ved 2–3 faktorer.** To faktorer tar 75 s med 21 prisnoder, og 65 noder gir bare 0,009 % mer. Piloten støtter ikke en påstand om at SDDP er upraktisk her.
- **Tre og fire faktorer er ikke avgjort.** SDDP hadde bare 3 noder i den lange faktoren, og det er for grovt.

## Kontroller før måling

| Kontroll | Resultat |
|---|---|
| Ny kode mot gammel kode, én faktor (og én faktor delt i to) | residualavvik høyst 8,2e-6; 40 års simulering høyst 2e-7 relativt per bane |
| Residual mot uavhengig autodiff i float64, 1–4 faktorer | relativt avvik høyst 1e-4 |
| Vannfordeling med områdepris mot SLSQP | 300 av 300 tilstander like |
| SDDPs ukeproblem mot HiGHS | høyst 4e-7 |
| Énfaktor-kontroll med det nye opplegget | parallell +0,058 %, kaskade −0,023 % (nattens tall: +0,049 % og −0,027 %) |

## Tidlig stopp: betyr faktorene noe?

Full PINN sammenlignet med en PINN som bare ser den samlede prisen. Grensen var 0,02 %.

| | 2 faktorer | 3 faktorer | 4 faktorer |
|---|---|---|---|
| Parallell | 0,52 % | 1,10 % | 1,09 % |
| Kaskade | 0,26 % | 0,25 % | ikke dømt |

Grensen er passert med god margin. Styrken på faktorene er valgt av meg og ikke kalibrert mot markedsdata.

## PINN mot SDDP

Verdi av PINN i prosent over beste tunede SDDP i samme rad. Snitt av tre treningsfrø, 2048 baner på 40 år, kontrollfrø 53 og 59. SDDP er tunet på frø 7. Positivt tall betyr at PINN er best.

| Modell | Faktorer | Prisnoder | PINN | PINN med korreksjon | PINN-tid | SDDP-tid |
|---|---|---|---|---|---|---|
| Parallell | 1 | 5 | +0,058 | +0,059 | 10 s | 29 s |
| Parallell | 2 | 5×3 | +0,319 | +0,320 | 10 s | 64 s |
| Parallell | 2 | 3×7 (og 5×3) | +0,232 | +0,233 | 10 s | 75 s |
| Parallell | 2 | 5×13 (og 3×7) | **+0,224** | +0,224 | 10 s | 222 s |
| Parallell | 3 | 3×3×3 og 5×3×3 | +0,412 (for grovt gitter) | +0,413 | 10 s | 171 s / 262 s |
| Parallell | 4 | 3×3×3×3 | +0,493 (for grovt gitter) | +0,494 | 10 s | 279 s (40 sveip) |
| Kaskade | 1 | 5 | −0,023 | +0,033 | 20 s | 25 s |
| Kaskade | 2 | 5×3 | −0,002 | +0,076 | 20 s | 49 s |
| Kaskade | 2 | 3×7 (og 5×3) | **−0,025** | +0,053 | 20 s | 67 s |
| Kaskade | 3 | 3×3×3 | +0,009 (for grovt gitter) | +0,092 | 20 s | 86 s |

- Standardfeilen er 0,001–0,008 prosentpoeng.
- På parallellmodellen gir 5 s trening samme verdi som 10 s, innen 0,006 %.
- PINN går på GPU og SDDP på fire CPU-tråder, delvis samtidig med treningen. Tidene er derfor veiledende. Tuning av SDDP er ikke med i tiden.

### Hva er gapet på +0,22 %?

Jeg stolte ikke på det første tallet (+0,32 %) og lette etter svakheter i SDDP-oppsettet:

| Mulig årsak | Målt effekt |
|---|---|
| For få noder i den lange faktoren (3 → 7) | 0,087 % |
| Enda tettere gitter (21 → 65 noder) | 0,009 % |
| Full tuning i stedet for rask | 0,014 % |
| Flere sveip (40 → 60) | 0,007–0,014 % |

Rundt 0,2 % gjenstår. Én hypotese er at lagernivået svinger mer når prisen har en langsom faktor, slik at SDDPs lineære behandling av fallhøyden koster mer. **Den er ikke testet.** Før gapet er forklart, bør det ikke stå som hovedresultat.

## `fast_sddp`

Versjon 0.1.1 virker på Windows. Den løser bare lineære problemer med endelig horisont, så den kan ikke dømmes direkte mot PINN. Jeg brukte den på en lineær 52-ukersversjon av de samme magasinene, med fast fallhøyde og sikkert tilsig. Alle gittere er dømt på de samme 2000 kontinuerlige prisbanene.

| Faktorer | 5 noder mot 100 | 25 noder mot 100 | Tid, 100 noder |
|---|---|---|---|
| 1 | −0,014 % | −0,007 % | 8,6 s |
| 2 | −0,147 % | −0,057 % | 8,0 s |
| 3 | −0,241 % | −0,060 % | 25 s (tidsgrense, ikke konvergert) |
| 4 | ikke kjørt | −0,044 % | 25 s (tidsgrense, ikke konvergert) |

Et kvantisert gitter med 100 noder er altså overkommelig, også med flere faktorer. En fagfelle vil peke på dette. Tensorgitteret vårt vokser eksponentielt med antall faktorer, men det er en egenskap ved gitteret og ikke ved SDDP.

## Hva piloten ikke viser

- SDDP på kaskaden med fire faktorer. Jeg stoppet den for å teste finere gitter i stedet.
- Vår egen SDDP med kvantisert gitter.
- Større systemer enn n = 4. Kaskaden er her én elv, så områdefaktoren virker som en vanlig fellesfaktor.
- SDDP med 250 sveip, som i nattens rapport. Her er det 40–60.

## Neste steg

1. Kjør to faktorer på parallellmodellen **uten fallhøydeeffekt**. Forsvinner gapet, er årsaken funnet. Blir det stående, må SDDP-oppsettet undersøkes videre.
2. Gi vår SDDP et kvantisert gitter med 50–100 noder, og gjenta tre og fire faktorer.
3. Først deretter er den lange testen på n ≥ 8 verdt maskintiden.

Rådata: `natt/fp/dom_*.json`, `natt/fp/fast.log`, `natt/fp/sddp_*.log`. Kode: `fp_*.py`.
