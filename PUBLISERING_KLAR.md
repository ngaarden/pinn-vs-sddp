# STATUS 23.12 kl. 20.20: denne rapporten er delvis utdatert

Dagens kjøringer mot sterkere SDDP erstatter tallene under der de overlapper. Kjøringene ble stoppet før alt var ferdig. Forhåndsplanen er [FORHAANDSPLAN.md](FORHAANDSPLAN.md), og litteraturen er i [LITTERATUR.md](LITTERATUR.md).

| System (frø 71 / 73, SDDP på fire CPU-kjerner) | Ren PINN | PINN + finpuss på inntekt |
|---|---|---|
| Sira–Kvina mot SDDP 6605 s | +0,028 / +0,028 % | +0,052 / +0,051 % uten vakt, +0,057 / +0,056 % med vakt |
| n = 16, 3 prisfaktorer mot SDDP 3604 s | +0,002 / +0,009 % (diskret Bellman) | +0,073 / +0,078 % |
| n = 16, 4 prisfaktorer mot SDDP 3612 s | +0,002 / +0,004 % (diskret Bellman) | +0,092 / +0,094 % |
| Kaskade n = 8 mot SDDP 2702 s på én kjerne (flat) | ca. +0,014 % (diskret Bellman) | ikke kjørt |

- **Samme maskinvare, Sira–Kvina:** ren PINN på fire CPU-kjerner gir −0,015 / −0,016 % etter 60 s og +0,023 / +0,023 % etter 300 s mot SDDP på 6605 s (tre nett). SDDP etter 2505 s gir −0,014 %.
- **Revisor ([revisor.py](revisor.py)):** vannbalanse og inntekt regnet på nytt i float64, avvik ca. 1e-7.
- **SDDP.jl på en liten Sira–Kvina-modell:** 0,11 % dårligere enn vår SDDP (1217 s mot 90 s på én kjerne), ikke konvergert.
- **Ablasjon, kontrollfrø:** SDDP-etterligning + finpuss gir −0,03 % på Sira–Kvina (20 runder) og +0,006 / +0,005 % på n = 16 med 3 faktorer (60 runder).
- **SDDP er ikke flat** på Sira–Kvina (dobling ga +0,007 % på frø 7, grensen var 0,005 %).
- **Forkastet:** `dom_n16_d4_fin_FEIL_fremsyn.log` brukte feil fremsyn for SDDP. `abl_*`-loggene på frø 7 blander horisonter, så bruk `domH_abl_*` og `dom_n16_d3_fin.log`.

**Gjenstår:** SDDP på Sira–Kvina fra 9000 til 13 200 s og dom, n = 32 (SDDP og dom), prisgitter 5×3×3×3 på n = 4 og dom, to CPU-nett til, én kjerne på nytt med standard batch, ny samlet rapport. Deretter kodegjennomgang, frys og låst sluttest.

---

# Status før uavhengig gjennomgang

Oppdatert 23. desember 2026 etter nattkjøringen. Erstatter versjonen fra 22. desember, som fortsatt ligger i git-historikken.

Låste testfrø 99, 101 og 103 er ikke brukt. Alt valg og all tuning er gjort på frø 7. Kontrollfrø er 71 og 73.

## Kort svar

**Klar for linje-for-linje-gjennomgang, ikke for kodefrys.** PINN ligger nå likt med eller foran tunet SDDP på alle systemene der begge er dømt med de nye reglene, også uten korreksjonslag. Forspranget er lite, og det krymper når SDDP får mer tid.

| System | SDDP-referanse (tunet, fire tråder) | PINN uten korreksjonslag | PINN med korreksjonslag |
|---|---|---|---|
| Kaskade n = 4, 1 prisfaktor | 800 sveip, 611 s | **+0,011 / +0,010 %** | +0,011 / +0,010 % |
| Kaskade n = 16, 1 prisfaktor | 350 sveip, 1060 s | **+0,018 / +0,018 %** | +0,025 / +0,025 % |
| Kaskade n = 16, 3 prisfaktorer | 205 sveip, 1805 s | **+0,092 / +0,089 %** | +0,097 / +0,093 % |
| Kaskade n = 16, 4 prisfaktorer | 119 sveip, 1811 s | **+0,113 / +0,110 %** | +0,115 / +0,112 % |
| Sira–Kvina, ny tilsigsmodell | 3×5×5 noder, 3307 s | **+0,064 / +0,061 %** | +0,058 / +0,055 % |

