# Pilot: flere prisfaktorer, og parallellmodellen på nytt med lik regel

22. desember 2026. Runde 1 og 2: kl. 14.36–15.45. Runde 3: kl. 16.31–19.17. Modell og plan står i [PRISFAKTOR_PLAN.md](PRISFAKTOR_PLAN.md). Dette er en pilot, ikke et artikkelresultat. De låste testfrøene er ikke brukt.

## Kort svar

- **PINN er mye raskere til en gitt kvalitet.** På n = 4 (én prisfaktor) gir 5 s trening på GPU en verdi SDDP ikke når på 13 minutter med fire CPU-tråder. På n = 16 gir 20 s en verdi SDDP ikke når på 29 minutter.
- **At PINN gir høyere verdi enn en *konvergert* SDDP, er ikke vist.** PINN leder i alle kjøringer på parallellmodellen, men forspranget krymper hver gang SDDP får flere sveip. Målingene passer også med at det går mot null.
- **250 sveip er ikke konvergert.** Det gjelder også tallene i [NATT_RAPPORT.md](NATT_RAPPORT.md).
- **Treningstiden øker lite med antall prisfaktorer.** På parallellmodellen, n = 4, er PINN innen 0,02 % av sitt eget langtrente nivå etter 5 s for alle antall fra 1 til 8. Kaskaden er mer ujevn.
- **To faktorer:** PINN leder med +0,063 % på n = 4 og +0,100 % på n = 8, men bare mot 250 sveip.

## Parallellmodellen med lik forbitappingsregel

PINN over tunet SDDP. Kaldstart, fem treningsfrø, 40 år. SDDP er tunet på frø 7, og for n ≤ 16 fra to startpunkter. Tallene er snitt av de nye kontrollfrøene 61 og 67. 4096 baner for n ≤ 8, ellers 2048. Standardfeilen er høyst 0,002 prosentpoeng. SDDP-tiden er fire CPU-tråder uten tuning.

| n | Faktorer | PINN-tid | SDDP, 250 sveip | PINN over SDDP | Dårligste nett |
|---|---|---|---|---|---|
| 4 | 1 | 5 s | 141 s | +0,028 % | +0,027 % |
| 8 | 1 | 10 s | 316 s | +0,046 % | +0,043 % |
| 16 | 1 | 20 s | 716 s | +0,078 % | +0,073 % |
| 32 | 1 | 60 s | 3016 s | +0,109 % | +0,100 % |
| 4 | 2 | 10 s | 225 s | +0,063 % | +0,061 % |
| 8 | 2 | 20 s | 492 s | +0,100 % | +0,097 % |

### Forspranget krymper når SDDP får mer tid

Én prisfaktor. SDDP er tunet på nytt for hver rad.

| n | Sveip | SDDP-tid | PINN over SDDP |
|---|---|---|---|
| 4 | 125 | 57 s | +0,033 % |
| 4 | 250 | 141 s | +0,028 % |
| 4 | 500 | 354 s | +0,023 % |
| 4 | 887 | 781 s | **+0,020 %** |
| 8 | 125 | 126 s | +0,055 % |
| 8 | 250 | 316 s | +0,046 % |
| 16 | 125 | 283 s | +0,095 % |
| 16 | 250 | 716 s | +0,078 % |
| 16 | 482 | 1751 s | **+0,066 %** |
| 32 | 125 | 1303 s | +0,140 % |
| 32 | 250 | 3016 s | +0,109 % |

**Hvor ender det?** Jeg tilpasset `grense + b · sveip^(−p)`. Svaret avhenger av p, og det er for få punkter til å bestemme p sikkert:

| p | Grense n = 4 | Grense n = 16 |
|---|---|---|
| 0,25 (passer best) | −0,002 % | −0,005 % |
| 0,5 | +0,012 % | +0,037 % |
| 1 | +0,019 % | +0,058 % |

Grensen kan altså være null. At forspranget vokser med n ved et fast antall sveip, kan derfor bare bety at SDDP trenger flere sveip på store systemer.

