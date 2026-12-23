# Status før uavhengig gjennomgang

22. desember 2026, kl. 20.23–21.00. Låste testfrø 99, 101 og 103 er ikke brukt. Tuning er bare gjort på frø 7. Nye kontrollfrø: 71 og 73.

> **Rettelse, 23. desember 2026, kl. 00.20: simulatoren ga bort vann på Sira–Kvina.** Når tilsigsstøyen gjorde et lite magasin tomt, ble det manglende vannet gitt gratis. Tunet SDDP fikk 8,3 % av årsenergien slik, PINN 3,8 % og PINN med korreksjon 7,5 %. Alle simulerte Sira–Kvina-tall i del 3 er derfor for høye, og påstanden om at PINN taper med 0,75–1,0 % holder ikke. Se «Vannregnskap» i del 3. De konstruerte systemene (n = 4) er ikke berørt.

## Kort svar

**Ikke klar for kodefrys.** Tre av fem svakheter er i hovedsak besvart, men svarene er ikke bare gode for PINN.

| Svakhet | Status | Svar |
|---|---|---|
| 1. Verdi mot konvergert SDDP | Besvart for n = 4, delvis for n = 16 | På kaskaden, n = 4 og 800 sveip: PINN +0,013 % med korreksjonslag, **0,025–0,043 % bak uten**. n = 16 og 350 sveip: +0,025 % med, 0,037 % bak uten |
| 2. Ekte vassdrag | Første versjon ferdig | Sira–Kvina, med betalt vann: **i praksis likt med korreksjon (+0,04 %), PINN 2,1 % bak uten.** Tilsigsmodellen må byttes før tallene er endelige |
| 3. GPU mot CPU | Samlet | På én CPU-kjerne er SDDP best på kaskade n = 4. Ikke målt på Sira–Kvina |
| 4. Garanti | Virker | n = 4: PINN er høyst 0,51 % (parallelt) og 1,19 % (kaskade) fra det optimale |
| 5. Uavhengig kontroll | Klar til å starte | Fillisten står nederst |

**Påstanden som holder:** på de konstruerte systemene når PINN SDDP-nivå på sekunder på GPU, og verdien har en beregnet øvre grense. **For Sira–Kvina er det ikke avgjort ennå.**

## 1. Kaskaden mot lang SDDP

Verdi over 40 år mot beste SDDP. SDDP er tunet på frø 7 fra to startpunkter for hver sveiplengde. Snitt av frø 71 og 73, 4096 baner, standardfeil under 0,001 prosentpoeng.

### n = 4 (referanse: 800 sveip, 611 s med fire tråder)

| | Tid | Uten korreksjon | Med korreksjon |
|---|---|---|---|
| PINN, GPU, 5 frø | 10 s | −0,035 % | +0,013 % |
| PINN, GPU, 3 frø (dagens kode) | 20 s | −0,043 % | +0,012 % |
| PINN, GPU, 5 frø | 30 s | −0,025 % | +0,014 % |
| SDDP, 250 sveip | 146 s | −0,027 % (utunet) | −0,005 % (tunet) |
| SDDP, 500 sveip | 340 s | −0,023 % (utunet) | −0,002 % (tunet) |
| SDDP, 800 sveip | 611 s | −0,018 % (utunet) | 0 (tunet, referanse) |

- Alle 13 nett leder med korreksjon (+0,011 til +0,014 %). Ingen leder uten.
- Fra 500 til 800 sveip fikk SDDP bare 0,002 % til. Den er nær konvergert, og ledelsen forsvinner trolig ikke helt. Den er likevel svært liten.

### n = 16

SDDP rakk **350 sveip** (1060 s med fire tråder), ikke 400–500. Referansen er tunet fra ett startpunkt med fire runder. 2048 baner, standardfeil under 0,001 prosentpoeng.

| | Tid | Uten korreksjon | Med korreksjon |
|---|---|---|---|
| PINN, GPU, 5 frø | 40 s | −0,037 % | **+0,025 %** (dårligste nett +0,022 %) |
| SDDP, 250 sveip | 681 s | −0,053 % (utunet) | −0,002 % (tunet) |
| SDDP, 350 sveip | 1060 s | −0,044 % (utunet) | 0 (tunet, referanse) |

Bildet er det samme: PINN leder litt med korreksjon og ligger bak uten. Her kan flere sveip og mer tuning fortsatt krympe ledelsen. Det tar nattkjøringen.

## 2. Garantert avstand til det optimale

**Metode** ([dual.py](dual.py), [dual_stram.py](dual_stram.py)). For enhver glatt V gir Itôs formel og HJB-likningen

```
V*  ≤  V(z0) + E ∫ e^(−ρt) sup_S R(t, x_t, S) dt
```

