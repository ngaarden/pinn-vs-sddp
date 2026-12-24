# PINN mot tunet SDDP for vannkraft: samlerapport v1

24. desember 2026. Erstatter alle tidligere versjoner og rapporter. Tallene her er fra kontrollfrøene 71 og 73. All tuning og alle valg er gjort på frø 7. De låste frøene 101 og 103 kjøres én gang etter kodefrysen og står i `SLUTTEST_101_103.md`. Frø 99 er ikke brukt.

## 1. Kort svar

Tabellen viser PINN mot vår sterkeste tunede SDDP, i prosent av samlet verdi (inntekt pluss verdien av restvannet). Positivt tall betyr at PINN er best. Hvert tall er snittet av alle fem treningsfrø, for frø 71 / 73.

| System | SDDP-referanse (fire CPU-kjerner) | PINN, hovedvariant | Med korreksjonslag |
|---|---|---|---|
| Sira–Kvina, 4 magasiner | 3×5×5 noder, 13 201 s | **+0,052 / +0,052 %** | +0,053 / +0,052 % |
| Kaskade n = 4, 1 prisfaktor | 611 s | **+0,008 / +0,010 %** | +0,008 / +0,010 % |
| Kaskade n = 8, 1 prisfaktor | 2702 s, én kjerne | **+0,014 / +0,014 %** | +0,016 / +0,015 % |
| Kaskade n = 16, 1 prisfaktor | 2702 s | **+0,013 / +0,012 %** | +0,021 / +0,019 % |
| Kaskade n = 32, 1 prisfaktor | 2705 s | **−0,002 / −0,003 %** | +0,019 / +0,016 % |
| Kaskade n = 16, 3 prisfaktorer | 3×5×3 noder, 3604 s | **+0,073 / +0,078 %** | +0,077 / +0,083 % |
| Kaskade n = 16, 4 prisfaktorer | 3×3×3×3 noder, 3612 s | **+0,092 / +0,094 %** | +0,096 / +0,099 % |

**Hovedvariant:** Sira–Kvina og systemene med 3–4 prisfaktorer bruker finpuss av nettet direkte på inntekt (`direkte.py`). Systemene med én prisfaktor bruker diskret Bellman (`dbell.py`). For Sira–Kvina, n = 4 og n = 16 var nettene låst i forhåndsplanen. For n = 8 og n = 32 brukes samme regel, men den ble skrevet ned etter at jeg hadde sett resultatene på frø 71. På n = 32 er det en ulempe for PINN, for vanlig PINN med korreksjonslag er bedre der.

**Dette holder:** PINN gir en like god eller litt bedre plan enn vår sterkeste SDDP, etter noen minutter på GPU mot 10 minutter til nesten fire timer på CPU. Forspranget er størst med flere prisfaktorer.

**Dette holder ikke:**
- «PINN er klart bedre enn SDDP.» Forspranget er under 0,1 %.
- «PINN slår den best mulige SDDP-en.» SDDP var ikke helt konvergert på de største systemene, se del 4.
- «Ren PINN er nok.» Uten finpuss, diskret Bellman eller korreksjonslag taper den på kaskadene (del 3).
- «Metoden skalerer uten problemer.» På n = 32 ble ett av fem nett dårlig, og uten korreksjonslag er snittet ikke bedre enn SDDP.
- «PINN tjener mer i virkeligheten.» Historietesten peker den veien, men er for kort.

## 2. Sira–Kvina

### Modellen

Fire magasiner med ekte kapasiteter, tilsig fra NVE og priser fra NO2. `tilsig = sesongnormal × exp(y − v/2)`, der y er én felles værfaktor med halveringstid 7,5 døgn og standardavvik 0,61. Modellen ble låst før noen sammenligning. PINN og SDDP ser de samme tilstandene. Dommeren kjører 20 år med dagssteg, 1024 baner og samme verdi på restvannet for alle.

### Kalibrert modell og feil modell

Alle fem nett, mot SDDP på 13 201 s. Standardfeilen over baner er 0,001–0,002.

| Test | PINN med finpuss | Med korreksjonslag | SDDP uten tuning |
|---|---|---|---|
| Kalibrert, frø 71 | **+0,052 %** | +0,053 % | −0,037 % |
| Kalibrert, frø 73 | **+0,052 %** | +0,052 % | −0,037 % |
| Prisvariasjon × 1,5 | +0,087 % | +0,094 % | −0,056 % |
| Prisvariasjon × 0,7 | +0,060 % | +0,058 % | −0,030 % |
| Tilsig −20 % | +0,022 % | +0,023 % | −0,002 % |
| Tilsig +20 % | +0,122 % | +0,126 % | −0,076 % |
| Tilsig én måned tidligere | +0,105 % | +0,089 % | +0,042 % |
| Værvariasjon × 2 | +0,110 % | +0,118 % | −0,101 % |