**Finere prisgitter hjelper ikke SDDP ved én faktor.** 9 noder i stedet for 5, med 250 sveip, gir +0,027 % på n = 4 og +0,048 % på n = 8.

**Følge for kaskaden:** der ble SDDP også stoppet på 250 sveip, og PINN ledet bare med 0,02–0,03 % med likt korreksjonslag. Den ledelsen er ikke sikker før SDDP har fått flere sveip.

## Treningstid for 1–8 prisfaktorer

n = 4. Tabellene viser avstand til to PINN-nett trent i 60 s (parallelt) eller 90 s (kaskade), for det dårligste av tre treningsfrø. Dømt på frø 53 og 59.

| Faktorer, parallelt | 1 s | 2 s | 3 s | 5 s | 10 s |
|---|---|---|---|---|---|
| 1 | −0,028 | −0,003 | −0,004 | −0,001 | −0,001 |
| 2 | −0,062 | −0,039 | −0,055 | −0,008 | −0,005 |
| 3 | −0,274 | −0,045 | −0,029 | −0,008 | −0,004 |
| 4 | −0,111 | −0,052 | −0,026 | −0,007 | −0,001 |
| 5 | −0,212 | −0,044 | −0,026 | −0,018 | −0,008 |
| 6 | −0,350 | −0,078 | −0,014 | −0,006 | −0,006 |
| 7* | −0,095 | −0,034 | −0,023 | −0,020 | −0,014 |
| 8 | −0,152 | −0,045 | −0,018 | −0,010 | −0,007 |

| Faktorer, kaskade | 2 s | 4 s | 6 s | 10 s | 20 s |
|---|---|---|---|---|---|
| 1 | −0,484 | −0,070 | −0,120 | −0,051 | −0,006 |
| 2 | −0,801 | −0,394 | −0,109 | −0,115 | −0,075 |
| 4 | −0,391 | −0,180 | −0,368 | −0,084 | −0,042 |
| 8 | −0,398 | −0,286 | −0,095 | −0,073 | −0,030 |

Alle tall i prosent. \* To av kjøringene med 7 faktorer rakk færre steg enn de andre (185 mot ca. 290 på 5 s, og 493 mot ca. 590 på 10 s). Noe annet brukte trolig maskinen da, så raden er litt for svak.

**Forbehold:**
- Referansen er PINN selv. Testen viser hvor raskt den når sitt eget nivå, ikke at nivået er riktig.
- Faktor 5–8 er valgt av meg, har standardavvik 0,10 og er ikke kalibrert mot markedet.
- Bare n = 4 er målt.

**Kontroll mot SDDP ved mange faktorer** (parallelt, n = 4, PINN trent i 10 s, frø 53 og 59):

| Faktorer | Noder per faktor | Sveip | SDDP-tid | PINN over SDDP |
|---|---|---|---|---|
| 4 | 3 | 40 | 268 s | +0,127 % |
| 4 | 2 | 60 | 86 s | ca. +0,21 % |
| 6 | 2 | 60 | 323 s | +0,217 % |

To noder per faktor er for grovt. Det koster SDDP ca. 0,09 % ved 4 faktorer. SDDP har også for få sveip her. Tabellen viser at PINN ikke faller sammen med mange faktorer, men tallene er ikke et rettferdig mål på forspranget. 8 faktorer er ikke sjekket mot SDDP.

## Årsaken til +0,22 %

| Test, to faktorer, parallell | PINN over SDDP |
|---|---|
| Utgangspunkt fra runde 1 (65 prisnoder) | +0,224 % |
| Uten fallhøyde (β = 0) | +0,221 % |
| Med fallhøyde, bedre gitter, gammel regel | +0,207 % |
| Med fallhøyde, bedre gitter, **lik forbitappingsregel** | **+0,097 %** |
| Samme, SDDP med 148 sveip i stedet for 60 | +0,077 % |