der R er feilen i HJB-likningen. Det er informasjonsrelaksasjon med martingalstraff fra V, der det indre problemet er relaksert punktvis i tid. Prisen påvirkes ikke av styringen, så forventningen er et vanlig integral uten Monte Carlo-støy. PINN-ens egen verdi regnes med samme V som kontrollvariat.

Policyen vurderes uendret. Grensen kommer fra en egen kopi av nettet, som er ettertrent der R er størst. Det er lov, siden grensen gjelder for alle V.

### Kontroll mot fasit, n = 1

| Størrelse | Verdi |
|---|---|
| PINN-policyens verdi | 15,0964 (se 0,00003) |
| Fasit V* fra differansemetode (fire gitter, ekstrapolert) | 15,096 ± 0,001 |
| Øvre grense | 15,1117 |

Øvre grense ligger 0,10 % over fasit. PINN og fasit er like innenfor nøyaktigheten til differansemetoden (ca. 0,005 %), så testen kan ikke skille dem. Første fasitkjøring ga 15,03, lavere enn PINN. Årsaken var at den ikke hadde svingt seg inn og hadde for grovt gitter.

### Resultat

| System | PINN-verdi | Øvre grense | **Garantert gap, PINN** | Gap, tunet SDDP |
|---|---|---|---|---|
| Parallell n = 4 | 15,6310 | 15,7103 | **≤ 0,51 %** | ca. ≤ 0,53 % |
| Kaskade n = 4 | 16,4483 | 16,6433 | **≤ 1,19 %** | ca. ≤ 1,2 % |
| Parallell n = 8 | 15,6315 | 15,9149 | ≤ 1,81 % | ikke beregnet |
| Kaskade n = 8 | 16,4662 | 17,0368 | ≤ 3,47 % | ikke beregnet |

**Forbehold:**
- Gapet er en øvre skranke. Det sanne gapet er trolig langt mindre, men det er ikke bevist. Grensen kan ikke avgjøre om PINN eller SDDP er best, for forskjellen mellom dem er rundt 50–100 ganger mindre.
- For n = 8 er grensen bare trent i 80–100 s og er tydelig løsere. Det sier lite om policyen.
- Største R over S er funnet med numerisk søk, ikke bevist med intervallregning. Fire ganger flere søkepunkter og finere gitter endret grensen med høyst 0,012 % på n = 4.
- Grensen gjelder modellen i kontinuerlig tid og med uendelig horisont. SDDP-gapet er regnet om fra den parvise simuleringen (40 år, 3,65-dagers steg), så det er omtrentlig.
- Bare én prisfaktor. Grensen er ikke beregnet for Sira–Kvina.

## 3. Ekte vassdrag: Sira–Kvina

Jeg valgte Sira–Kvina fordi det ligger i NO2, der jeg hadde åpne prisdata fra 2011.

| Magasin | Volum (mill. m³) | Kraftverk | Energi (kWh/m³) | Slukeevne (m³/s) | Lokalt tilsig (mill. m³/år) |
|---|---|---|---|---|---|
| Svartevatn | 1398 | Duge | 0,555 | 99,9 | 479 |
| Gravatn/Valevatn | 353 | Tjørhom | 0,370 | 90,1 | 1127 |
| Homstølvatn + Ousdalsvatn + Tjørhomvatn | 70 | Tonstad | 1,052 | 253,2 | 2251 |
| Sirdalsvatn/Lundevatn | 161 | Åna-Sira | 0,111 | 375,4 | 1926 |

