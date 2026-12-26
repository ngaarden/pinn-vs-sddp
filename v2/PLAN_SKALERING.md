# Plan for v2-skalering (skrevet 24.12.2026, før noen dom på 89/97)

## Regler
- Alt valg (startnett, κ, demping, antall runder, steglengde) skjer på frø 7 og egne treningsfrø (5000+, 9000+). Frø 99, 101 og 103 røres ikke.
- Kontroll på frø 89 og 97. **Forbehold:** på Sira–Kvina er de to frøene brukt én gang før (runde 2, etter frys av W1/eW1). Nettene er ikke endret siden, men frøene er ikke friske der. På kaskadene er de friske.
- Alle fem treningsfrø rapporteres. Det velges ikke bort nett.
- Alle policyer i en sammenligning får samme støy og samme verdi på restvannet (SDDP-kuttenes V). Verdi fra et PINN-nett brukes som kontroll.
- SDDP bruker parametrene som v1 tunet på frø 7 (`par_Y13200.json`, `kas_n16_d3_fin.json`, `kas_n16_d4_fin.json`, `par_n32_frys.json`), med den SDDP-en som var best på frø 7. Ny SDDP (n = 32, 4 faktorer) tunes på samme måte.

## Dommerregel
- Per nett: paret differanse mot SDDP på samme bane, KI95 = ±1,96 SE over 2 × 1024 baner.
- Per metode (snitt av fem nett): KI95 med t-fordeling over treningsfrø (4 frihetsgrader, 2,776) lagt sammen i kvadrat med banestøyen.
- «PINN best» krever at hele KI95 ligger over null på begge frø. «Stabilt» for n = 32 krever at alle fem nett har KI95 over null på begge frø.

## Steg
1. Sira–Kvina: W1 og eW1 (og W2, W3, eW2, eW3, s1 og v1-nettene) mot Y13200. Kalibrert modell, seks modellfeil og historie 2013–25 og 2021–25.
2. `adjungert_kas.py`: samme metode for kaskade, med fallhøyde, soneledd og støy i magasin. Gradienten kontrolleres mot parede simuleringer før trening. Oppsettet velges på ett nett for n = 16 med 3 faktorer og ett for n = 32, og brukes så likt på alle fem.
3. n = 16 med 3 og 4 faktorer, n = 32 med 1 faktor, og n = 32 med 4 faktorer mot ny SDDP (mellomstopp 1800 s, slutt 3600 s).

## Fryst oppsett (valgt på frø 7, før 89/97 er brukt på kaskadene)
- Felles: κ = 1, 1024 baner × 6 år, 80 000 punkter, 2 antitetiske par, ρ = 0,7, demping valgt ved kryssvalidering blant 1e-4 … 1e-1, 8 runder. Egen frøserie per nett (SA = 10 + s). Siste iterat brukes, uten utvelgelse.
- n = 16, 3 faktorer: start fra v1 sine fem `direkte_kas16x3_v`-nett, straff BR = 1 (valgt på nett s0). Samme oppsett brukes uendret på 4 faktorer.
- n = 32: start fra diskret Bellman-nettene. BR velges på nett s0 med 1 faktor og brukes uendret på 4 faktorer.

### Låst 24.12 kl. 21:00, før noe er dømt på 89/97 for kaskader
- `n = 32`: BR = 1 (valgt på nett s0, frø 7: BR 10 +0,054 %, BR 3 +0,064 %, BR 1 +0,078 % mot startnettet). Samme verdi brukes for 1 og 4 prisfaktorer. Alt annet er uendret.
- s0 fra valget av BR er det endelige s0-nettet, siden oppsettet er identisk (ingen ny trening av s0).
- s1–s4 har ikke vært brukt til noe valg.