Finpussen har en vakt som beholder beste mellomstopp på frø 7. **Vakten ble lagt til etter at jeg hadde sett resultatet på 71 og 73.** Uten vakt er tallene +0,047 / +0,047 %. Begge variantene er med i den låste testen.

### Historie: overlapp med kalibreringen

Tilsigsmodellen er kalibrert på 1991–2020 og prismodellen på 2013–2019. Historietesten for 2013–2025 deler altså åtte år med tilsigskalibreringen. Den rene testen utenfor utvalget er 2021–2025.

| Periode | Inntekt med SDDP | PINN, faktisk rekkefølge | De fem nettene | Andre rekkefølger av tilsigsårene |
|---|---|---|---|---|
| 2013–2025, **overlapper kalibreringen** | 259,4 mill. euro/år | +0,31 % | 0,21 / 0,14 / 0,27 / 0,53 / 0,41 | +0,69 % (−0,62 til +1,89), 35 stk. |
| 2021–2025, **utenfor utvalget** | 435,8 mill. euro/år | +0,51 % | 0,30 / 0,24 / 0,42 / 0,91 / 0,66 | +0,85 % (+0,51 til +1,59), 5 stk. |

Dette er **én** prisbane. De omstokkede årene er ikke uavhengige, så testen kan ikke avgjøre hvem som er best. Fem år er lite, og prisene i 2021–2022 var ekstreme.

### Samme maskinvare: fire CPU-kjerner

| Metode | Tid på fire kjerner | Frø 71 | Frø 73 |
|---|---|---|---|
| SDDP | 202 s | −0,055 % | −0,057 % |
| SDDP | 405 s | −0,047 % | −0,048 % |
| SDDP | 802 s | −0,035 % | −0,037 % |
| SDDP | 2505 s | −0,014 % | −0,014 % |
| PINN, vanlig trening | 60 s | −0,033 % | −0,033 % |
| PINN, vanlig trening | 300 s | +0,016 % | +0,016 % |

SDDP-radene er mot SDDP på 6605 s. PINN-radene er alle fem nett mot SDDP på 13 201 s, som er ca. 0,005 prosentpoeng strengere. **På ett minutt er PINN altså omtrent der SDDP er etter 13 minutter. På fem minutter er den foran alle SDDP-ene.** PINN på CPU har ingen finpuss, og ingen av radene har med tid til tuning eller kompilering.

To av nettene (frø 3 og 4) kom til senere. Med bare de tre første så 60 s bedre ut, −0,015 %. Derfor er alle fem med.

**Én kjerne:** PINN etter 240 s gir −0,030 / −0,029 % mot SDDP på 13 201 s (fem nett, standard batch).

PC-en kjørte også andre jobber under målingene. Tidene er derfor omtrentlige.

**Uten finpuss:** vanlig PINN (60 s GPU) gir +0,023 / +0,023 % mot SDDP på 13 201 s.

## 3. Kaskader

40 år, 100 steg per år, 1024 baner, alle fem nett.

| System | Vanlig PINN | + diskret Bellman | + finpuss på inntekt |
|---|---|---|---|
| n = 4, 1 faktor | −0,032 / −0,031 % | +0,008 / +0,010 % | – |
| n = 8, 1 faktor | −0,042 / −0,041 % | +0,014 / +0,014 % | – |
| n = 16, 1 faktor | −0,037 / −0,039 % | **+0,013 / +0,012 %** | – |
| n = 32, 1 faktor | −0,054 / −0,055 % | **−0,002 / −0,003 %** | – |
| n = 16, 3 faktorer | −0,109 / −0,109 % (tre nett, SDDP 1805 s) | +0,002 / +0,009 % | +0,073 / +0,078 % |
| n = 16, 4 faktorer | −0,100 / −0,101 % (tre nett, SDDP 1811 s) | +0,002 / +0,004 % | +0,092 / +0,094 % |

- **Trening på GPU:** 60 s vanlig trening og 60 s diskret Bellman per nett. Finpussen tar 1,5–2,5 minutter til.
- **Vanlig PINN med korreksjonslag** er foran SDDP på alle fire: +0,008 / +0,010 % (n = 4), +0,011 / +0,011 % (n = 8), +0,018 / +0,016 % (n = 16) og +0,027 / +0,024 % (n = 32). På n = 32 er det den beste varianten.
- **n = 32:** nettene ligger på −0,069 / +0,019 / +0,016 / +0,014 / +0,012 % (frø 71). Det første ble ødelagt av diskret Bellman, og det ble synlig allerede på frø 7. Det er med i alle snitt.
- **Uten tuning** ligger SDDP 0,19–0,22 % bak seg selv med tuning på n = 16 med flere faktorer. SDDP får altså mye hjelp av tuningen.

