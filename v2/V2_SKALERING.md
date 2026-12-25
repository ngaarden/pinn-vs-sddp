# V2-skalering: adjungert trening på større vassdrag

Kjørt 24. og 25.12.2026 på RTX 2080. Plan og dommerregel ble skrevet før kontrollfrøene ble brukt (`PLAN_SKALERING.md`).

## Kort svar

- **v2 er bedre enn tunet SDDP på alle fire kaskader.** Hele 95 %-intervallet ligger over null på begge frø, for alle fem nett.
- **n = 32 er stabilt nå.** I v1 lå ett nett på −0,07 % og metoden endte uavgjort. Nå ligger de fem på +0,034 til +0,050 %.
- **Sira–Kvina tåler modellfeil.** v2 er foran i alle sju testene og på ekte historie, også når bare 2021–2025 regnes med.
- **Tallene er små.** Ledelsen er 0,05–0,14 % av inntekten i en modell, mot en SDDP med begrensninger som står under «Forbehold».

## Kaskader: gevinst mot tunet SDDP

Snitt av fem treningsfrø, i prosent av SDDP-inntekten, med 95 %-intervall. 1024 baner × 40 år per frø. Alle policyer får samme støy og samme verdi på restvannet.

| Kaskade | SDDP, regnetid | Første frø | Andre frø | Samlet | Nett over null på begge frø |
|---|---|---|---|---|---|
| n = 16, 3 prisfaktorer | 3 604 s, 388 sveip | +0,109 ± 0,004 | +0,110 ± 0,003 | **+0,110 ± 0,003** | 5 av 5 |
| n = 16, 4 prisfaktorer | 3 612 s, 221 sveip | +0,135 ± 0,005 | +0,135 ± 0,005 | **+0,135 ± 0,004** | 5 av 5 |
| n = 32, 1 prisfaktor | 2 705 s, 362 sveip | +0,046 ± 0,009 | +0,048 ± 0,008 | **+0,047 ± 0,009** | 5 av 5 |
| n = 32, 4 prisfaktorer | 14 432 s, 235 sveip | +0,146 ± 0,008 | +0,143 ± 0,008 | **+0,144 ± 0,007** | 5 av 5 |

Frøene er 89 og 97, og 107 og 109 for n = 32 med 4 faktorer. Den siste raden ble dømt 25.12 mot en lengre SDDP, etter en plan som ble låst før kjøringen.

### Hvert treningsfrø, samlet over begge kontrollfrø

Banestøyen per nett er ± 0,001 til 0,005.

| Kaskade | Nett | s0 | s1 | s2 | s3 | s4 | Snitt |
|---|---|---|---|---|---|---|---|
| n = 16, 3 faktorer | v1 | +0,078 | +0,073 | +0,077 | +0,077 | +0,070 | +0,075 |
| | v1 med korreksjonslag | +0,082 | +0,079 | +0,081 | +0,080 | +0,076 | +0,080 |
| | **v2** | +0,111 | +0,111 | +0,109 | +0,109 | +0,109 | **+0,110** |
| n = 16, 4 faktorer | v1 | +0,084 | +0,099 | +0,101 | +0,096 | +0,080 | +0,092 |
| | v1 med korreksjonslag | +0,089 | +0,103 | +0,104 | +0,097 | +0,092 | +0,097 |
| | **v2** | +0,132 | +0,135 | +0,136 | +0,136 | +0,136 | **+0,135** |
| n = 32, 1 faktor | v1 | −0,070 | +0,018 | +0,015 | +0,012 | +0,010 | −0,003 |
| | v1 med korreksjonslag | −0,011 | +0,028 | +0,025 | +0,019 | +0,025 | +0,017 |
| | v1, bare 60 s, med korreksjonslag | +0,022 | +0,029 | +0,024 | +0,027 | +0,023 | +0,025 |
| | **v2** | +0,034 | +0,050 | +0,050 | +0,050 | +0,050 | **+0,047** |
| n = 32, 4 faktorer | startnett (v1-oppskrift) | −0,313 | −0,263 | −0,260 | −0,130 | −0,114 | −0,216 |
| | **v2** | +0,146 | +0,140 | +0,138 | +0,147 | +0,151 | **+0,144** |

v2 bruker ikke korreksjonslag og trenger ikke SDDP-kutt i egen trening.

### v2 minus v1, parvis på samme baner og treningsfrø