## Tillegg 25.12.2026: lengre SDDP for n = 32 med 4 faktorer (skrevet før kjøring)
- **Spørsmål:** hvor mye av ledelsen på +0,179 % forsvinner når SDDP får 4 timer i stedet for 2?
- **SDDP:** fortsetter fra kuttene på 7 243 s til 14 400 s, samme gitter (3x3x3x3), mellomstopp 10 800 s. Nytt trekkfrø (`seed=2`), så scenarioene ikke gjentas.
- **Tuning på frø 7:** 14 400 s med LA 1 og LA -3, og 10 800 s med LA 1. Start i de beste parametrene fra 7 243 s. Felles restvannverdi fra 14 400 s.
- **Nett:** de fem frosne `v2_n32_d4_s0-4` (se `results/frys_kas_sha256.txt`). Ingen trening og ingen valg.
- **Kontroll:** nye frø **107** og **109**, 1024 baner, én gang. Hoveddommen er mot den 14 400 s-SDDP-en som er best på frø 7. 10 800 s og 7 243 s dømmes på de samme banene for å vise trenden.
- **Dommerregel:** som før. «PINN best» krever hele KI95 over null på begge frø.
- **Forutsigelse:** halveringen fortsetter, altså ca. +0,16 % mot 14 400 s. Faller ledelsen klart mer, er anslaget på +0,14 % for en ferdig SDDP for høyt, og det skal stå i rapporten.
- Frø 99 røres ikke.

### Status 25.12.2026 kl. 18:35: stoppet fordi PC-en trengtes
- Ferdig: SDDP til 14 432 s, all tuning, dom mot 14 432 s og 10 806 s på frø 107 og 109.
- Avbrutt uten at noe resultat ble skrevet: dommen mot 7 243 s på de samme banene. Den kan kjøres på nytt uendret (ca. 3 min).
- `V2_SKALERING.md` er ikke oppdatert ennå. Der står fortsatt +0,179 % mot 7 243 s og anslaget +0,14 %.
- **Kl. 21:08:** den avbrutte dommen mot 7 243 s er kjørt uendret (+0,179 ± 0,008 %), og `V2_SKALERING.md` er oppdatert.

## Tillegg 25.12.2026 kl. 21:12: n = 16 uten SDDP i noe ledd (skrevet før kjøring)
- Forbehold 4 i rapporten: `direkte`-startnettene for n = 16 brukte SDDP-kutt som restvannverdi. Her trenes v2 i stedet fra v1 sine diskret Bellman-nett (`b_n16_d*_t60_w28_s0-4`), som ikke har brukt SDDP.
- Samme frosne oppsett, ingen valg, alle fem nett. Først 4 faktorer, så 3 hvis tiden holder.
- Dømmes **bare på frø 7** (utforskende). Ingen kontrollfrø brukes nå.

## Tillegg 26.12.2026: to siste kontroller (skrevet før kjøring)
Nye kontrollfrø for begge: **131** og **137**, 1024 baner, én gang. Ingen ny trening og ingen valg. Frø 99 røres ikke.

**A. n = 16 uten SDDP i noe ledd** (`v2_n16_d3_utensddp_s0-4`, `v2_n16_d4_utensddp_s0-4`)
- Dømmes mot 3 600 s-SDDP-ene med v1 sin tuning, sammen med v2 fra `direkte`.
- «PINN best» krever hele KI95 over null på begge frø. «Like god» krever at den parede forskjellen til v2 fra `direkte` er mindre enn 0,005 prosentpoeng, medregnet intervallet.

**B. n = 32 med 4 faktorer mot 8 timers SDDP**
- SDDP fortsetter fra 15 824 s til 28 800 s, mellomstopp 21 600 s, nytt trekkfrø (`seed=4`), samme gitter.
- Tuning på frø 7 med LA 1 for begge tidene, start i de beste parametrene fra 14 432 s, felles restvannverdi fra 28 800 s. LA -3 tas ikke med: den var svakere på 1 818, 7 243 og 14 432 s.
- 14 432, 21 600 og 28 800 s dømmes på de samme banene.
- **Forutsigelse mot 28 800 s:** +0,126 % hvis avstanden faller som én delt på tiden, +0,139 % hvis hver time hjelper en fast andel mindre. Målingen skal kunne skille de to.

