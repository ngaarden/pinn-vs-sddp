# Resultater v2: Sira-Kvina, 24.12.2026

Tallene her er PINN mot PINN eller lokal SDDP. Mot tunet SDDP (`Y13200`), modellfeil, historie og kaskadene: se `V2_SKALERING.md`.

## Runde 2: eksakt gradient, E og G (gjeldende tall)

20 år, dagssteg, parede baner, samme restvannverdi. Kontrollfrø **89 og 97**, 2 x 2048 baner, kjørt én gang etter frys (`results/frys_v3_sha256.txt`). Frø 99, 101 og 103 er ikke brukt.

| Metode | Mot beste v1-nett (s1) | KI95 | Overført mot W6600 (*) |
|---|---:|---:|---:|
| v1-blanding av fem nett (målt på frø 79/83) | +0,0063 % | se 0,0002 | +0,074 % |
| E på v1 s1: 176 analytiske koeffisienter | +0,0086 % | [0,0083, 0,0090] | +0,077 % |
| E på union av to v1-nett | +0,0130 % | [0,0127, 0,0134] | +0,081 % |
| Smale nett S0 / S1 / S2 / S3 / S4 | +0,0170 / 0,0197 / 0,0069 / 0,0175 / 0,0121 % | ± 0,0006 | +0,075 til +0,088 % |
| Brede nett W1 / W2 / W3 | +0,0229 / 0,0213 / 0,0202 % | ± 0,0006 | +0,091 / 0,089 / 0,088 % |
| Brede nett + E, snitt av alle tre | **+0,0225 %** | [0,0221, 0,0230] | **+0,090 %** |
| Beste enkeltpolicy (W1 + E) | +0,0239 % | [0,0233, 0,0244] | +0,092 % |
| **Blanding (0,65 W1+E, 0,35 W2+E)** | **+0,0243 %** | [0,0238, 0,0248] | **+0,092 %** |

(*) Ikke målt direkte: v1 sin måling av s1 mot W6600 (+0,0679 %) pluss gevinsten her. Må bekreftes på PC #1.

### Eksperiment E
- Korreksjonen er gradienten av et skalart ledd i verdifunksjonen, så den er integrerbar.
- På v1 s1 (frø 7): bare W4-ideen fra v1 +0,0005 %, konstant/lineær/kvadratisk per magasin +0,0015 %, sesong +0,0043 %, bare magasin 3-4 +0,0043 %, alt samlet +0,0092 %. Effektene er ikke additive.
- På de brede nettene gir E bare ca. +0,001 %. De har allerede lært det meste.

### Eksperiment G (tillegg til den faste blandingen, frø 89 / 97)
| Variant | v1-nett | Nye nett |
|---|---:|---:|
| Virtuelle magasiner nullstilt hver dag, faste vekter | +0,0034 / +0,0032 % | |
| Nullstilt hver dag, vekter etter måned, pris og vær | **+0,0043 / +0,0043 %** | +0,0002 / +0,0002 % |
| Ukentlig vektendring i nullrommet, elleve kopier (bare frø 7) | | −0,0013 % |

- Etter nullstilling er alle simpleksvekter lovlige uten å skape vann. Hyppigere nullstilling var bedre i alle testene.
- Metoden hjelper når nettene er uenige. De nye er nesten enige, så gevinsten er borte.
- Nullromsmetoden bevarte vannet (brudd 3e-7), men tapte. Målvektene er tilpasset felles tilstand, ikke sprikende virtuelle magasiner.

### Rettelse av metoden fra runde 1
Den adjungerte gradienten i runde 1 holdt vannprisen frosset når nivået endret seg. Parede simuleringer viste at retningen da kan bli feil. Den eksakte varianten (`flersteg`) tar med policyens egen respons, og prediksjonen stemmer nå med simulering (+0,0078 % mot +0,0079 %). Tallene i runde 1 er rene simuleringer og står. Videre trening med eksakt gradient ga ca. +0,001 % på S1 og W1.

### Hvor mye gjenstår?
Øvre grense for W1+E: høyst 0,16 % (se 0,016) under optimum i 2-årsvinduer. Tre brede nett fra ulike startpunkt lander innenfor 0,003 %, E og G finner nesten ingenting mer, og kryssvalidert gevinst er null. **+0,1 % mot W6600 krever ca. +0,008 % til, og ingenting her tyder på at det finnes i denne modellen.** Det er en indikasjon, ikke et bevis.

---

# Runde 1 (kontrollfrø 79 og 83)

20 år, dagssteg, parede baner, samme restvannverdi for alle. Kontrollfrø 79 og 83, 2 x 2048 baner, kjørt én gang etter frys (`results/frys_sha256.txt`). Frø 99, 101 og 103 er ikke brukt.