| Kaskade | Mot v1-nettet det startet fra | Mot beste v1-variant |
|---|---|---|
| n = 16, 3 faktorer | +0,035 ± 0,004 | +0,030 ± 0,003 |
| n = 16, 4 faktorer | +0,043 ± 0,011 | +0,038 ± 0,007 |
| n = 32, 1 faktor | +0,050 ± 0,038 | +0,022 ± 0,007 |
| n = 32, 4 faktorer | +0,361 ± 0,106 | ingen v1-variant finnes |

Uten v2-treningen taper altså n = 32 med 4 faktorer klart mot SDDP. Det er der metoden betyr mest.

### n = 32 med 4 faktorer: hvor mye skyldes en uferdig SDDP?

| SDDP-regnetid | Sveip | v2 foran, frø 89 og 97 | v2 foran, frø 107 og 109 |
|---|---|---|---|
| 1 818 s (de 30 minuttene i oppdraget) | 36 | +0,301 ± 0,009 | ikke kjørt |
| 3 630 s | 69 | +0,220 ± 0,008 | ikke kjørt |
| 7 243 s | 126 | +0,179 ± 0,008 | +0,179 ± 0,008 |
| 10 806 s | 179 | ikke kjørt | +0,154 ± 0,008 |
| **14 432 s** | 235 | ikke kjørt | **+0,144 ± 0,007** |

**SDDP-en er fortsatt ikke konvergert etter 4 timer.** Øvre grense faller ennå (18,177, 18,158 og 18,145 etter 2, 3 og 4 timer).

**Hvor ender ledelsen?** Det er ikke målt, og svaret avhenger av kurven man velger. Tre punkter fra 2 til 4 timer gir omtrent +0,14 % hvis hver time hjelper en fast andel mindre enn den forrige, og omtrent +0,11 % hvis avstanden faller som én delt på tiden. Tre punkter kan ikke skille de to. Et rimelig anslag er +0,11 til +0,14 %.

**Forutsigelsen bommet.** Før kjøringen skrev vi ned ca. +0,16 % mot 4 timer. Målt ble +0,144 %. SDDP hentet altså inn mer enn ventet.

### De andre kaskadene

Der er SDDP langt nærmere ferdig. Tallene er tunet SDDP-inntekt på frø 7, fra v1.

| Kaskade | SDDP-tid | SDDP tjente på den siste økningen | Ledelsen til v2 |
|---|---|---|---|
| n = 16, 3 faktorer | 1 805 → 3 604 s | +0,006 % | +0,110 % |
| n = 16, 4 faktorer | 1 811 → 3 612 s | +0,009 % | +0,135 % |
| n = 32, 1 faktor | 1 200 → 2 705 s | +0,011 % | +0,047 % |

### Trenger metoden SDDP i det hele tatt?

Nei, ikke for n = 16 på frø 7. Startnettene over (`direkte`) brukte SDDP-kutt som restvannverdi i v1. Her er v2 i stedet trent fra diskret Bellman-nett som aldri har brukt SDDP, med samme oppsett og de samme fem treningsfrøene. 512 baner på frø 7:

| Kaskade | Startnett uten SDDP | v2 fra `direkte` | v2 uten SDDP | Forskjell, parvis |
|---|---|---|---|---|
| n = 16, 3 faktorer | +0,004 ± 0,019 | +0,110 ± 0,005 | **+0,110 ± 0,004** | +0,0005 ± 0,0012 |
| n = 16, 4 faktorer | +0,006 ± 0,016 | +0,139 ± 0,007 | **+0,138 ± 0,008** | −0,0008 ± 0,0014 |

Treningen tar da ca. 230 s per nett (60 + 60 + 110 s) i stedet for ca. 500 s. **Dette er utforskende:** frø 7 er også brukt til linjesøk i treningen, og resultatet er ikke kontrollert på friske frø.

### Tid per nett

| Kaskade | Startnett | v2-trening | Sum | SDDP |
|---|---|---|---|---|
| n = 16, 3 faktorer | ca. 400 s | 104 s | ca. 8 min | 60 min |
| n = 16, 4 faktorer | ca. 400 s | 104 s | ca. 8 min | 60 min |
| n = 32, 1 faktor | 100 s | 328–338 s | ca. 7 min | 45 min |
| n = 32, 4 faktorer | 120 s | 372–375 s | ca. 8 min | 241 min |

