# Forskningslogg v2 (branch v2-matte)

Alle tall er parede prosent mot nett s1 (`t60_w28dir_s1`, beste v1-nett) hvis ikke annet står. v1 målte s1 til +0,0679 % mot tunet W6600.

## 24.12.2026
- **Miljø:** i3-10100F, GTX 960 (4 GB, sm_52), torch 2.6.0+cu126. v1-koden er Windows-bundet; `v2/plattform.py` tilpasser lasting og bygging uten å endre v1-filer.
- **Beskjed fra bruker:** ikke reproduser lange v1-kjøringer (de går på PC #1). Bare korte lokale kutt. W6600 finnes derfor ikke her. Restvannverdi: `v2/kutt/prove96_slutt.npz` (3x3x5, 10 sveip, 77 s).
- **A:** samme frø gir andre baner på denne GPU-en enn på PC #1 (sannsynligvis fordi torch.randn deler strømmen etter antall SM-er). Bare parede prosenter kan sammenlignes mellom maskinene. Blandingen mot s1: +0,0063 / +0,0063 / +0,0061 % lokalt, +0,0062 / +0,0061 / +0,0064 % i v1 (frø 7 / 71 / 73). Direkte evaluert blanding = Gram-identiteten innen 3e-7.
- **B (negativt):** 68 unike policyer (29 duplikater utelatt) gir +0,00632 % kryssvalidert, det samme som de fem v1-nettene. SDDP-kutt får vekt 0. Halen fra SDDP og fra PINN gir samme svar innen 0,0005 prosentpoeng.
- **F (negativt i praksis):** riktig implementert (KKT-brudd 4e-14, aldri tap), men gevinsten er +0,0001 %.
- **C, teori:** R(a) = R(ā) + (c−Hā)'(a−ā) − ½|a−ā|²_H. Fullt H-regularisert FW-delproblem er altså det opprinnelige problemet. Beste nye kandidat er bedre enkeltpolicy.
- **Adjungert trening (`v2/adjungert.py`):** prøver KKT-betingelsen p_t = βE[L_{t+1}] langs banene og løser vektet Gauss-Newton. 3 iterasjoner fra s1: +0,0149 % (se 0,0004) på frø 7.
- **Adjungert, alle fem frø (6–12 iterasjoner, ca. 2–6 min per nett):** mot s1 på frø 7: S1 +0,0173, S0 +0,0139, S3 +0,0144, S4 +0,0099, S2 −0,0061 (startet på −0,0555). Ny blanding +0,0199, v1-blanding +0,0063.
- **Halv H-avstand** mellom nettene falt fra ca. 0,028 % til 0,013–0,017 %: de nærmer seg samme policy.
- **Pris-snitt i ett nett (union, `konkat.py`):** +0,0198 %, altså som blandingen, men Markov og uten virtuelle magasiner. LA=2/3 gir bare +0,0003 %. Snitt av iterater: ingen effekt.
- **C, konsekvens:** FW-steg med vekt α og regularisering η=α gir samme kombinerte handling som å bruke den nye prisen direkte (når aktive skranker er like). Uregularisert lineær variant er ikke kjørt.
- **H (øvre grense, `h_baner.py` + `h_indre.py`):** informasjonsrelaksasjon med martingalstraff og eksakt QP per bane, 64 baner x 2 år: gap ≤ 0,207 % (se 0,017) for nytt S1, ≤ 0,246 % (se 0,026) for v1 s1. Flere trekk i straffen (M=32→512) strammer ikke. Gjelder 2-årsvinduer med policyens egen sluttpris. For løs til å avgjøre om +0,1 % er mulig.
- **Støy:** med full banehukommelse (κ=1) blir kryssvalidert gevinst negativ etter ca. 2 iterasjoner fra S1. κ=0,97 gir positiv kryssvalidert gevinst og ytterligere +0,0016 %.
- **κ=0,97, alle fem frø (4 it.; S1 3+3 it.):** S0 +0,0181, S1 +0,0193, S2 +0,0067, S3 +0,0181, S4 +0,0130 (frø 7).
- **Bredt nett:** union av a1+a3 (HW 56, start +0,0190) → κ=1 1 it. → κ=0,95 3 it. (+0,0220) → κ=0,93 3 it. (+0,0227). Kryssvalidert gevinst ca. 0 i siste runde: flatt.
- **Feil funnet og rettet:** `h_baner.py` leste brede nett med kjernen for bredde 28 (vannbalansebrudd 27, gap 6e4 %). Rettet til HW_; riktig tall for W er ≤ 0,1725 % (se 0,0175).
- **Kontroll 79/83 (én gang etter frys):** blanding +0,0217/+0,0219, W +0,0214/+0,0217, union +0,0216/+0,0218. Halen fra PINN endrer dette med høyst 0,0004 prosentpoeng.

## E og G (samme dag)
- **Feil i gårsdagens adjungerte gradient, funnet med parede endelige differanser:** `flersteg_frosset` holder vannprisen frosset når nivået endres. Nullpunktet (KKT) er riktig, men retningen er skjev når nettklassen ikke kan treffe KKT eksakt. Eksakt: g_t = d_t + βF'g_{t+1}, F = dv+/dv med policyens respons, og dp/dθ tar med ettertilstanden (K, Sa). Kontrollen på frø 79/83 påvirkes ikke, den er ren simulering.
- F har sjeldne sekantutslag ved knekk (0,2 % av stegene > 2 for s1), klippes ved ±1,5.
- **Eksakt gradient, videre trening:** S1 +0,0010 % (4 it.), W +0,0008 % (2 it.) på frø 7. Kryssvalidert gevinst ca. 0: reelt platå.
- **E på v1 s1 (frø 7):** b4 alene +0,0005, a/b/c +0,0015, kryss 3-4 +0,0004, kanter +0,0007, sesong +0,0043, pris+tilsig +0,0024, bare magasin 3-4 +0,0043, alle 176 +0,0079, tre runder +0,0092. Prediksjon og simulering stemmer (0,0078 mot 0,0079).
- **E på W:** alle 176, to runder: +0,0010.
- **G, v1-pulje (mot fast v1-blanding, frø 7, 512 baner):** nullstilling hver 365/30/7/1 dag +0,0001/+0,0017/+0,0029/+0,0035; månedsvekter daglig +0,0037; tilstandsvekter (måned x langsom pris x vær) daglig +0,0044.
- **G, ny pulje:** høyst +0,0001. **Nullrom (11 kopier, ukentlig):** −0,0013 (se 0,0001), vannbrudd 3e-7. Vekten flyttes mot svakere nett, og målvektene er tilpasset felles tilstand, ikke sprikende virtuelle magasiner.
- **To nye brede nett (eksakt gradient, 4 it.):** W2 fra S0+S4 +0,0222, W3 fra S2+S3 +0,0207 (frø 7). E i tillegg: +0,0011 / +0,0013. E på union av to v1-nett: +0,0068 over unionen.
- **Kontroll 89/97:** blanding +0,0243/+0,0244, eW1 +0,0239/+0,0238, eW2 +0,0223/+0,0225, eW3 +0,0214/+0,0214. G v1-pulje +0,0043/+0,0043, ny pulje +0,0002/+0,0002. Øvre grense eW1 ≤ 0,164 % (se 0,016).
- Lokal SDDP på 77 s ligger ca. 0,5 % bak alle nettene. Den er bare restvannverdi og prøvekjøring, ikke en referanse.

## Skalering (24.12.2026, RTX 2080)
- **Kaskader mot tunet SDDP, frø 89+97:** n = 16 med 3/4 faktorer +0,110/+0,135 %, n = 32 med 1/4 faktorer +0,047/+0,179 %. Alle 20 nett over null på begge frø. Full rapport: `V2_SKALERING.md`.
- **Støy ved kant:** den deriverte av sqrt(S(1-S)) er uendelig ved full/tomt magasin. Punktvis derivert ga feil fortegn på steget for n = 32. Endelig differanse over 0,005 løste det.
- **Straff på prisendring (BR):** nødvendig for n = 16 og 32. For stor straff bremser: n = 32 fikk +0,054 % med BR 10 og +0,078 % med BR 1.
- **n = 32, 4 faktorer:** ledelsen faller fra 0,301 til 0,220 til 0,179 når SDDP får 30, 60 og 120 minutter. SDDP er ikke konvergert.

### 25.12.2026: SDDP i 4 timer, n = 32 med 4 faktorer
- **Frø 107+109:** v2 foran med +0,179/+0,154/+0,144 % mot 2/3/4 timer. Alle fem nett over null på begge frø. Forutsigelsen var +0,16 % mot 4 timer, altså for høy.
- **LA -3 er ikke bedre enn LA 1** mot 4-timerskuttene (17,9345 mot 17,9374 på frø 7).
- **Ferdig SDDP:** anslag +0,11 til +0,14 %, avhengig av kurveform. Ikke målt.
- **n = 16 uten SDDP i noe ledd (bare frø 7):** v2 fra diskret Bellman gir +0,110/+0,138 % med 3/4 faktorer, likt v2 fra `direkte` innen 0,002 %. `direkte`-steget er unødvendig. Neste gang: kontroll på friske frø.
- **SDDP videre til 15 824 s** (249 sveip, øvre grense 18,1414): `kutt/evk/n32_3x3x3x3_v2lang5t_slutt.npz`, ikke tunet og ikke dømt.

### 26.12.2026: sterkere SDDP
- **v1 tunet SDDP for svakt på kaskadene.** Korreksjon per magasin med gradient (`tun_sddp_mag.py`) senket v2-ledelsen med 0,005 til 0,022 prosentpoeng. Sira-Kvina: ingen gevinst.
- **v2 er best på alle åtte systemer på 131/137.** v1 faller til uavgjort på n = 8.
- **n = 16 uten SDDP i noe ledd** er like god på friske frø.
- **n = 32 med 4 faktorer, 8 timers SDDP:** +0,109 %. Begge forutsigelsene (+0,126/+0,139) var for høye. SDDP er ikke konvergert.
- **Ikke gjort:** dom mot 6 timer og finere gitter (`kutt/evk/n32_3x5x3x3_v2fin_slutt.npz`). `kjede_n32_d4.sh` ble stoppet fordi PC-en trengtes.

## Litteratur i fulltekst (samme dag, ingen kjøringer)
- Alle tolv arbeider i `LITTERATUR.md` hentet i fulltekst, pluss nye søk. Notat: `v2/LITTERATUR_FULLTEKST.md`.
- **Nyhetspåstanden er snevret inn:** ingen funnet med HJB-PINN mot SDDP på kaskader, men parede scenarioer (TS-DDR v3) og periodisk HJB mot SDDP (InFlow, sept. 2026) finnes.
- **Manglet i v1-notatet:** InFlow, MSNNP, Warin, Shapiro og Ding, Giuliani m.fl. (direkte policysøk).
- **Adjungert trening:** prinsippet er kjent. TS-DDR beskriver også feilen med utelatt tilstandsavhengighet, som runde 1 hadde.
- **Åpen svakhet:** SDDP har ikke fått kvantisert prisgitter, selv om `PRISFAKTOR_PLAN.md` krevde det.

## 2026-12-25: Appendix B (matematiske detaljer) i artikkelen
- Nytt tillegg i `report/main.tex`: HJB-operator og periodisk løsning, nettinnganger og KKT for veggproblemet, andreordens tap og adjungert rekursjon, kontroller mot fasit. Hovedteksten har bare fått kryssreferanser. Ingen nye simuleringer.
- `report/sjekk_formler.py` kontrollerer formlene mot `fp_vegg.h` på 100 000 tilfeldige tilstander: delingen turbin/forbitapping til 1e-14, KKT til 1e-8, tap mot ½eᵀMe innen 0,1 % ved prisfeil 0,002.
- **Funn:** regelen koden bruker for L_t ved aktive vegger er ikke alltid den eksakte skyggeprisen. Den avviker i ca. 3 % av de (kunstig vegg-tunge) testtilstandene, bare når o=0 eller u=ū med b=0. Hvor ofte det skjer på ekte baner er ikke målt. Det påvirker bare treningsretningen, ikke målte verdier. Står i Appendix B.

## 2026-12-25: justert vinkling i artikkelen (ingen kjøringer)
- **Euro:** +0,083 % (W1–W3) av samlet SDDP-verdi (20,017 enheter × 5559 GWh × 50 EUR/MWh = 5564 mill. EUR) er 4,6 mill. EUR nåverdi over 20 år. Foreslåtte +0,086 % / 4,85 mill. er ikke brukt: 0,086 er ett utvalgt nett (eW1), og beløpet lot seg ikke gjenskape (0,086 % gir 4,8).
- **Modellfeil:** forspranget vokser til 0,12–0,19 % i fire av seks verdener, er likt ved roligere priser (0,080) og faller ved 20 % mindre tilsig (0,039). Alle tre står i artikkelen.
- **Kjernen:** vannverdifeil vektet med M er løftet frem i sammendrag, introduksjon, 3.4 og konklusjon. Det står fortsatt at byggeklossene er kjent.

## 2026-12-25: rettet M-setning, og tre ting hentet inn i artikkelen (ingen kjøringer)
- **Rettet feil:** «en feil koster ingenting når turbinen går for fullt» gjaldt ikke generelt. Vannverdien styrer også tappingen fra magasinet ovenfor. På tilfeldige tilstander koster feilen i 72 % av tilfellene når tappingen ovenfor kan endres, og 0 % ellers (`report/sjekk_formler.py`, punkt 5).
- **Nytt:** figur med alle treningsfrø i den låste testen, tabell over startnett før inntektsfinpuss, tabeller med magasin- og kaskadeparametere.
- **Presisert:** tilfeldig start og enkel regel fikk 60 runder finpuss på Sira–Kvina (ett nett hver), PINN og SDDP-start fikk 20. Sto ikke tydelig før. Kilde: `natt/ev/ko_abl*.sh` og treningsloggene.

## 2026-12-26: artikkelen rettet til sterkere SDDP (ingen kjøringer)
- **Nytt avsnitt 6.2:** SDDP i den låste testen var for svakt tunet på kaskadene. Tabell over v2-ledelsen med tre tuninger på de samme banene. Den låste tabellen står uendret, som en riktig måling mot den SDDP-en vi hadde.
- **v1 er rettet til 5 av 7.** n = 8 gir +0,007 ± 0,008 %. Med den mildere regelen fra den låste testen (to standardfeil per frø) ville det fortsatt telt som seier. Begge deler står i artikkelen.
- **Hovedtabell, figur 6 og 7, modellfeil og historie** bruker nå frø 131 og 137 mot sterkere SDDP, for alle åtte systemer.
- **Fjernet:** anslaget på +0,14 % for n = 32 med 4 faktorer. De to forutsigelsene som bommet, er nevnt i teksten.
- `report/sjekk_tall.py` regner ut alle nye tall fra rådata: 304 kontroller, 0 feil. Ettsideren kontrolleres nå mot rådata og ikke bare mot artikkelen.
- **`report/main.pdf` er bygget på nytt** (22 sider, ingen feil eller manglende referanser) med pdflatex fra TinyTeX og `newtx`, `txfonts`, `tex-gyre`, `microtype`, `enumitem`, `caption`, `cleveref` med avhengigheter fra CTAN i en midlertidig TEXMFHOME. Trenger `\pdfmapfile` for `newtx.map`, `txfonts.map` og `qtm.map`.

## 2026-12-27: ni formidlingsløft i artikkelen (ingen kjøringer)
- **Nytt i `report/main.tex`:** «Main contributions», «Computational architecture and operator-aware differentiation», «Constructing a competitive SDDP baseline», likningsfeil mot økonomisk tap med tabell, «Economic significance», dimensjonalitet, og appendiks C (operator, reverspassering, SDDP-løser) og D (Lean).
- **To resultater holdt adskilt:** +0,085 % (4,7 mill. EUR) er v2 med adjungert trening på GPU. 5 mot 220 min på fire CPU-kjerner er trinn 1 alene og gir +0,016 til +0,018 %.
- **Dimensjonstrenden** (+0,022/+0,094/+0,113 % med 1/3/4 prisfaktorer, n = 16) står med forbehold: tre systemer av én størrelse, og grovere gitter med flere faktorer.
- **Lean-filene finnes ikke i repoet.** Appendiks D bygger på forfatterens egen beskrivelse, lister ikke forutsetningene og sier at ingenting i artikkelen bygger på dem.
- **Presisert:** 48 tilstander per uke gjelder SDDP i utviklingstestene. De lange kjøringene med n = 16 brukte 32. Halv Gram-matrise brukes bare i CPU-versjonen. Etter 1 minutt på CPU ligger ett av fem nett likt med SDDP, de fire andre under.
- `report/sjekk_formler.py` kontrollerer nå formlene i appendiks C mot autodiff (relativ feil høyst 1e-14). `report/sjekk_tall.py`: 368 kontroller, 0 feil.

## 2026-12-28: språklig finpuss før fagfellevurdering (ingen kjøringer)
- **Ny tittel:** «policy value and computing cost against tuned SDDP». Hovedresultatet (v2) er målt på kontrollfrø og ikke i den låste testen.
- **Hentet tilbake fra `fc8bc30`:** at SDDP i den låste testen var for svakt tunet på kaskadene, at v2 er foran under alle seks modellfeil, og at trening på den kontinuerlige likningen alene taper på alle kaskader med én faktor. Bidragene er delt i tre hovedbidrag og tre støttende.
- **Envelope-setningen i 3.3** er rettet: tappingen regnes ut med endelig fremsyn og holdes fast som en tilnærming. I seksjon 4 gjelder argumentet den kontinuerlige likningen, og begrunnelsen står nå der.
- **Dualgrensen** kalles et anslag. «Approach the same optimum» er byttet ut to steder. Erklæring om bruk av KI-verktøy er lagt til.
- **Tabell 7 har fått samlet treningstid**, regnet fra logger og skript: 1,6 / 2,9 / 8,7 / 7,4 / 7,6 / 8,2 min. Steg 2 for n = 4 er ikke logget, og det står i tabellen.
- **Avvik funnet:** `V2_SKALERING.md` oppgir 100 s for startnettet med n = 32 og 1 faktor. Treningsloggene (`natt/slutt/tren_kas32_P_s*.json`) viser 150 s i steg 1, og skriptet (`natt/ev/ko_skala.sh`) 40 s i steg 2, altså 190 s. Artikkelen bruker 190 s.
- `report/sjekk_tall.py`: 379 kontroller, 0 feil. 26 sider.