**Kilder**
- Volum og reguleringsgrad for Svartevatn (292 %): [Sira-Kvina, magasiner](https://www.sirakvina.no/magasiner) og [Svartevatn](https://www.sirakvina.no/svartevatn).
- Slukeevne, energi og middelproduksjon 1991–2020: NVEs vannkraftdatabase, `api.nve.no/web/Powerplant/GetHydroPowerPlantsInOperation`. Tilsiget er regnet ut som middelproduksjon delt på energi per m³.
- Sesongform og variasjon i tilsiget: NVEs tilsigsserier 2026 (Jogla, Gjuvvatn, Årdal), daglig.
- Pris: NO2 spot fra Energinet (`api.energidataservice.dk`), delt på snittet av de siste 364 dagene.

**Kalibrering**

| Størrelse | Resultat |
|---|---|
| Rask prisfaktor | tilbakevending 65 per år (halveringstid ca. 4 dager) |
| Langsom prisfaktor | tilbakevending 3,2 per år (halveringstid ca. 11 uker) |
| Standardavvik, data mot modell (2013–2019) | 0,254 mot 0,251 |
| Feil i autokorrelasjonen (rms) | 1,7 % av variansen |
| Skjevhet og kurtose i data (modellen har 0 og 3) | 0,36 og 3,8 |
| Sesongkurve for tilsig, R² mot daglig normal | 0,37 (Jogla), 0,55 (Gjuvvatn), 0,86 (Årdal) |

**Svakt punkt:** én cosinus beskriver fjelltilsiget dårlig (R² 0,37). Prismodellen passer 2013–2019, men ikke krisen: i 2021 var største avvik 6,8 mot et standardavvik på 0,25.

### Resultater

SDDP har 3×3 prisnoder og 400 sveip (328 s, fire tråder). PINN har tre nett: to trent i 20 s og ett i 60 s. Dagssteg. Begge er tunet på frø 7 med fem runder. Positivt tall betyr at PINN er best.

| Test | PINN uten korreksjon | PINN med korreksjon | SDDP uten tuning |
|---|---|---|---|
| Kalibrert modell (20 år) | −3,53 % | **−1,01 %** | −3,20 % |
| Prisvariasjon × 1,5 | −1,96 % | −0,58 % | −1,82 % |
| Prisvariasjon × 0,7 | −5,03 % | −1,39 % | −4,66 % |
| Tilsig −20 % | −3,40 % | −1,13 % | −2,82 % |
| Tilsig +20 % | −3,56 % | −1,01 % | −3,47 % |
| Tilsig én måned tidligere | −3,61 % | −0,81 % | −3,33 % |
| Tilsigsstøy × 2 | −7,56 % | −2,98 % | −6,93 % |
| **Ekte historie 2013–2025** | −0,09 % | **+0,10 %** | −0,40 % |

**Tabellen over bruker den gamle simulatoren med gratis vann.** Radene med modellfeil må kjøres på nytt. Historietesten er ikke berørt av klippingen, men SDDP og korreksjonslaget var tunet i den gamle simulatoren. Slik den sto, var PINN bak i alle seks simulerte forstyrrelsene.

**Historien er for kort til å kåre en vinner.** Med samme priser og 35 ulike rekkefølger av tilsigsårene varierer PINN med korreksjon fra −0,71 til +0,88 % mot SDDP, med snitt +0,05 %. Verdien er ca. 266 mill. euro per år for begge. Dagens tilsig er kjent for begge i denne testen, og 2021–2025 er utenfor kalibreringsperioden.

**Hvorfor PINN taper i simuleringen:** delvis tidsoppløsning. PINN-likningen forutsetter kontinuerlig styring, men dommeren tar dagssteg. Magasin 3 og 4 rommer bare ca. 7 og 10 dagers gjennomstrømning. Med fire ganger finere steg halveres tapet omtrent:

| Tidssteg (8 år, 4 tuningrunder) | PINN uten korreksjon | PINN med korreksjon |
|---|---|---|
| 1 døgn | −3,95 % | −1,92 % |
| 6 timer | −2,22 % | −0,90 % |

Resten er ikke forklart. PINN er også dårligere trent her: feilen i likningen er 1,5e-5 etter 60 s, mot rundt 1e-6 på de konstruerte systemene.

**Tuningen er ikke ferdig.** Med 12 runder i stedet for 5 ble SDDP 0,7 % bedre, og PINN med korreksjon ligger da 0,75 % bak i den kalibrerte modellen. De andre radene er ikke kjørt på nytt med 12 runder. Det gjelder også historietesten.

### Vannregnskap (23. desember)

Ny test der manglende vann betales til dagens pris, med energien i alle kraftverkene nedstrøms. Begge metoder er tunet på nytt på frø 7 med 12 runder. Frø 71 og 73, 20 år, dagssteg.

| Simulator | PINN uten korreksjon | PINN med korreksjon | Gratis eller kjøpt vann, SDDP |
|---|---|---|---|
| Gammel, gratis vann | −4,20 % | −0,75 % | 8,3 % av årsenergien |
| **Betalt vann, begge tunet på nytt** | −2,08 % | **+0,04 %** | 1,0 % |

- Forskjellen på +0,04 % er for liten til å kåre en vinner. Standardfeilen er 0,009 prosentpoeng, og usikkerheten i tuningen kommer i tillegg.
- PINN trenger fortsatt korreksjonslaget. Uten det taper den 3,5 % av årsenergien som overløp fra støy den ikke regner med.
- Uten tilsigsstøy (frø 79) er PINN uten korreksjon 0,14 % foran SDDP uten tuning.
- Konstruerte systemer, n = 4: gratis vann er høyst 0,004 % av årsenergien, og forskjellen mellom metodene endres med høyst 0,001 prosentpoeng. n = 8 og større er ikke sjekket.

**Dette er en diagnose, ikke den endelige modellen.** Støyen per døgn er fortsatt for stor, og den kan gi negativt tilsig. Neste steg er en felles vått/tørt-faktor kalibrert på NVEs døgntall.

**Hva modellen mangler**
- Kvina-grenen er lagt inn som uregulert tilsig. I virkeligheten har den 1062 mill. m³ magasin (Roskreppfjorden, Nesjen og Øyarvatn). Dette er den største forenklingen.
- Pumping i Duge, minstevannføring, vannvei-begrensninger og reservemarkeder er ikke med.
- Tilsigsstøyen er uavhengig fra dag til dag og mellom magasinene. For det minste magasinet gir den omtrent tre ganger for store daglige utslag.
- Virkningsgradstap (10 % ved full last) og prispåvirkning er valgt av meg.

## 4. Tid: GPU og én CPU-kjerne

Tall for konstruerte systemer fra [NATT_RAPPORT.md](NATT_RAPPORT.md), avvik mot SDDP med 250 sveip. Parallelltallene er målt med den gamle, ulike forbitappingsregelen. De viser tidsbruk, ikke et riktig forsprang.

| System | PINN, GPU (RTX 2080) | PINN, én CPU-kjerne | SDDP, én CPU-kjerne | SDDP, fire tråder |
|---|---|---|---|---|
| Parallell n = 4 | 5 s | 30 s | 288 s (125 sveip) | 141 s (250), 781 s (887) |
| Parallell n = 8 | 10 s | 90 s | 461 s (125 sveip) | 316 s (250) |
| Kaskade n = 4 | 10 s | 60 s: −0,094 %, 180 s: −0,028 % | 52 s (40 sveip) er omtrent like bra som PINN etter 180 s | 146 s (250), 611 s (800) |
| Kaskade n = 8 | 20 s | 400 s | 446 s (125 sveip) | 297 s (250) |
| Sira–Kvina | 20–60 s, men dårligere kvalitet | ikke mulig ennå (CPU-koden støtter én prisfaktor) | ikke målt | 328 s (400) |

Kaskadetallene for PINN i tabellen er uten korreksjon. Tuning er ikke med i tiden for noen av metodene.

## 5. Til ingeniøren: filer som bør leses linje for linje

1. [fp_sim.cu](fp_sim.cu): simulatoren og HJB-likningen. Se særlig `frem_` (vannbalanse og klipping), `verdi_` (hvordan SDDP-kutt og nett blir til vannverdier) og `resK`.
2. [fp_vegg.h](fp_vegg.h): fordelingen av vann mellom kraftverkene. Forbitappingsfeilen lå her.
3. [fp_sddpkjerne.cpp](fp_sddpkjerne.cpp) og [fp_sddpcpu.py](fp_sddpcpu.py): ukeproblemet, bakoverfeiingen, utvalget av kutt og hoppet i nivå.
4. [fp_eksport.py](fp_eksport.py): hvordan modellen oversettes til SDDP. Er ukemodellen den samme som i simulatoren?
5. [dual.py](dual.py) og [dual_stram.py](dual_stram.py): beviset for den øvre grensen, og søket etter største R.

**Spørsmål det er verdt å stille:**
- Får SDDP nok hjelp? Den lærer med ukesteg, men dømmes med 3,65 dager eller ett døgn.
- Er korreksjonslaget rettferdig? PINN bruker ett sett tunet på n = 4. SDDP tunes for hver n.
- Er det riktig at vannet klippes gratis når støyen gjør et magasin tomt?

`SDDP.jl` og `fast_sddp` er ikke kjørt på Sira–Kvina. Modellene deres må utvides med ulik energi per kraftverk først.

## Kontroller i dag

| Kontroll | Resultat |
|---|---|
| Ukeproblemet i SDDP for Sira–Kvina mot SLSQP, 60 tilfeller | største avvik 8e-11 |
| PINN-likningen for Sira–Kvina mot float64-autodiff, 150 punkter | største avvik 8e-5, mot typisk feil 4e-3 |
| Samme policy vurdert med to ulike V (n = 4) | 15,6310 og 15,6308 |

**Feil jeg gjorde:** en datamappe havnet kort i `storage-floquet-perf/`. Den er flyttet ut, og ingen eksisterende filer der ble endret.

## Gjenstår: nattkjøring

Ikke startet. Start den når PC-en er ledig hele natten:

```powershell
bash fp_nattkjoring.sh
```

Den kjører kaskade n = 4, 8 og 16 med opptil 1000–2500 sveip, strammere garanti for n = 4 og 8, og Sira–Kvina med finere prisgitter, fem frø og lengre trening. SDDP-delen har tidsgrenser på til sammen ca. 4 timer. GPU-en er dempet til 50 %.

## Anbefaling

1. **Vent med Sira–Kvina-delen av nattkjøringen** til tilsigsmodellen er byttet, men la ingeniøren begynne på filene over med en gang. Det trenger ikke vente.
2. **Bytt tilsigsmodell på Sira–Kvina før kodefrys**, og kjør alle tester der på nytt. Det er den testen fagfeller vil bry seg mest om.
3. **Så låst sluttest** på 101 og 103, med hastighet og garanti som hovedpåstand.