PINN bruker GPU og SDDP bruker 4 CPU-kjerner, så dette er tid på denne maskinen og ikke en sammenligning av algoritmer. Valg av oppsett på frø 7 og tuning av SDDP er ikke med i tidene. Minnebruken var høyst 2,8 GB.

## Sira–Kvina: modellfeil og historie

Mot `Y13200` (13 201 s, fremsyn 3), frø 89 og 97, 2 × 1024 baner. Gevinst i prosent med 95 %-intervall.

| Test | v1, 5 nett | v2 smale, 5 nett | W1 | W1–W3 | eW1 | eW1–eW3 |
|---|---|---|---|---|---|---|
| Kalibrert modell | +0,051 ± 0,015 | +0,076 ± 0,006 | +0,085 ± 0,002 | +0,083 ± 0,004 | +0,086 ± 0,002 | +0,084 ± 0,003 |
| Prissvingning × 1,5 | +0,090 ± 0,013 | +0,130 ± 0,014 | +0,142 ± 0,003 | +0,141 ± 0,016 | +0,143 ± 0,003 | +0,142 ± 0,012 |
| Prissvingning × 0,7 | +0,058 ± 0,019 | +0,075 ± 0,005 | +0,083 ± 0,002 | +0,080 ± 0,013 | +0,083 ± 0,002 | +0,081 ± 0,011 |
| Tilsig −20 % | +0,021 ± 0,013 | +0,030 ± 0,012 | +0,040 ± 0,001 | +0,039 ± 0,011 | +0,042 ± 0,001 | +0,041 ± 0,009 |
| Tilsig +20 % | +0,119 ± 0,016 | +0,162 ± 0,009 | +0,178 ± 0,003 | +0,173 ± 0,023 | +0,177 ± 0,003 | +0,172 ± 0,022 |
| Tilsig én måned tidligere | +0,104 ± 0,014 | +0,120 ± 0,008 | +0,114 ± 0,003 | +0,119 ± 0,020 | +0,119 ± 0,003 | +0,122 ± 0,017 |
| Dobbel værvariasjon | +0,109 ± 0,024 | +0,178 ± 0,004 | +0,190 ± 0,003 | +0,189 ± 0,004 | +0,188 ± 0,003 | +0,187 ± 0,004 |

W1 og eW1 er ett utvalgt nett hver, så intervallet deres viser bare banestøy. W1–W3 og eW1–eW3 har med variasjonen mellom treningsfrø og er tallene å sitere.

### Ekte historie

| Periode | Nett | Ekte rekkefølge (± over år) | Stokkede år: snitt (lavest til høyest) |
|---|---|---|---|
| 2013–2025, SDDP 259,6 mill. euro/år | v1 | +0,31 ± 0,68 | +0,69 (−0,74 til +2,11) |
| | v2 smale | +0,66 ± 0,64 | +0,87 (−0,57 til +2,26) |
| | W1 | +0,65 ± 0,48 | +0,89 (−0,46 til +1,96) |
| | W1–W3 | +0,71 ± 0,59 | +0,94 (−0,46 til +2,17) |
| | eW1 | +0,65 ± 0,48 | +0,89 (−0,51 til +2,01) |
| 2021–2025, SDDP 436,1 mill. euro/år | v1 | +0,51 ± 1,41 | +0,85 (+0,24 til +1,93) |
| | v2 smale | +0,93 ± 0,97 | +1,17 (+0,62 til +2,14) |
| | W1 | +0,94 ± 0,64 | +1,13 (+0,73 til +2,02) |
| | W1–W3 | +1,01 ± 0,81 | +1,22 (+0,73 til +2,23) |
| | eW1 | +0,94 ± 0,64 | +1,13 (+0,77 til +1,99) |

Stokkede år er 35 rekkefølger for 2013–2025 og 5 for 2021–2025. Dette er støtte, ikke bevis. 2021–2025 er fem år, og årene er ikke uavhengige. 2013–2025 overlapper med årene modellen er kalibrert på. v1-tallene ble gjenskapt nøyaktig, så testen er den samme som i v1.

## Metoden

Vannverdien er optimal når prisen i dag er lik forventet skyggepris i morgen. `adjungert_kas.py` måler avviket langs simulerte baner, fører virkningen av framtidige feil bakover i tid, og retter nettet med et vektet Gauss–Newton-steg. Vekten er hvor mye produksjonen reagerer på prisen. For kaskadene er det lagt til fallhøyde, soneledd og støy i magasinene.

