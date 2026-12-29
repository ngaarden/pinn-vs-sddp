# Pilot: 1–4 prisfaktorer på n = 4

22. desember 2026. Runde 1: kl. 14.36–15.12. Runde 2: kl. 15.16–15.45. Modell og plan står i [PRISFAKTOR_PLAN.md](PRISFAKTOR_PLAN.md). Dette er en pilot, ikke et artikkelresultat.

## Kort svar

- **Omtrent halvparten av gapet på +0,22 % kom av en feil i sammenligningen.** I parallellmodellen fikk ikke simulatoren og PINN slippe vann forbi turbinen frivillig, mens SDDP trodde det var gratis. Med lik regel faller gapet til +0,10 %, og med flere SDDP-sveip til +0,08 %.
- **Fallhøyden er ikke årsaken.** Uten fallhøyde sto gapet på +0,22 %. Hypotesen fra runde 1 var feil.
- **Med lik regel og bedre gitter er PINN fortsatt foran på parallellmodellen:** +0,05 / +0,10 / +0,11 / +0,13 % ved 1 / 2 / 3 / 4 faktorer. Tallene er litt for høye, fordi SDDP ikke er ferdig konvergert. Med flere sveip blir de +0,035 % ved én faktor og +0,077 % ved to.
- **Kaskaden er i praksis jevn** uten korreksjonslag: −0,02 / −0,03 / −0,02 / +0,01 % ved 1 / 2 / 3 / 4 faktorer.
- **Feilen gjelder også parallelltallene i [NATT_RAPPORT.md](NATT_RAPPORT.md).** Bare n = 4 er kontrollert på nytt.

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

**Det som fortsatt ikke er forklart:** rundt 0,08 % ved to faktorer, mot 0,035 % ved én. En del er manglende konvergens, siden SDDP fortsatt ble bedre da testen stoppet.

## Bedre prisgitter

I runde 1 holdt dommeren vannverdien konstant utenfor ytterste prisnode. Med 3 noder skjedde det ved ±1,4 standardavvik. Nå fortsetter den lineært ut til ±3 standardavvik. Nodene er fortsatt Rouwenhorst-noder, som treffer betinget forventning og varians eksakt.

| Gitter, to faktorer (parallell, gammel regel) | Verdi mot 5×3 med forlengelse |
|---|---|
| 5×3 (15 noder) | 0 |
| 3×7 (21 noder) | −0,009 % |
| 5×13 (65 noder) | −0,014 % |

15 noder er altså nok når kanten behandles riktig. SDDP trenger ikke flere noder av den grunn. Jeg har ikke laget et kvantisert gitter i egen C++-kode, og 3 noder per faktor er ikke kontrollert mot tettere gitter ved 3 og 4 faktorer.

## Skalering med antall prisfaktorer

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

**Verken kodefrys eller full flerfaktor-nattkjøring ennå.** Referansen må rettes først.

1. **Kjør parallellmodellen fra natten på nytt med lik forbitappingsregel**, én faktor, n = 4–32, 250 sveip. Uten dette kan ikke påstanden om +0,05–0,08 % stå i en artikkel. På n = 4 er det rettede tallet +0,035 %, ikke +0,049 %.
2. **Ta med to faktorer på n = 4 og 8 i samme kjøring**, med 250 sveip. Da ser vi om de siste 0,08 % overlever.
3. **Så kodefrys og låst sluttest**, hvis tallene holder. Frø 53 og 59 er nå brukt flere ganger, så kjøringen trenger nye kontrollfrø.

Tre og fire faktorer kan vente. SDDP-tiden vokser, men den er fortsatt bare noen minutter på n = 4, så «SDDP er upraktisk» holder ikke her.

## Kontroller

| Kontroll | Resultat |
|---|---|
| Ny kode mot gammel, én faktor (runde 1) | residualavvik høyst 8,2e-6; simulering høyst 2e-7 relativt |
| Residual mot autodiff i float64, 1–4 faktorer (runde 1, gammel regel) | relativt avvik høyst 1e-4 |
| Samme med ny forbitappingsregel | største avvik høyst 6e-4 av gjennomsnittlig residual |
| Vannfordeling mot SLSQP, gammel og ny regel | 300 av 300 like for begge |
| SDDPs ukeproblem mot HiGHS (runde 1) | høyst 4e-7 |

Runde 1 står i `natt/fp/PRISFAKTOR_PILOT_v1.md`. Tallene der for 2–4 faktorer på parallellmodellen skal ikke brukes. Rådata: `natt/fp/v_*.npz`, `natt/fp/fri_*.log`, `natt/fp/fast90.log`. Ny regel slås på med `FP_FRI=1`, og forlengelsen med `FP_EKS=3`. Ikke kjør `fp_lag.py` på nytt, for den overskriver disse endringene.
