# Nattrapport: kaldstart-PINN mot fulltunet C++-SDDP (22.12.2026)

> **Viktig rettelse (22.12.2026, kl. 19.20):** To ting i denne rapporten holder ikke.
> 1. **Ulik regel på parallelle magasiner.** SDDP kunne slippe vann gratis forbi turbinen i sin modell, mens simulatoren og PINN ikke tillot det. Med lik regel og 250 sveip er forspranget +0,028 / +0,046 / +0,078 / +0,109 % for n = 4 / 8 / 16 / 32.
> 2. **250 sveip er ikke konvergert.** Med 887 sveip faller forspranget på n = 4 til +0,020 %, og med 482 sveip på n = 16 til +0,066 %. Det kan gå mot null. Ordet «konvergert» om SDDP i denne rapporten er altså feil, og kaskadetallene er heller ikke sjekket med mer enn 250 sveip.
>
> Det som står, er hastigheten: PINN når på sekunder en verdi SDDP ikke når på mange minutter. Se [PRISFAKTOR_PILOT.md](PRISFAKTOR_PILOT.md).

## Kort svar

Ingeniøren på labben har delvis rett.

| Påstand | Dom |
|---|---|
| PINN-en slår konvergert, tunet SDDP på **parallelle** magasiner, n = 4–32 | **Ikke vist, se rettelsen øverst.** Målt i natt: +0,05 til +0,08 % i snitt, alle treningsfrø foran (verste +0,03 %), begge kontrollfrø |
| PINN-en konvergerer på **kaskade** uten støtte, under ca. 10 s på n = 4 | **Holder.** 5 av 5 treningsfrø på n = 4, 8, 16 og 32 (10, 20, 40 og 150 s på GPU) |
| PINN-en er *klart* forbi SDDP i verdi på kaskade | **Holder ikke uten forbehold.** Uten korreksjon ligger PINN-en 0,02–0,06 % *bak*. Med samme type korreksjonslag som SDDP allerede har, ligger den ca. 0,02–0,03 % foran |
| PINN-en er raskere | **Ja på GPU. På én CPU-kjerne: ja på parallelle, nei på kaskade n = 4** |
| C++-SDDP er 300× raskere enn SDDP.jl | **Nei. 72–94×** ved lik kvalitet |
| Ikke-konveks fallhøyde gir PINN-en en strukturell fordel | **Ja, men svært liten.** Uten korreksjon går PINN-en fra 0,02 % bak til omtrent likt eller så vidt foran |

Marginene er små. De er statistisk klare (standardfeil 0,001–0,002 %), men de er hundredeler av en prosent.

## 1. Hva som er sammenlignet

- **Verdi:** diskontert verdi over 40 år med veggregel, 100 steg per år, parvis på samme tilfeldige tall. 2048–4096 baner per frø.
- **Frø:** all tuning og alt valg på frø 7. Kontroll på 37 og 47. Frø 99 og 101 er ikke brukt.
- **SDDP:** egen C++-kode, **250 sveip** × 48 tilstander = 12 000 tilstandsbesøk per uke. Det tilsvarer 6000 iterasjoner i SDDP.jl, dobbelt så mye som oppdraget krevde. Så tunes 7 parametere (parallelt) eller 11 (kaskade) på frø 7. Beste kuttfil og ett stegs fremsyn velges også på frø 7. Alle prosenter er mot denne *sterkeste* varianten når ikke annet står.
- **PINN:** kaldstart, ingen SDDP-data, 0 % av startregelen igjen i likningen. Samme oppskrift på alle n, med og uten kaskade. Fem treningsfrø.
- **«Med korreksjon»:** PINN-en får samme type korreksjonslag som SDDP. På kaskade er det tunet én gang, på n = 4, og brukt uendret på n = 8, 16 og 32. SDDP er derimot tunet på nytt for hver n.
- **Forbitapping:** tillatt likt i simulator, PINN og SDDP. Den har en liten kvadratisk kostnad (`eb = eps/2`), lik for alle tre. Den er altså *nesten*, ikke helt, gratis.

## 2. Hovedresultat

Prosent mot sterkeste tunede SDDP. Snitt av treningsfrøene, gjennomsnitt av kontrollfrø 37 og 47. Verste enkeltnett i parentes.

### Parallelle magasiner