Positivt tall betyr at PINN er best. Tallene er for frø 71 / 73. De to første radene bruker diskret Bellman. Radene med flere prisfaktorer bruker diskret Bellman og så finpuss direkte på inntekt. Sira–Kvina bruker bare finpuss på inntekt.

**Påstanden som holder nå:** på vassdrag med mange magasiner og flere prisfaktorer gir PINN en like god eller litt bedre plan enn vår sterkeste SDDP, på noen minutter GPU-tid mot 10–55 minutter på fire CPU-tråder.

**Påstander som ikke holder:**
- «PINN er klart bedre enn SDDP.» Forspranget er høyst rundt 0,1 %, og SDDP var ikke helt konvergert på n = 16 og Sira–Kvina.
- «PINN slår den best mulige SDDP-en.» Med flere prisfaktorer hadde SDDP bare 3–5 prisnoder per faktor.
- «PINN er raskere på samme maskinvare.» På én CPU-kjerne er SDDP best på Sira–Kvina.
- «PINN tjener mer i virkeligheten.» Historietesten peker den veien, men er for kort til å avgjøre det.

## 1. Feil som kunne felt oss, funnet og rettet i natt

| Feil | Hva den gjorde | Retting |
|---|---|---|
| **Vannet som er igjen ved slutten var verdt null** | Lønte seg å tømme magasinene mot slutten. På Sira–Kvina var det meste av gevinsten fra tuning og korreksjonslag bare dette | Dommeren legger til verdien av restvannet, med **samme V for alle** ([hale.py](hale.py)). V fra SDDP og V fra PINN gir samme svar innenfor 0,01 prosentpoeng |
| **Tilsigsstøyen ga bort vann på Sira–Kvina** | SDDP fikk 8,3 % av årsenergien gratis | Ny tilsigsmodell der tilsiget aldri er negativt |
| **Varmstart av SDDP med ugyldige kutt** | Kutt kopiert fra en nabonode kan ligge under sann verdi og blir da aldri fjernet. Grensen V0 ble 3 % for lav | De kopierte kuttene byttes ut i de første åtte sveipene. Bare én avbrutt kjøring var rammet |
| **PINN fikk feil skala i modellfeil-testene** | PINN så ut til å tape med 0,5–0,8 % | Policyen bruker nå skalaen den er trent med |
| **SDDP var satt opp for svakt i første forsøk** | SDDP lå 1 % bak | Flere tilstander per sveip, riktig ekstrapolering og flere varianter av fremsyn |

Tall fra før disse rettelsene, også i `PRISFAKTOR_PILOT.md` og `NATT_RAPPORT.md`, skal ikke brukes.

## 2. Sira–Kvina med værfaktor

**Tilsigsmodell** ([ekte_vaer.py](ekte_vaer.py), låst kl. 03.00 før noen sammenligning): `tilsig = sesongnormal × exp(y − v/2)`, der y er én felles værfaktor.

| Størrelse | Verdi |
|---|---|
| Kalibreringsdata | NVE, daglig, 1991–2020 |
| Halveringstid for været | 7,5 døgn |
| Standardavvik for y | 0,61 |
| Sesongnormal, fire harmoniske | R² ca. 0,99 |
| Variasjon i snitt over 1–365 dager, modell mot data | innenfor ca. 8 % |

Både PINN og SDDP ser y, og begge har den som tilstand. SDDP har 3×5×5 noder (rask pris, langsom pris, vær).

### Resultater

Tunet SDDP er nullpunktet. 20 år med dagssteg, 1024 baner og verdi på restvannet. Fem PINN-nett.