**C. Finere prisgitter i SDDP, n = 32 med 4 faktorer** (lagt til kl. 16:50, før noe er dømt for n = 32 på 131/137)
- Forbehold 2 i rapporten. Gitter 3x5x3x3 (135 noder mot 81), samme valg som v1 brukte for n = 16. Varm start fra 15 824 s-kuttene, 2 kjerner ved siden av B, til B er ferdig.
- Tunes på frø 7 med LA 1 som i B og dømmes på 131 og 137 på de samme banene. Er den bedre enn 28 800 s-SDDP-en på frø 7, blir den hoveddommen.
- Færre sveip og halvparten av kjernene, så et dårlig resultat viser ikke at finere gitter ikke hjelper.
- B og C deler maskinen med GPU-jobber. Sveip er derfor et riktigere mål på SDDP-arbeid enn sekunder.

**D. Hardere tuning av SDDP-korreksjonen** (lagt til kl. 16:52)
- Forbehold 3 i rapporten: er SDDP tunet for svakt? De 11 parametrene tunes på nytt på frø 7 med dobbelt så mange generasjoner og dobbelt så mange baner (GEN = 16, 512 baner), start i v1 sine beste verdier. Gjelder n = 16 (3 og 4 faktorer) og n = 32 (1 faktor), samme kutt som før.
- De nye verdiene dømmes på 131 og 137 uansett om de er bedre på frø 7. Rapporten viser begge, og den SDDP-en som er sterkest på kontrollfrøene, brukes i hovedtabellen. Det er til fordel for SDDP.

**E. SDDP-korreksjon per magasin, tunet til den flater ut** (lagt til kl. 17:15)
- D viste at v1 hadde tunet SDDP for svakt for n = 16. Ledelsen falt 0,005 (3 faktorer) og 0,012 (4 faktorer) prosentpoeng på 131/137. Tuningen steg ennå, og «knekk» lå på den nedre grensen 0,40 som v1 hadde satt.
- Nytt: 2 + 3n parametre (egen verdi per magasin) i stedet for 11, knekk får gå ned til 0,05, og gradient med parede differanser på treningsfrø 5000+. Steg godtas bare hvis de også er bedre på et annet treningsfrø (9000+), som i v2-treningen. Stopper når to steg på rad gir under 0,0005 %.
- Gjelder alle fire kaskadene. Dømmes på 131 og 137. Disse frøene brukes ikke til noe valg. **Den sterkeste SDDP-en på 131/137 blir hovedtallet i rapporten.**

**F. Samme sterke SDDP-tuning for Sira–Kvina og for v1-nettene** (lagt til kl. 18:15)
- E senket ledelsen til v2 med 0,007 til 0,022 prosentpoeng. Derfor får `Y13200` på Sira–Kvina samme tuning (14 parametre, LA -3, 365 steg per år), og alle Sira–Kvina-tester kjøres på nytt på 131 og 137. Gammel tuning dømmes også på de samme banene for den kalibrerte modellen.
- v1-nettene for n = 16 og n = 32 dømmes mot SDDP fra E, slik at v1-tallene kan rettes.
- n = 32 med 4 faktorer: korreksjonen tunes først på 14 432 s-kuttene og brukes som start for 21 600 og 28 800 s og for det finere gitteret.

**G. De små kaskadene, n = 4, 8 og 16 med 1 faktor** (lagt til kl. 19:30)
- v1 ledet med bare 0,010 til 0,014 % der, og E viste at SDDP var tunet for svakt. SDDP tunes per magasin som i E, og v1 sine hovednett (`dbell_kas4_P`, `b_kas8_P`, `dbell_kas16_T`) dømmes på nytt.
- v2 trenes fra de samme nettene med det frosne oppsettet (BR = 1, 8 runder, SA = 10 + s, siste iterat), alle fem nett, ingen valg.
- Dømmes én gang på 131 og 137. Faller v1 til uavgjort eller tap, skal det stå rett ut.
- **Kl. 20:27:** det finere gitteret (C) fikk bare rundt 70 sveip på 2 kjerner. Det fortsetter til 36 000 s på 4 kjerner (`v2fin2`) mens GPU-en tuner. Tunes og dømmes på samme måte. Lagt til før noe er dømt for det finere gitteret.