**Hvorfor vanlig PINN ligger bak:** den lærer en likning i kontinuerlig tid, men dømmes med steg på 3,65 dager. På n = 4 krympet avstanden fra 0,014 til 0,002 % da steget ble åtte ganger kortere. Diskret Bellman lærer med dommerens eget steg og fjerner avstanden.

### Trengs PINN-treningen?

Samme finpuss på inntekt fra ulike startpunkter. Tallene er frø 71 / 73.

| Start | Sira–Kvina, 20 runder (SDDP 6605 s) | n = 16, 3 faktorer (SDDP 3604 s) |
|---|---|---|
| Tilfeldig nett | −13,8 % | – |
| Enkel startregel | −2,45 % | – |
| Nett tilpasset SDDP sin verdifunksjon | −0,03 % | +0,006 / +0,005 %, 60 runder |
| **PINN** | **+0,057 / +0,056 %** | **+0,073 / +0,078 %**, 20 runder |

Finpussen alene forklarer altså ikke resultatet. Raden med SDDP-start har tre nett.

## 4. Hvor sterk er SDDP?

SDDP er vår egen C++-kode med uendelig horisont, 11 parametre tunet på simulert inntekt og valg mellom flere gitter og fremsyn. Referansen er alltid den som er best på frø 7. Regelen, skrevet på forhånd, var at SDDP regnes som konvergert når dobbelt tid gir under 0,005 %.

| System | Mer tid | Gevinst på frø 7 | Konvergert? |
|---|---|---|---|
| Sira–Kvina | 3307 → 6605 s | +0,007 % | Nei |
| Sira–Kvina | 6605 → 13 201 s | +0,0065 % | **Nei** |
| n = 32, 1 faktor | 1200 → 2705 s | +0,011 % | **Nei** |
| n = 16, 1 faktor | 1202 → 2702 s | +0,0048 % (+0,007 % på frø 71) | På grensen |
| n = 16, 3 faktorer | 1805 → 3604 s | ca. +0,007 % (frø 71/73) | **Nei** |
| n = 16, 4 faktorer | 1811 → 3612 s | ca. +0,010 % (frø 71/73) | **Nei** |

På Sira–Kvina ga hver av de to siste doblingene omtrent like mye. Med den farten trengs mange doblinger til før forspranget på 0,052 % er borte, men dette er en fremskrivning, ikke et bevis. Forhåndsplanen stoppet ved 13 200 s.

**Prisgitter:**

| System | Finere gitter mot referansen, frø 71 / 73 |
|---|---|
| n = 16, 3 faktorer: 5×5×3 mot 3×5×3, samme tid | −0,016 / −0,018 % (dårligere) |
| n = 16, 4 faktorer: 3×5×3×3 mot 3×3×3×3, samme tid | −0,035 / −0,037 % (dårligere) |
| n = 4, 4 faktorer: 3×5×3×3 (2507 s) mot 3×3×3×3 (1500 s) | **+0,014 / +0,013 % (bedre)** |
| n = 4, 4 faktorer: 5×3×3×3 (2503 s) mot 3×3×3×3 (1500 s) | +0,003 / +0,003 % (bedre) |

På n = 16 rekker ikke det fine gitteret å bli ferdig. På n = 4, der det rekker det, er det litt bedre. **SDDP med fire faktorer på n = 16 er derfor trolig begrenset av gitteret**, og en del av forspranget på 0,09 % kan skyldes det. På n = 4 var effekten 0,013 %, altså en sjudel av forspranget. Jeg vet ikke hvor stor den er på n = 16.

**SDDP.jl:** på en liten Sira–Kvina-modell (3×1×3 noder) ga SDDP.jl 0,109 % lavere verdi enn vår SDDP etter 1217 s mot 90 s på én kjerne. SDDP.jl var ikke konvergert, så dette viser bare at vår SDDP ikke er en svak referanse.

**SDDP sin egen grense:** på Sira–Kvina var avstanden mellom grensen og simulert verdi høyst 0,47 % (SDDP på 3307 s, i dens egen modell).

## 5. Garantert avstand til det optimale

| System, 1 prisfaktor | Vanlig PINN er høyst så langt fra optimum |
|---|---|
| Parallell n = 4 | 0,45 % |
| Kaskade n = 4 | 0,85 % |
| Parallell n = 8 | 1,52 % |
| Kaskade n = 8 | 2,95 % |

Grensene er mye grovere enn forskjellen mellom metodene og kan ikke avgjøre hvem som er best. De gjelder i kontinuerlig tid. Et ledd i dem er funnet med numerisk søk og er ikke bevist. Det finnes ingen grense for Sira–Kvina eller flere prisfaktorer.

## 6. Feil som ble funnet og rettet