Oppsettet ble valgt på frø 7 med ett nett (s0) for n = 16 med 3 faktorer og ett for n = 32 med 1 faktor. Det ble deretter brukt uendret på resten. Siste iterat er brukt overalt, og ingen nett er valgt bort.

### Feil som ble funnet og rettet før kontrollen
- **Støy ved full kant.** Små kystmagasiner er fulle 85–94 % av tiden. Den deriverte av støyen er uendelig der, og skyggeprisen ble feil med opptil 1,0. Nå brukes endelige differanser. Etterpå ble målt gevinst lik forutsagt (+0,0017 mot +0,0016 %).
- **Prisendring i tilstander som sjelden besøkes** fikk Gauss–Newton-steg til å feile. Det er løst med en straff på prisendringer i jevnt spredte tilstander.
- **Feil som vokste bakover i tid** for n = 16 begrenses med et tak på 0,3.

Gjenværende avvik for n = 32: skyggeprisen er fortsatt inntil 0,28 feil for ett magasin når det er fullt. Den påvirker bare treningen. Alle resultater kommer fra vanlig simulering med v1 sin uendrede dommer.

## Forbehold

1. **SDDP er ikke konvergert** for n = 32 med 4 faktorer, selv etter 4 timer. Ledelsen mot en ferdig SDDP er trolig lavere enn +0,144 %. For de andre kaskadene er det lite igjen å hente (se over).
2. **SDDP bruker et grovt prisgitter**, for eksempel 3 nivåer per faktor. En del av ledelsen kan være gitterfeil. Finere gitter ga dårligere resultat for n = 16 på samme tid, men er ikke prøvd for n = 32 med 4 faktorer.
3. **Ulik tilpasning.** v2-nettene er trent direkte mot inntekt langs simulerte baner, med svært mange parametre. SDDP får en korreksjon med 11 parametre, tunet på frø 7. Den er verdt 0,07 til 0,28 % for de lengste kjøringene, så SDDP er ikke stilt svakt, men tilpasningen er ikke like fri.
4. **Startnettene for n = 16 brukte SDDP-kutt som restvannverdi** i v1. v2-treningen gjør det ikke, og n = 32 gjør det ikke i noe ledd. På frø 7 gir n = 16 helt uten SDDP samme resultat (se over).
5. **89 og 97 er ikke friske for Sira–Kvina.** De ble brukt én gang der i runde 2. For kaskadene var de friske. Etter denne rapporten er de brukt opp overalt, og det samme gjelder 107 og 109.
6. **Restvannverdien** kommer fra SDDP-kuttene. Med verdien fra et PINN-nett i stedet endres gevinsten med høyst 0,0013 prosentpoeng.
7. **s0 for n = 32** ble også brukt til å velge straffen. s1–s4 ble ikke brukt til valg og ligger ikke lavere.
8. **Syntetiske vassdrag.** n = 16 og n = 32 er konstruerte kaskader, ikke ekte anlegg.
9. **To korte overlapp av GPU-prosesser** skjedde under utviklingen på frø 7. De kan ha påvirket tider der, ikke resultatene. En lås hindrer det nå, og ingen av tidene over er fra de kjøringene.

Låst testfrø 99 er ikke rørt. 101 og 103 er ikke kjørt på nytt.

## Gjenta

```powershell
$env:FP_FRI="1"; $env:FP_EKS="3"; $env:CORES="0F"; $env:SA="11"; $env:BR="1."; $env:LAMS="(1e-4,1e-3,1e-2,1e-1)"
python -u v2/experiments/c_adj_kas.py 32 1 nett/b_kas32_P_s1.npy v2_n32_d1_s1 8
python v2/experiments/kas_dom_v2.py merke 32 1 7 1024 ../pinn_vs_sddp/natt/ev/par_n32_frys.json "v2=v2/nett/kas/v2_n32_d1_s*.npy"
python v2/analysis/kas_tabell.py
```

- Kaskaderesultater: `results/kasdom_*.json`, logger i `logs/kasdom_*.log`. Sira–Kvina: `results/robust.json` og `analysis/robust_tabell.py`.
- Nett: `nett/kas/v2_*.npy`, med sjekksummer i `results/frys_kas_sha256.txt`.
- SDDP-kuttene for n = 32 med 4 faktorer ligger bare lokalt i `kutt/evk/` (68–122 MB per fil), siden mappa ikke er med i git.
