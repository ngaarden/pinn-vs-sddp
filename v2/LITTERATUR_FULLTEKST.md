# Litteraturen i fulltekst: holder nyhetspåstanden?

24. desember 2026. Følger opp [../LITTERATUR.md](../LITTERATUR.md), som var basert på sammendrag. v1-filen er ikke endret.

**Hvor grundig er det lest?** TS-DDR er lest nesten hele (hovedtekst og tillegg A–G). De andre merket «fulltekst» er hentet hele, men lest målrettet: sammendrag, metode, tall og konklusjon. «Utdrag» betyr bare søketreff. En forfatter må fortsatt lese dem helt før innsending. Søk kan ikke bevise at noe er nytt.

## Dom

**Kjernen står, men må snevres inn.** Jeg fant ingen som sammenligner en PINN-løsning av HJB med SDDP på magasinkaskader. Tre deler av den gamle formuleringen kan ikke lenger bære nyheten:

| Tidligere tenkt som nytt | Hvorfor ikke |
|---|---|
| Samme dommer, samme tilfeldige tall, på en tidels prosent eller finere | TS-DDR gjør dette: 490 felles scenarioer, parede differanser, 95 %-intervall på ca. ±0,01 % |
| HJB mot SDDP for sesonglager | InFlow (september 2026) gjør dette med periodisk HJB på gitter, ett magasin og en kaskade med to |
| Nevral verdifunksjon på nivå med SDDP | MSNNP (desember 2026): innen 0,14 % på konvekse testproblemer, og bedre enn SDDP på en vannkraftmodell med heltall |

**Forslag til ny påstand:**

> Så vidt vi vet er dette den første sammenligningen av vannverdier fra en HJB-PINN med en tunet, periodisk SDDP på kaskader med 4 til 32 magasiner. PINN med etterlæring gir 0,01–0,09 % høyere simulert verdi på seks av sju systemer og er uavgjort på det sjuende. SDDP var ikke konvergert på de største systemene.

«Med etterlæring» må være med. Ren PINN taper på alle fire kaskadene med én prisfaktor.

## De nærmeste arbeidene