**Hva som var galt.** `fp_vegg.h` har en egen gren for parallelle magasiner: «ingen frivillig forbitapping, bare flom». Et fullt magasin må da kjøre tilsiget gjennom turbinen, også når prisen er så lav at det går med tap. SDDP-ukemodellen hadde derimot fri forbitapping uten kostnad. SDDP satte derfor aldri vannverdien under null. PINN gjorde det, for eksempel −0,22 mot +0,02 ved lav langtidspris og 85 % fullt magasin.

**Hvorfor det vokser med en langsom prisfaktor.** Prisen kan bli liggende lavt lenge, så tvungen kjøring koster oftere. Med én faktor flytter regelen bare gapet fra 0,058 til 0,049 %.

**Hvorfor kaskaden ikke hadde gapet.** Der var forbitapping tillatt, med samme kostnad, i simulator, PINN og SDDP hele tiden.

**Rettingen.** Forbitapping er nå tillatt likt i alle tre, med samme kostnad som i kaskaden (`eb = eps/2`). Den nye fordelingen stemmer med SLSQP i 300 av 300 tilstander. Den motsatte rettingen, å forby forbitapping også i SDDP, gir et ikke-konvekst ukeproblem som vanlig SDDP ikke kan løse.

**Resten:** med 250 sveip er det igjen +0,063 % ved to faktorer og +0,028 % ved én. Minst en del av dette er manglende konvergens i SDDP.

## Bedre prisgitter

I runde 1 holdt dommeren vannverdien konstant utenfor ytterste prisnode. Med 3 noder skjedde det ved ±1,4 standardavvik. Nå fortsetter den lineært ut til ±3 standardavvik. Nodene er fortsatt Rouwenhorst-noder, som treffer betinget forventning og varians eksakt.

| Gitter, to faktorer (parallell, gammel regel) | Verdi mot 5×3 med forlengelse |
|---|---|
| 5×3 (15 noder) | 0 |
| 3×7 (21 noder) | −0,009 % |
| 5×13 (65 noder) | −0,014 % |

15 noder er altså nok når kanten behandles riktig. SDDP trenger ikke flere noder av den grunn. Jeg har ikke laget et kvantisert gitter i egen C++-kode, og 3 noder per faktor er ikke kontrollert mot tettere gitter ved 3 og 4 faktorer.

## Runde 2: 1–4 faktorer mot SDDP med 40–60 sveip

**SDDP har for få sveip her.** Bruk tabellen over med 250 sveip der den finnes.

Kaldstartet PINN mot tunet C++-SDDP. 40 år, 2048 baner, parvis på frø 53 og 59, snitt av tre treningsfrø, SDDP tunet på frø 7. Positivt tall betyr at PINN er best. Standardfeilen er høyst 0,002 prosentpoeng.

| Faktorer | Prisnoder | Parallell: PINN | PINN-tid | SDDP-tid | Kaskade: PINN | med korreksjon | PINN-tid | SDDP-tid |
|---|---|---|---|---|---|---|---|---|
| 1 | 5 | +0,049 % | 10 s | 20 s | −0,024 % | +0,031 % | 20 s | 25 s |
| 2 | 5×3 | +0,097 % | 10 s | 60 s | −0,029 % | +0,049 % | 20 s | 49 s |
| 3 | 3×3×3 | +0,106 % | 10 s | 165 s | −0,017 % | +0,065 % | 20 s | 86 s |
| 4 | 3×3×3×3 | +0,125 % | 10 s | 268 s** | +0,008 % | +0,078 % | 20 s | 162 s** |

\** 40 sveip, ellers 60.

- Korreksjonslaget endrer nesten ingenting på parallellmodellen (under 0,002 %).
- PINN-tiden er et fast budsjett på én GPU. SDDP-tiden er fire CPU-tråder uten tuning, og delvis målt mens GPU-jobber gikk.
- **SDDP har for få sveip til å være sluttreferanse.** Med 212 sveip (110 s) faller PINN-forspranget ved én faktor fra +0,049 til **+0,035 %**. Med 148 sveip (110 s) faller det ved to faktorer fra +0,097 til **+0,077 %**.