| Test | PINN, vanlig trening (60 s) | PINN + finpuss på inntekt | SDDP uten tuning |
|---|---|---|---|
| Kalibrert, frø 71 | +0,040 % | **+0,064 %** | −0,047 % |
| Kalibrert, frø 73 | +0,037 % | **+0,061 %** | −0,045 % |
| Prisvariasjon × 1,5 | +0,046 % | +0,081 % | −0,083 % |
| Prisvariasjon × 0,7 | +0,068 % | +0,086 % | −0,033 % |
| Tilsig −20 % | +0,005 % | +0,016 % | −0,013 % |
| Tilsig +20 % | +0,120 % | +0,161 % | −0,092 % |
| Tilsig én måned tidligere | +0,113 % | +0,128 % | +0,029 % |
| Værvariasjon × 2 | +0,056 % | +0,132 % | −0,122 % |
| **Historie 2013–2025** | +0,27 % | **+0,30 %** | −0,14 % |

- Standardfeilen er 0,001–0,003 prosentpoeng på de simulerte radene.
- Korreksjonslaget trengs ikke lenger på Sira–Kvina.
- Fire av fem nett ble bedre av finpussen, og ett ble dårligere (+0,024 % på frø 71). Med vakten i del 4 blir snittet +0,069 / +0,066 %.
- Finpussen tar ca. 90 s klokketid per nett med GPU-en dempet til 50 %, i tillegg til 60 s trening.
- **Historien avgjør ikke.** SDDP får 259,2 mill. euro per år. Med samme priser og 35 rekkefølger av tilsigsårene varierer vanlig PINN fra −0,58 til +1,96 % mot SDDP.
- **Forspranget krymper med lengre SDDP.** Mot 1300 s SDDP var vanlig PINN +0,058 / +0,054 %. Mot 3307 s er den +0,040 / +0,037 %. Jeg vet ikke hvor det stopper.

### Én CPU-kjerne

| | Kjernesekunder | Mot SDDP med 420 kjernesekunder |
|---|---|---|
| SDDP, 25 sveip, tunet | 420 (105 s × 4 tråder) | 0 |
| PINN, uten korreksjon, 3 frø | 240 | **−0,033 / −0,039 %** |
| PINN, med korreksjon, 3 frø | 240 | −0,010 / −0,015 % |

**SDDP er best på CPU her**, men den fikk også mer regnetid. Mot den lange SDDP-en ligger CPU-PINN 0,10 % bak. PINN-ens fart kommer fra GPU-en, og det bør stå i artikkelen.

## 3. Mange magasiner og flere prisfaktorer

Kaskade med 16 magasiner i fire vassdrag. SDDP-en er tunet på frø 7 for hver varighet. 40 år, 1024 baner, tre PINN-nett.

### Tre prisfaktorer

| Metode | Tid | Frø 71 | Frø 73 |
|---|---|---|---|
| SDDP, 3×5×3 noder | 1805 s | 0 | 0 |
| SDDP, 3×5×3 noder | 602 s | −0,023 % | −0,021 % |
| SDDP, 3×5×3 noder | 305 s | −0,096 % | −0,097 % |
| SDDP, 3×3×1 noder | 120 s | −0,226 % | −0,242 % |
| PINN, vanlig trening | 60 s GPU | −0,109 % | −0,109 % |
| **PINN + diskret Bellman** | 120 s GPU | **+0,026 %** | **+0,024 %** |
| PINN + diskret Bellman + korreksjonslag | 120 s GPU | +0,082 % | +0,079 % |
| **PINN + diskret Bellman + finpuss på inntekt** | 120 s + finpuss | **+0,092 %** | **+0,089 %** |
| Samme, med korreksjonslag | 120 s + finpuss | +0,097 % | +0,093 % |

Finpussen på inntekt tok ca. 280 s klokketid per nett med GPU-en dempet til 50 %. Vakten var på, men slo aldri inn her.

På 120 sekunder ligger PINN altså 0,25–0,27 % foran SDDP uten korreksjonslag. SDDP trenger rundt en halvtime for nesten å ta den igjen.

### Fire prisfaktorer

| Metode | Tid | Frø 71 | Frø 73 |
|---|---|---|---|
| SDDP, 3×3×3×3 noder | 1811 s | 0 | 0 |
| SDDP, 3×3×3×3 noder | 608 s | −0,004 % | −0,004 % |
| SDDP, 3×3×3×3 noder | 308 s | −0,188 % | −0,190 % |
| SDDP, 3×3×1×1 noder | 121 s | −0,292 % | −0,289 % |
| PINN, vanlig trening | 60 s GPU | −0,100 % | −0,101 % |
| PINN, vanlig trening + korreksjonslag | 60 s GPU | +0,094 % | +0,092 % |
| PINN + diskret Bellman | 120 s GPU | +0,027 % | +0,024 % |
| **PINN + diskret Bellman + finpuss på inntekt** | 120 s + finpuss | **+0,113 %** | **+0,110 %** |