| n | PINN, GPU-tid | Uten korreksjon | Med korreksjon | SDDP-tid, 250 sveip, 4 tråder |
|---|---|---|---|---|
| 4 | 5 s | [[par,4,P,u]] | [[par,4,P,m]] | 166 s |
| 8 | 10 s | [[par,8,P,u]] | [[par,8,P,m]] | 329 s |
| 16 | 20 s | [[par,16,P,u]] | [[par,16,P,m]] | 719 s |
| 32 | 60 s | [[par,32,P,u]] | [[par,32,P,m]] | 3103 s |

SDDP vinner ingen steder her. Korreksjonen betyr nesten ingenting: PINN-en er god som den er.

### Kaskade med fri forbitapping (1, 2, 4 og 8 vassdrag)

| n | PINN, GPU-tid | Uten korreksjon | Med korreksjon | SDDP-tid, 250 sveip, 4 tråder |
|---|---|---|---|---|
| 4 | 10 s | [[kas,4,P,u]] | [[kas,4,P,m]] | 137 s |
| 4 | 30 s | [[kas,4,PP,u]] | [[kas,4,PP,m]] | |
| 8 | 20 s | [[kas,8,P,u]] | [[kas,8,P,m]] | 297 s |
| 8 | 40 s | [[kas,8,PP,u]] | [[kas,8,PP,m]] | |
| 16 | 40 s | [[kas,16,P,u]] | [[kas,16,P,m]] | 672 s |
| 16 | 80 s (2 frø) | [[kas,16,L,u]] | [[kas,16,L,m]] | |
| 32 | 150 s | [[kas,32,P,u]] | [[kas,32,P,m]] | 2939 s |
| 32 | 240 s (1 frø) | [[kas,32,L,u]] | [[kas,32,L,m]] | |

**Rett ut: uten korreksjon vinner SDDP på kaskade.** Da møter tunet SDDP en utunet PINN. Lik mot lik, med korreksjon på begge, leder PINN-en i alle fem treningsfrø på n = 4, 16 og 32. På n = 8 med 20 s er ett av fem nett helt likt SDDP. Med 40 s leder alle. Lengre trening hjelper også på n = 16 og 32.

**Hvorfor PINN-en trenger korreksjonen på kaskade:** underskuddet på n = 4 krymper når simulatorens tidssteg blir finere. PINN-en løser det tidskontinuerlige problemet, mens SDDP er tunet i nettopp den simulatoren den måles i. Med fire ganger finere tidssteg halveres underskuddet på n = 4 (10 s trening) fra −0,021 til −0,009 % (målt mot 125 sveip). Med korreksjon er ledelsen uendret, +0,026 %.

## 3. Er SDDP sterk nok?

**Ikke etter 125 sveip når n er stor.** Oppdraget ba om 3000 iterasjoner, som er 125 sveip. Dobbelt så mange ga SDDP merkbart mer verdi, og PINN-ledelsen krympet:

| PINN mot | 125 sveip | 250 sveip |
|---|---|---|
| par n=4, uten korr. | [[par,4,P,u,125]] | [[par,4,P,u]] |
| par n=8, uten korr. | [[par,8,P,u,125]] | [[par,8,P,u]] |
| par n=16, uten korr. | [[par,16,P,u,125]] | [[par,16,P,u]] |
| par n=32, uten korr. | [[par,32,P,u,125]] | [[par,32,P,u]] |
| kaskade n=4, med korr. | [[kas,4,P,m,125]] | [[kas,4,P,m]] |
| kaskade n=8, med korr. | [[kas,8,P,m,125]] | [[kas,8,P,m]] |
| kaskade n=16, med korr. | [[kas,16,P,m,125]] | [[kas,16,P,m]] |
| kaskade n=32, med korr. | [[kas,32,P,m,125]] | [[kas,32,P,m]] |

Fra 125 til 250 sveip fikk den tunede SDDP-en 0,003 % (par n = 4), 0,007 % (kaskade n = 4), 0,01–0,02 % (n = 8 og 16) og 0,02–0,03 % (n = 32). SDDP på n = 4 er dermed nær fullt konvergert. **For n ≥ 8 kan enda flere sveip ta litt til**, trolig mindre enn siste dobling. Det er ikke testet.

250 sveip på n = 32 tar 49–52 minutter med fire tråder. Innenfor 30-minuttersgrensen er 125 sveip det som rekkes.