| Metode | Mot beste v1-nett (s1) | KI95 | Overført mot W6600 (*) |
|---|---:|---:|---:|
| v1 s1 (beste v1-nett) | 0 | | +0,068 % |
| v1-blanding av fem nett | +0,0063 % | se 0,0002 | +0,074 % |
| B: utvidet blanding, 68 policyer (bare frø 7) | +0,0063 % | se 0,0003 | +0,074 % |
| F: omfordelt forbitapping, tillegg (bare frø 7) | +0,0001 % | se 0,00001 | |
| Adjungert trening, S0 | +0,0170 % | [0,0164, 0,0175] | +0,085 % |
| Adjungert trening, S1 | +0,0183 % | [0,0178, 0,0187] | +0,086 % |
| Adjungert trening, S2 | +0,0062 % | [0,0056, 0,0069] | +0,074 % |
| Adjungert trening, S3 | +0,0169 % | [0,0164, 0,0175] | +0,085 % |
| Adjungert trening, S4 | +0,0121 % | [0,0115, 0,0127] | +0,080 % |
| **Bredt nett W (56), én Markov-policy** | **+0,0215 %** | [0,0210, 0,0221] | **+0,089 %** |
| Union S0+W, én Markov-policy (84) | +0,0217 % | [0,0212, 0,0222] | +0,090 % |
| Ny blanding (0,19 S0 + 0,81 W) | +0,0218 % | [0,0213, 0,0223] | +0,090 % |

(*) W6600 finnes ikke på denne PC-en. Tallet er v1 sin måling av s1 mot W6600 (+0,0679 % på frø 71/73) pluss gevinsten her. **Det er ikke målt direkte og må bekreftes på PC #1.** v1 har dessuten en lengre SDDP (Y13200) som aldri ble dømt; mot den vil forspranget trolig være mindre.

Startnettene S0–S4 er v1 sine fem `dir`-nett, og alle fem er rapportert. Frø 2 var svakest i v1 (−0,056 %) og er det fortsatt.

## Hva som ga verdien
**Riktigere vannpriser.** I optimum er vannprisen i dag lik forventet, diskontert vannpris i morgen, unntatt når et magasin er fullt eller tomt. `adjungert.py` måler bruddet på dette langs simulerte baner og retter nettet med vektet Gauss–Newton. Vekten er hvor mye en prisfeil koster (M_E, eksperiment D). v1 brukte evolusjonsstrategi på 2213 vekter, som er mye mer støyende.
- De første 2–3 iterasjonene (ca. ett minutt) ga det meste: +0,0149 % på frø 7.
- Deretter begrenset støy. Kortere hukommelse i målet (κ = 0,97) ga ytterligere +0,002 til +0,013 % per nett.
- Bredere nett (28 → 56) ga ca. +0,003 % over det beste smale.

## Negative funn
- **B:** 63 ekstra kandidater ga ingenting. SDDP-kutt fikk vekt 0. Et kandidatnett hjelper bare hvis halv H-avstand er større enn verditapet, og de svakere nettene er for dårlige til det.
- **F:** riktig og aldri negativ, men 0,0001 %.
- **C (Frank–Wolfe):** med vekt α og regularisering η = α gir FW-steget samme handling som å bruke den nye prisen direkte, så lenge de samme skrankene er aktive. FW tilfører da ikke noe utover bedre priser. Den rene lineære varianten er *ikke* kjørt.
- **Blanding av de nye nettene** gir nesten ingenting over W alene (+0,0003 %).

## Hvor mye gjenstår?
- **Øvre grense (statistisk):** W er høyst 0,17 % (se 0,018) under optimum i 2-årsvinduer med policyens egen sluttpris. For v1 s1 er grensen 0,25 % (se 0,026). Metode: informasjonsrelaksasjon med martingalstraff, 64 baner. Den utelukker verken +0,1 % eller +0,15 % mot W6600.
- **Indikasjon, ikke bevis:** treningen har flatet ut, og de beste nettene ligger bare 0,003–0,010 % fra hverandre (halv H-avstand). Da gjenstår trolig noen få tusendels prosent med denne nettypen. Målet på +0,1 % krever ca. +0,010 % til og ser vanskelig ut.

## Tid (GTX 960)
Smale nett: ca. 4–9 min ekstra per nett. W: startet fra to smale nett, deretter ca. 14 min. Drift: W trenger ca. 3,5 ganger så mange nettoperasjoner som et smalt nett, blandingen i tillegg to virtuelle magasinsett.

## Ikke gjort
Større systemer (n = 16), modellfeil- og historietestene for de nye nettene, og ren lineær Frank–Wolfe.