SDDP står nesten stille fra 608 til 1811 s. Da er det trolig prisgitteret med bare tre noder per faktor som begrenser den, ikke antall sveip. **Et finere gitter kan gjøre SDDP bedre**, og det er ikke testet for fire faktorer.

**Forbehold:** n = 16-systemet er konstruert. SDDP går med 35 % CPU-struping om natten, men pausene er trukket fra i tiden. Tuning og korreksjonslag er ikke med i tiden for noen av metodene.

## 4. Hvorfor PINN lå bak uten korreksjonslag, og hva som hjalp

**Diagnose:** tidssteget, ikke nettet. PINN lærte en likning i kontinuerlig tid, men dømmes med steg på 3,65 dager. Kaskade n = 4, frø 7:

| Steg per år | 100 | 200 | 400 | 800 |
|---|---|---|---|---|
| PINN mot SDDP | −0,014 % | −0,012 % | −0,006 % | −0,002 % |

| Forsøk | Resultat | Beholdt? |
|---|---|---|
| **Diskret Bellman** ([dbell.py](dbell.py)): etterlær likningen med dommerens eget steg | Kaskade n = 4: −0,030 → +0,011 %. n = 16: −0,032 → +0,018 %. n = 16 med tre faktorer: −0,109 → +0,026 %. Alle på 71/73 | **Ja** |
| Diskret Bellman på Sira–Kvina | +0,013 og −0,024 % på to nett (frø 7) | **Nei**, ingen gevinst |
| **Finpuss av hele nettet på inntekt** ([direkte.py](direkte.py)) | n = 4: samme sted som diskret Bellman, innenfor 0,003 %. Sira–Kvina: +0,024 % på 71/73. n = 16 med tre faktorer: ytterligere +0,065 %, og med fire faktorer +0,086 %, på 71/73 | **Ja** |
| Vannverditrening, flere punkter ved veggene, delt nett | Ikke kjørt. Diagnosen pekte ikke på nettfeil | – |
| Bredere nett, exp(y) som inngang, annen koordinat | Under 0,05 % på Sira–Kvina (frø 7), ingen gevinst | Nei |
| SDDP trent med dommerens steg (478 sveip, 420 s) | 0,010 % bak den vanlige ukes-SDDP-en på n = 4 | Nei |

**Det som gikk galt underveis:**
- Diskret Bellman var ustabil på n = 16: ett av to nett endte på −0,76 %. Sterkere demping (tau = 0,01) ga fem av fem stabile nett.
- Finpuss på inntekt ødela nettene (−24 %) med for store steg. Med små steg ble fire av fem nett på Sira–Kvina bedre og ett dårligere. Derfor la jeg inn en vakt som beholder beste mellomstopp på frø 7. **Vakten ble lagt til etter at jeg hadde sett resultatet på 71/73**, så den bør prøves på nye frø.

At to ulike metoder lander på samme verdi for n = 4, tyder på at det er lite mer å hente der. Det er ikke et bevis.

## 5. Garantert avstand til det optimale

For enhver glatt V gir Itôs formel og HJB-likningen `V* ≤ V(z0) + E ∫ e^(−ρt) sup_S R(t, x_t, S) dt`. Se [dual.py](dual.py) og [dual_stram.py](dual_stram.py).

| System, én prisfaktor | Før | Nå |
|---|---|---|
| Parallell n = 4 | ≤ 0,51 % | **≤ 0,45 %** |
| Kaskade n = 4 | ≤ 1,19 % | **≤ 0,85 %** |
| Parallell n = 8 | ≤ 1,81 % | ≤ 1,52 % |
| Kaskade n = 8 | ≤ 3,47 % | ≤ 2,95 % |

- Grensen er 40–80 ganger grovere enn forskjellen mellom PINN og SDDP på n = 4. Den kan ikke avgjøre hvem som er best.
- Den gjelder PINN-policyen fra vanlig trening, i kontinuerlig tid og med uendelig horisont.
- Største R er funnet med numerisk søk, ikke bevist.
- Ingen grense er beregnet for flere prisfaktorer eller Sira–Kvina.