- **Finere prisgitter** (9 og 15 pristilstander) og **halve uker** ga ingen gevinst av betydning.
- **Verdi mot HiGHS:** avvik ≤ 2,4e-7 på n = 4, 16 og 32. Vannverdier: 95 % innen 3e-7 for n ≤ 16. På n = 32 er avviket 1,3e-4 (parallelt) og 7,8e-4 (kaskade), trolig støy i den numeriske deriverte ved knekkpunkter. Det er ikke bevist.
- **n = 32 krasjet først:** ett sjeldent ukeproblem som ikke konvergerte, ødela kuttene. Det er rettet, og alt er kjørt på nytt fra bunnen av.

## 4. Tid til kvalitet

SDDP-kvalitet mot seg selv etter **125** sveip, tunet, én CPU-kjerne. Tuningtiden er ikke regnet med for noen av metodene.

| SDDP-sveip | par n=4 | par n=8 | kaskade n=4 | kaskade n=8 |
|---|---|---|---|---|
| 5 | 6 s: −0,110 | 12 s: −0,587 | 5 s: −0,513 | 13 s: −0,726 |
| 12 | 15 s: −0,048 | 29 s: −0,084 | 12 s: −0,076 | 30 s: −0,052 |
| 25 | 38 s: −0,024 | 69 s: −0,029 | 30 s: −0,046 | 70 s: −0,064 |
| 40 | 68 s: −0,021 | 118 s: −0,027 | 52 s: −0,017 | 119 s: −0,018 |
| 90 | 191 s: −0,002 | 304 s: −0,006 | 128 s: −0,001 | 305 s: −0,003 |
| 125 | 288 s: 0 | 461 s: 0 | 186 s: 0 | 446 s: 0 |

For n = 16 er 5 / 12 / 25 / 40 sveip på én kjerne 38 / 93 / 189 / 299 s parallelt (−0,637 / −0,241 / −0,126 / −0,086 %) og 41 / 95 / 196 / 311 s på kaskade (−1,724 / −0,335 / −0,148 / −0,117 %). SDDP trenger altså mye mer regning når n vokser.

PINN på **én CPU-kjerne**, mot SDDP etter 250 sveip:

| | Tid | Uten korreksjon | Med korreksjon | SDDP, 1 kjerne |
|---|---|---|---|---|
| par n=4 | 30 s | [[par,4,cpu30,u]] | [[par,4,cpu30,m]] | 288 s til 125 sveip |
| par n=4 | 180 s | [[par,4,cpu180,u]] | [[par,4,cpu180,m]] | |
| par n=8 | 90 s | [[par,8,cpu90,u]] | [[par,8,cpu90,m]] | 461 s til 125 sveip |
| par n=8 | 180 s | [[par,8,cpu180,u]] | [[par,8,cpu180,m]] | |
| par n=16 (1 nett) | 300 s | [[par,16,cpuP300,u]] | [[par,16,cpuP300,m]] | 299 s til 40 sveip |
| kaskade n=4 | 60 s | [[kas,4,cpuP60,u]] | [[kas,4,cpuP60,m]] | 186 s til 125 sveip |
| kaskade n=4 | 180 s | [[kas,4,cpuP180,u]] | [[kas,4,cpuP180,m]] | |
| kaskade n=8 | 400 s | [[kas,8,cpuP400,u]] | [[kas,8,cpuP400,m]] | 446 s til 125 sveip |
| kaskade n=16 (1 nett) | 500 s | [[kas,16,cpuP500,u]] | [[kas,16,cpuP500,m]] | 311 s til 40 sveip |

**Lesning:**
- Parallelt tar SDDP ikke igjen PINN-en innen 250 sveip på noen størrelse. PINN-en på én kjerne er foran etter 30 s (n = 4) og 90 s (n = 8).
- På kaskade n = 4 er **SDDP best på én CPU-kjerne** uten korreksjon: etter ca. 60 s ligger den på −0,015 % mot 125 sveip, PINN-en på −0,088 % mot det samme. Også med korreksjon er 60 s for lite for PINN-en.
- På GPU trenger PINN-en 10 s på kaskade n = 4 for å nå det SDDP når på ca. 50 s med én kjerne (begge uten forsprang, −0,02 % mot 125 sveip). Med fire tråder er den forskjellen omtrent borte.