| Arbeid | Lest | Hva de fant | Følge for oss |
|---|---|---|---|
| [TS-DDR, v3](https://arxiv.org/abs/2405.14973) (8.12.2026) | Nesten hele | 11 vannkraftverk i Bolivia, AC-nett. 0,15 % dyrere enn SDDP med kjeglekutt og 0,20 % billigere enn SDDP med DC-kutt. 0,4 t trening mot 1,1 t. Oppgir selv at spredning mellom treningskjøringer ikke er målt | Viktigste sammenligning. Vi skiller oss ved å lære vannverdien, ved usikker pris og ved fem treningsfrø |
| [InFlow](https://arxiv.org/abs/2609.11339) (10.9.2026) | Fulltekst | Samme 1-periodiske HJB med diskontering og uten sluttbetingelse som oss, mot periodisk SDDP. Korrelasjon mellom vannverdiene 0,995 (ett magasin) og 0,999 (to). Ikke nevralt | **Manglet i notatet. Må siteres.** Periodisk HJB for vannverdi er ikke vårt bidrag |
| [MSNNP](https://arxiv.org/abs/2612.17666) (10.12.2026) | Fulltekst | Ett nett per steg for fremtidskostnaden, lagt inn i optimeringen. På vann- og varmekraft med 9 steg er det 0,09–0,17 % dyrere enn SDDP når alt er kontinuerlig, men opptil 3,2 % billigere når noen variabler er heltall | **Manglet. Må siteres.** Vi kan ikke si at vi er først med et nett som slår SDDP på vannkraft |
| [Warin](https://arxiv.org/abs/2106.08097) (EDF, 2023) | Fulltekst | Nevrale Bellman-verdier og betingede kutt for lagre, også i høy dimensjon. SDDP omtales, men jeg fant ingen SDDP-tall | **Manglet. Må siteres** |
| [Szabó](https://unipub.lib.uni-corvinus.hu/12611/1/1-s2.0-S030626192600070X-main.pdf) (Applied Energy 408, 2026) | Fulltekst | PINN/Deep Galerkin på HJB for gass, vind og batteri. Fire dimensjoner. Mot LQ-modell og en differansemetode som ikke konvergerte | Bekreftet: verken vannkraftkaskade eller SDDP-sammenligning |
| [Hajji](https://biblos.hec.ca/biblio/memoires/hajji_iheb_m2024.pdf) (2024) | Resultatene | SDDP er **best**. RL ligger 0,3 % bak på 12 perioder og innen 3 % for 4–52 perioder. En periode er én time | Notatet sa «uklart hvem som er best». Det er avklart |
| [Hjelmeland](https://www.sintef.no/contentassets/106baff79dc44ca5897fea4c51b1cfa7/pl3_3-hjelmeland_fraktal.pdf) (2022) | Alle lysark | RL likt på ukesverdier, ca. 20 % dårligere på timer. «SDDP is still king». Foreslår nevral verdifunksjon med eksakt stegoptimering | God motivasjon: vår oppbygning ligner det han foreslår |

ν-SDDP og TranSDDP står riktig i det gamle notatet. Begge lærer på tvers av mange problemer.

## Metodedelene: hva er kjent?

| Vår del | Nærmeste kjente arbeid | Kan vi kalle det nytt? |
|---|---|---|
| Finpuss på inntekt (`direkte.py`) | Direkte policysøk i vannforvaltning, [Giuliani m.fl. 2016](https://re.public.polimi.it/bitstream/11311/984561/5/11311-984561_Giuliani.pdf) (utdrag) | Nei. Det er en variant av kjent metode, startet fra en PINN. Må siteres |
| Diskret Bellman etter kontinuerlig HJB (`dbell.py`) | [PhiBE](https://arxiv.org/abs/2405.12535), [monoton nevral policyiterasjon](https://arxiv.org/abs/2605.07116) | Nei. Målingen av hva feil tidssteg koster i verdi kan være et bidrag |
| Gauss–Newton for PINN | [Webb og Cartis](https://arxiv.org/abs/2612.19408) | Nei |
| Lav residual er ikke nok, simulering må avgjøre | [Kim m.fl.](https://arxiv.org/abs/2508.01718): «a small residual does not certify the policy». De anbefaler også stopp etter simulert verdi | Nei, men det støtter vakten vår |
| Adjungert vannverditrening (v2) | TS-DDR (dualverdier gjennom hele banen) og [stokastisk maksimumsprinsipp med nett](https://arxiv.org/abs/2007.02227), [adjungert regresjon](https://arxiv.org/abs/2604.06675) | Prinsippet er kjent. Kombinasjonen med Gauss–Newton på en vannverdi fant jeg ikke |

**Gradientfeilen vår fra runde 1 i v2 er beskrevet i TS-DDR.** Når de dropper avhengigheten av forrige tilstand, faller gradientens lengde til 0,059 av den riktige og cosinus til 0,673.

## Innvendinger litteraturen gjør skarpere

1. **SDDP-tidene våre er ikke et fast mål.** [fast_sddp](https://arxiv.org/abs/2612.08576) (desember 2026) er 7–96 ganger raskere enn SDDP.jl til en grense innen 0,1 %. Testen vår mot SDDP.jl viser derfor ikke at vår SDDP er rask. fast_sddp støtter bare lineære problemer med endelig horisont, så det kan kontrollere koden vår på en forenklet modell, men ikke erstatte referansen. En fartspåstand må gjelde *vår* SDDP på *samme* maskin.
2. **Prisgitteret.** fast_sddp plasserer noder med optimal kvantisering. [PRISFAKTOR_PLAN.md](../PRISFAKTOR_PLAN.md) sier selv at tensorgitter alene ikke er en rettferdig motstander. Hovedreferansene er tensorgitter (3×5×5, 3×5×3 og 3×3×3×3), og piloten sier at kvantisert gitter ikke er laget i vår C++-kode. Forspranget er størst nettopp på systemene med flere prisfaktorer. Det er uprøvd, ikke vist, at dette betyr noe: ved to faktorer ga 21 og 65 noder ikke bedre verdi enn 15 i [piloten](../PRISFAKTOR_PILOT.md), mens et finere gitter ga +0,014 % på n = 4 med fire faktorer.
3. **Feil slekt for SDDP-en vår.** Notatet viser til [Ju og Lan](https://arxiv.org/abs/2303.02024). De behandler det stasjonære tilfellet (periode 1) og kaller det periodiske fremtidig arbeid. Riktig hovedreferanse er Shapiro og Ding (2020), «Periodical Multistage Stochastic Programs», SIAM J. Optim. 30(3). Markov-pris i SDDP: Löhndorf og Shapiro (2019), EJOR 273(2), og [Löhndorf, Wozabal og Minner](https://optimization-online.org/wp-content/uploads/2011/12/3269.pdf), som alt har vannkraft med 2–7 magasiner, usikker pris og øvre grense.
4. **Øvre grense.** Metoden i v2 er informasjonsrelaksasjon ([oversikt av Brown og Smith](https://jimsmith.host.dartmouth.edu/wp-content/uploads/2022/04/Information_Relaxation_Review_Paper.pdf), utdrag). Bruken er en støtte, ikke en ny metode. Shapiro og Cheng (2023), «Dual Bounds for Periodical Stochastic Programs», bør leses.

## Det som kan stå som bidrag

1. En streng måling av HJB-PINN mot tunet periodisk SDDP på kaskader: låst sluttest, parede baner, fem treningsfrø og alle varianter rapportert.
2. En forklaring på hvor avstanden kommer fra: tidssteg, startpunkt og finpuss, med ablasjoner og negative funn.
3. Et estimat av avstanden til optimum for Sira–Kvina (v2), når det er kjørt med flere baner og lengre horisont.

## Må gjøres før innsending

1. Gi SDDP kvantiserte prisgitter på Sira–Kvina og n = 16 med 3 og 4 prisfaktorer.
2. Gi SDDP-kuttene samme finpuss på inntekt som nettet.
3. Lese helt: TS-DDR, InFlow, MSNNP, Warin, Shapiro og Ding, Löhndorf og Shapiro, Giuliani m.fl.
4. Søke på nytt rett før innsending. Tre av de viktigste arbeidene er fra september–desember 2026.