## 6. Kontroller

| Kontroll | Resultat |
|---|---|
| HJB-residual med værfaktor mot float64-autodiff | største avvik 5e-5, typisk residual 1e-2 |
| GPU-simulator mot uavhengig Python/SLSQP, 120 dager | største avvik 4e-7, vannbalansen går opp |
| C++-kuttutvalg mot numpy | identisk |
| Gammelt kaskadesystem etter kodeendringene | samme tall, siffer for siffer |
| Gratis vann, konstruerte systemer n = 8, 16, 32 | høyst 0,004 % av årsenergien |
| Verdien når gratis vann må betales | endrer PINN mot SDDP med høyst 0,002 prosentpoeng der begge er målt |

Gratis vann på kaskade n = 8 og 32 er bare målt for PINN, fordi de gamle SDDP-kuttene har et annet filformat.

## 7. Hva fagfeller vil spørre om

1. **Er SDDP konvergert?** Nær på n = 4. Ikke på n = 16 eller Sira–Kvina. På Sira–Kvina var avstanden mellom grensen og simulert verdi i SDDP-ens egen modell 0,7 % etter 1300 s.
2. **Får begge like mye hjelp?** SDDP har 11 parametre tunet på simulert inntekt. PINN med finpuss på inntekt justerer hele nettet (2213 vekter på Sira–Kvina). SDDP-kuttene kunne i prinsippet fått samme behandling, og det har jeg ikke prøvd. Diskret Bellman har ikke dette problemet, for den bruker bare likningen.
3. **Er modellen realistisk?** Kvina-grenens magasiner (1062 mill. m³), pumping, minstevannføring og reservemarkeder mangler. Én felles værfaktor er en forenkling, for målte korrelasjoner mellom seriene er bare 0,31–0,49. Sammenhengen mellom pris og tilsig er ikke med.
4. **Er SDDP-en standard?** Den er vår egen, 72–94 ganger raskere enn SDDP.jl på de konstruerte systemene. SDDP.jl er ikke kjørt på Sira–Kvina.
5. **Er nettene valgt ut?** Nei. Alle trente frø er med i snittene, og vakten er beskrevet over.

**Ikke gjort i natt:** finere prisgitter for SDDP med fire faktorer. Kaskade n = 16 med én faktor ble ikke kjørt videre til 450–500 sveip. CPU-tiden gikk til Sira–Kvina og flere prisfaktorer. Kaskade n = 8 og 32 og parallelle systemer over n = 4 er ikke dømt på nytt med verdi på restvannet.

## 8. Til ingeniøren: filer som bør leses linje for linje

1. **[fp_sim.cu](fp_sim.cu) med [fp_vegg.h](fp_vegg.h):** simulatoren, vannbalansen, tilsiget og HJB-likningen. Alt annet hviler på denne.
2. **[ev_sddp.py](ev_sddp.py) med [ekte_sddpkjerne.cpp](ekte_sddpkjerne.cpp) og [ev_sddpkjerne.cpp](ev_sddpkjerne.cpp):** SDDP-en. Sjekk særlig kuttutvalget, `varm` og hoppet i nivå.
3. **[ev.py](ev.py) og [ekte_vaer.py](ekte_vaer.py):** Sira–Kvina-modellen og kalibreringen. Får SDDP og simulatoren samme tilsig og pris?
4. **[dbell.py](dbell.py):** diskret Bellman, forventningen over støy og den frosne styringen.
5. **[hale.py](hale.py) og [ev_dom.py](ev_dom.py):** dommeren, verdien av restvannet og hvilke frø som brukes hvor.

Hvis tiden er knapp: les 1, 2 og 5 først. En feil der endrer konklusjonen.

## 9. Anbefalt vei videre

1. Gjennomgang av filene over, og retting av det som blir funnet.
2. Kjør SDDP på Sira–Kvina til den flater ut, og n = 16 med finere prisgitter (uten struping). Det er de viktigste åpne testene. `natt/cpu_brems.txt` må settes til 1 først.
3. Frys koden, og bestem på forhånd hvilke tabeller som skal rapporteres.
4. Låst sluttest på 101 og 103, én gang.