**SDDP.jl** (én tråd, fra `STERKERE_SDDP.md` og `RASK_SDDP.md`): n = 4 bruker 5394 s og n = 8 bruker 7149 s på 3000 iterasjoner. C++-koden når samme kvalitet på 57 s og 99 s, altså **94× og 72×**. SDDP.jl er ikke kjørt for n = 16, n = 32 eller med fri forbitapping.

### Skalering med n (samme oppskrift)

| | n=4 | n=8 | n=16 | n=32 |
|---|---|---|---|---|
| PINN GPU, parallelt | 5 s | 10 s | 20 s | 60 s |
| PINN GPU, kaskade | 10 s | 20 s | 40 s | 150 s |
| SDDP per sveip, 1 kjerne, parallelt | 1,7 s | 2,9 s | 7,5 s | 40 s |
| SDDP per sveip, 1 kjerne, kaskade | 1,3 s | 3,0 s | 7,8 s | 43 s |

PINN-tidene er *valgte budsjetter*, ikke målt minimumstid. SDDP er snitt over tidlige sveip (40 på n = 4–16, 10 på n = 32), og senere sveip er tregere.

### Full fart mot dempet GPU

Natten ble kjørt på maks 50 % GPU, og tiden er oppgitt som aktiv GPU-tid. Kontroll i full fart på morgenen:

| | Steg i natt (dempet) | Steg i full fart |
|---|---|---|
| par n = 4 / 8 / 16 / 32 | 374 / 587 / 684 / 832 | 362 / 573 / 660 / 813 |
| kaskade n = 4 / 8 / 16 / 32 | 553 / 692 / 840 / 1535 | 556 / 698 / 832 / 1496 |

Avviket er under 4 %, så tidene står seg. Verdiene fra fullfartsnettene mot 250 sveip, uten / med korreksjon: par n = 4–32 [[par,4,F,u]] / [[par,4,F,m]], [[par,8,F,u]] / [[par,8,F,m]], [[par,16,F,u]] / [[par,16,F,m]], [[par,32,F,u]] / [[par,32,F,m]]. Kaskade n = 4–32 [[kas,4,F,u]] / [[kas,4,F,m]], [[kas,8,F,u]] / [[kas,8,F,m]], [[kas,16,F,u]] / [[kas,16,F,m]], [[kas,32,F,u]] / [[kas,32,F,m]]. Det er 3, 3, 2 og 1 nett for n = 4, 8, 16 og 32. En SDDP-kjøring gikk på fire andre CPU-tråder samtidig, noe som bare kan ha bremset PINN-en.

Oppvarming og kompilering, 5–15 s, er ikke med i PINN-tiden.

## 5. Sterkere ikke-konveks fallhøyde (kaskade n = 4)

| Fallhøyde (fjell / kyst) | Uten korreksjon | Med korreksjon |
|---|---|---|
| 0,1 / 0,5 (standard) | −0,018 (−0,034) | +0,021 (+0,019) |
| 0,3 / 1,0 | +0,002 (−0,003) | **+0,025** (+0,025) |
| 0,5 / 1,5 | +0,006 (−0,003) | **+0,025** (+0,023) |

Mot SDDP med 250 sveip, 30 s trening, fem treningsfrø. Fordelen går i ventet retning, men er på hundredeler av en prosent, og uten korreksjon er det i praksis likt. Mot 125 sveip så den dobbelt så stor ut (+0,011 / +0,012). Her er PINN-korreksjonen tunet på nytt for hver fallhøyde, slik som for SDDP. Kjørt bare på n = 4.

## 6. Hva som gjorde kaskade-PINN-en stabil

**Grepet som virket:** et tidsledd i likningen, (V − V_forsinket)/τ med τ = 0,3 år, der V_forsinket er en kopi av nettets egen løsning som oppdateres hvert 4. steg. Leddet forsvinner når løsningen har satt seg. Det gir ingen skjevhet i svaret og ingen støtte fra startregelen. Uten det fikk n = 16 utbrudd etter at støtten var borte, og tre av fem treningsfrø endte galt.