### `fast_sddp`

Egen, lineær 52-ukersmodell. Tallene kan ikke sammenlignes direkte med tabellen over.

| Faktorer | Noder | Tid | Status | Grense | Verdi på kontinuerlige baner |
|---|---|---|---|---|---|
| 1 | 100 | 8,6 s | konvergert | 1,3543 | 1,3531 |
| 2 | 100 | 8,0 s | konvergert | 1,3602 | 1,3585 |
| 3 | 100 | 90 s | tidsgrense, ikke konvergert | 1,3786 | 1,3727 |
| 4 | 100 | 90 s | tidsgrense, ikke konvergert | 1,3850 | 1,3775 |

Mer tid hjelper lite på verdien. Fra 25 til 90 s stiger den med 0,03 % ved tre faktorer og 0,02 % ved fire. Avstanden til den øvre grensen er fortsatt 0,4–0,5 % etter 90 s, mot omtrent 0,1 % ved én og to faktorer. Grensen gjelder gitteret og ikke de kontinuerlige banene, så den er bare veiledende.

25 noder ga 0,04–0,06 % lavere verdi enn 100 noder ved 2–4 faktorer. Der var 3 og 4 faktorer stoppet etter 25 s.

## Anbefaling

**Vent med kodefrys og låst sluttest.** Først må det avgjøres hva artikkelen skal påstå.

1. **Gjør hastighet til hovedpåstanden:** «samme eller bedre driftsverdi på sekunder, der tunet SDDP bruker mange minutter». Den holder i alle kjøringene på parallellmodellen. Skriv også at PINN bruker GPU og SDDP fire CPU-tråder.
2. **Ikke skriv at PINN slår konvergert SDDP i verdi.** Det tåler ikke tallene over.
3. **Kjør kaskaden med flere SDDP-sveip**, n = 4 og 16, som her. Kaskaden er den mest realistiske modellen, og marginen der er minst. Regn med omtrent en time.
4. **Kalibrer prisfaktorene** før flere faktorer blir et artikkelresultat.
5. **Så kodefrys og låst sluttest**, med en fast regel for når SDDP regnes som ferdig.

## Kontroller

| Kontroll | Resultat |
|---|---|
| Ny kode mot gammel, én faktor (runde 1) | residualavvik høyst 8,2e-6; simulering høyst 2e-7 relativt |
| Residual mot autodiff i float64, 1–4 faktorer (runde 1, gammel regel) | relativt avvik høyst 1e-4 |
| Samme med ny forbitappingsregel | største avvik høyst 6e-4 av gjennomsnittlig residual |
| Vannfordeling mot SLSQP, gammel og ny regel | 300 av 300 like for begge |
| Residual mot autodiff, ny regel, 5–8 faktorer (n = 4) og n = 8, 16, 32 | høyst 2,2e-4 av gjennomsnittlig residual |
| SDDPs ukeproblem mot HiGHS (runde 1) | høyst 4e-7 |

**Forkastede kjøringer:** kl. 16.40–16.46 gikk to GPU-jobber samtidig på grunn av en feil i skriptet mitt. Alle berørte målinger ble slettet eller flyttet til `natt/fp/forstyrret/` og kjørt på nytt.

Runde 1 står i `natt/fp/PRISFAKTOR_PILOT_v1.md`, runde 2 i `natt/fp/PRISFAKTOR_PILOT_v2.md`. Tallene der for 2–4 faktorer på parallellmodellen skal ikke brukes. Rådata: `natt/fp/endelig_*.json`, `natt/fp/skal_*.json`, `natt/fp/v_*.npz`, `natt/fp/fri_*.log`, `natt/fp/fast90.log`. Ny regel slås på med `FP_FRI=1`, og forlengelsen med `FP_EKS=3`. Ikke kjør `fp_lag.py` på nytt, for den overskriver disse endringene.
