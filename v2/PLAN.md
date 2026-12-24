# Plan v2 (oppdatert 24.12.2026, før kontrollfrøene er brukt)

1. **B:** ferdig, negativt utover v1-blandingen. 2. **F:** ferdig, +0,0001 %. 3. **C:** adjungert trening av bedre enkeltpolicyer, deretter fullt korrigerende vekter.

## Regler for sluttkontrollen (skrevet før kjøring)
- All tuning, alle vekter og valg av iterat skjer på frø 7 og egne treningsfrø (5000+, 9000+, 3xxxx).
- Så fryses: alle fem videretrente nett (S0–S4, siste iterat, ingen utvelgelse), en union (Markov, pris-snitt) og en blanding med vekter fra frø 7.
- Kontroll én gang på frø 79 og 83, 2048 baner hver, 20 år, dagssteg. Alt rapporteres, også nett som taper.
- Frø 99, 101 og 103 røres ikke.
- Referanse her: s1 og v1-blandingen, på samme baner. Tall mot W6600 er overført via v1 (s1 = +0,0679 %) og må bekreftes på PC #1.

**Fryst før kontroll (sjekksummer i `results/frys_sha256.txt`):** S0–S4, bredt nett W (56), union av S0+W (84) og blanding {S0: 0,188, W: 0,812}. Hovedtall: blandingen og W mot s1 og mot v1-blandingen.

## Tillegg: E og G (skrevet før kjøring)
- **E:** W_ny = W + grad(phi)/C, phi = sum c_mj T_m(t,x) p_j(S) (integrerbar). Koeffisientene velges med adjungert Gauss-Newton på treningsfrø og steglengde på simulert inntekt. Prøves på v1 s1, på W og på unionen.
- **G:** (1) nullstilling av virtuelle magasiner til fysisk tilstand hver R-te dag, (2) sesong-/tilstandsavhengige vekter, som er fritt tillatt når kopiene er nullstilt, (3) ukentlig vektendring i nullrommet til [V;1'] uten nullstilling.
- Valg på frø 7 og egne treningsfrø. Kontroll én gang på **89 og 97**, 2 x 2048 baner. Alt som fryses rapporteres.

### Frysliste E/G (skrevet før 89/97)
Enkeltpolicyer: S0–S4 (v2), eksS1, eksW, eksW2, eksW3 (siste iterat av alle tre brede), e_s1, e_v1union, e_W, e_W2, e_W3. Blanding av disse med vekter fra frø 7. G: v1-puljen med daglig nullstilling og tilstandsvekter, og ny pulje med tilstandsvekter, begge med vekttabellene som allerede er lagret. Hovedtall: snittet av e_W, e_W2, e_W3, og blandingen.