| Feil | Følge | Retting |
|---|---|---|
| Restvannet var verdt null | Det lønte seg å tømme magasinene mot slutten | Samme verdi på restvannet for alle (`hale.py`). Verdi fra SDDP eller PINN gir samme svar innen 0,001 prosentpoeng på Sira–Kvina |
| Tilsigsstøy ga gratis vann på Sira–Kvina | SDDP fikk 8,3 % av årsenergien gratis | Ny tilsigsmodell som aldri er negativ |
| Varmstart av SDDP med ugyldige kutt | Grensen ble 3 % for lav | Kuttene byttes ut i de første sveipene. Rammet én forkastet kjøring |
| Feil skala i modellfeil-testene | PINN så ut til å tape 0,5–0,8 % | Policyen bruker skalaen den er trent med |
| n = 16 ble dømt med feil fremsyn for SDDP | Feil tall | Kjørt på nytt, og den gamle loggen er merket `FEIL` |
| Tilfeldige baner avhang av GPU-bremsen | Ulik støy ved ulik brems, aldri mellom metodene i samme dom | Fast blokkstørrelse i `fp_gpuk.py`. De historiske filene `gpuk.py` og `fp_gpuk_klem.py` har fortsatt den gamle koden |
| Adam klarte ikke å tilpasse startnettene i ablasjonen | Urettferdig ablasjon | Byttet til Gauss–Newton |
| Repoet kjørte ikke fra en ren kopi | Ingen andre kunne kjøre det | `bygg.py` og en egen kopi av systemkoden i `floquet/`. 43 712 verdier er bit-identiske, og en ren kopi ga samme SDDP-grense |

## 7. Kontroller

| Kontroll | Resultat |
|---|---|
| Uavhengig revisor i float64 (`revisor.py`), vannbalanse og inntekt | avvik ca. 1e-7 for PINN og SDDP |
| HJB-residual mot float64-autodiff | største avvik 5e-5 |
| GPU-simulator mot Python/SLSQP | største avvik 4e-7 |
| C++-kuttutvalg mot numpy | identisk |
| Gratis vann på konstruerte systemer | høyst 0,004 % av årsenergien |
| Hele samledommen kjørt to ganger | sju systemer, største avvik 8e-15 |

## 8. Spørsmål fagfeller vil stille

1. **Får begge like mye hjelp?** Nei, ikke helt. SDDP har 11 parametre tunet på inntekt. Finpussen justerer hele nettet (2213–3249 vekter) på inntekt. SDDP-kuttene kunne fått samme behandling, og det er ikke prøvd. Diskret Bellman har ikke dette problemet, og der er forspranget høyst rundt 0,02 %.
2. **Er SDDP konvergert?** Nei, se del 4.
3. **Er tidene sammenlignbare?** Bare CPU-tabellen i del 2. GPU mot CPU er ikke samme maskinvare. SDDP kan også gjøres raskere på flere kjerner.
4. **Er modellen realistisk?** Delvis. Magasinene i Kvina-grenen, pumping, minstevannføring, fallhøyde og reservemarkeder mangler. Én værfaktor er en forenkling, for målte korrelasjoner mellom seriene er 0,31–0,49. Kaskadene er konstruerte.
5. **Er kontrollfrøene brukt opp?** De er sett mange ganger. Derfor finnes den låste testen på 101 og 103.
6. **Hva betyr standardfeilen?** Feilen over baner gjelder faste nett. Feilen over treningsfrø har bare fem nett bak seg og er grov.
7. **Er dette nytt?** Enkeltdelene er kjent. Så vidt vi vet er det ingen som har målt en HJB-PINN mot tunet SDDP på kaskader med samme dommer og samme tilfeldige tall. Se [LITTERATUR.md](LITTERATUR.md). Artiklene der må leses skikkelig før innsending.

## 9. For å kontrollere arbeidet

Les i denne rekkefølgen: [fp_sim.cu](fp_sim.cu) med [fp_vegg.h](fp_vegg.h), [hale.py](hale.py), [laast_sluttest.py](laast_sluttest.py), [ev_sddp.py](ev_sddp.py) med C++-kjernene, [ev.py](ev.py) med [ekte_vaer.py](ekte_vaer.py), og til slutt [dbell.py](dbell.py) og [direkte.py](direkte.py).

Rådata for hovedtabellen er `natt/ev/slutt_kontroll.json`, med verdien for hvert nett og `sha256` for SDDP-kuttene. Historie og feil modell står i `natt/ev/domH_Y13200.log`, konvergens i `natt/ev/frys_n16.log` og `frys_n32.log`, og gitter i `natt/ev/dom_n4_d4_full_LS1.log`. Reglene står i [FORHAANDSPLAN.md](FORHAANDSPLAN.md).