| Ablasjon | Resultat | Beholdt |
|---|---|---|
| Kandidat 2: eksakt veggløser på GPU | 28,8 ms/steg på n = 4 (mål ≤ 35) | **Ja** |
| Tidsledd, τ = 0,3 | n = 16: tre feilende frø ble −0,016 / 0,000 / −0,005 % | **Ja** |
| Tidsledd, τ = 1 | −0,075 % | Nei |
| Kandidat 1: egen kopi som anker | Feiler på n = 16 med 30 % vekt | Nei, erstattet av tidsleddet |
| Kandidat 3: elvekoordinater Y | Ingen gevinst | Nei |
| Ren policy-iterasjon | −7 til −13 % på n = 16 | Nei |
| Tilbakerulling ved utbrudd | 3 av 5 falske løsninger på n = 16, −2 til −7 % | Nei |
| Startregel i treningsflokken | Lavt residual (1e-6), men −0,65 % i verdi | Nei |

**Viktig lærdom:** et lavt residual beviser ingenting alene. Den siste raden så ut som et gjennombrudd til verdien ble målt. Verdi må alltid avgjøre.

## 7. Verifiseringer

| Kontroll | Resultat |
|---|---|
| Veggløser mot uavhengig QP (SLSQP) | 300 av 300, største avvik 4e-15 (krav: 150/150 < 5e-5) |
| Optimalitetsvilkår (KKT), 200 000 tilstander | 2,3e-14 |
| Residual og Jacobi mot autodiff, float64 | 1e-15 og 3e-16 |
| GPU mot float64, n = 4 og 16 | residual ≤ 2,2e-5, Jacobi ≤ 4e-6 |
| Simulator GPU mot CPU, trente nett n = 8 og 16 | snittverdi ≤ 3e-6 |
| Simulator GPU mot CPU, kaskade n = 32 | snittverdi ≤ 2e-7, største enkeltbane 2e-5 |
| Gammel mot ny dommer | ≤ 0,0025 % |

**Feil funnet og rettet:**
1. GPU-kompilatoren laget feil kode for veggløseren på kaskade n ≥ 8. Kuttbasert simulering var ikke rammet, så SDDP-tallene står.
2. Et ukeproblem uten konvergens ødela SDDP-kuttene på n = 32.
3. Et ugyldig prøvesteg kunne gi evig løkke i treningen.

## 8. Forbehold

1. **Kontrollfrøene er sett mange ganger.** Flere PINN-varianter ble målt på 37 og 47 i natt. Valgene ble gjort på frø 7, men dette er kontroll, ikke en låst test. Frø 101 er det.
2. **Kaskadeseieren hviler på korreksjonslaget.** Artikkelen må vise tallene både med og uten.
3. **Prosentene gjelder denne simulatoren:** syntetiske vassdrag, én felles prisprosess og 100 steg per år. Ingen ekte kraftverksdata.
4. **Ulik maskinvare.** PINN-tid på GPU mot SDDP på CPU er ikke et rent algoritmeforhold. Bruk énkjernetabellen for det.
5. **SDDP er fortsatt ikke helt konvergert for n ≥ 8**, heller ikke med 250 sveip. Ledelsen der bør leses som en øvre grense. Særlig kaskade n = 32 er sårbar: verste nett ligger bare 0,006 % foran.
6. **Ikke gjort:** SDDP.jl for n = 16 og 32, PINN på én CPU-kjerne for n = 32, sterk fallhøyde for n ≥ 8, og SDDP utover 250 sveip.

## 9. Hva artikkelen tåler nå

**Hovedpåstand fra natten (holder ikke lenger for «målbart bedre enn konvergert SDDP», se rettelsen øverst):**

> En kaldstartet periodisk HJB-PINN gir på sekunder til få minutter på én GPU en driftsplan som er like god som, og på parallelle magasiner målbart bedre enn, en konvergert og tunet SDDP, for 4 til 32 magasiner og uten SDDP-data.

**For kaskade:** «på nivå med tunet SDDP (−0,02 til −0,06 %), og ca. 0,02–0,03 % foran når begge får samme korreksjonslag».

**Bør ikke stå i artikkelen:**
- «klart forbi SDDP på kaskade» uten korreksjonsforbeholdet
- «300× raskere»
- «stor fordel ved ikke-konveks fallhøyde»

**Før kodefrys og frø 101:** lås oppskrift, korreksjon og SDDP-fil, skriv ned hvilke tall som skal rapporteres, og kjør frø 101 én gang.

---
Tabellene mot 250 sveip er laget av `lagtabell.py` fra `natt/slutt/dom_*.json`. Mal: `NATT_RAPPORT.mal.md`. Full logg: `natt/gpuko.log`.
