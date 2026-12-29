# Flere prisfaktorer: modell og testplan

Skrevet 22.12.2026. **Ingenting her er kjørt eller kodet ennå.** Tidene er anslag fra nattens målinger.

## 1. Spørsmålet

Dagens modell har én usikker prisfaktor. Planen svarer på dette:

> Når prisen drives av 2 og 3 usikre faktorer, holder PINN-en samme kvalitet mot sterkest mulig SDDP, og hvor mye vokser tiden for hver av dem?

### Hva som er kjent fra før
- **To prisfaktorer er ikke nytt for SDDP.** Löhndorf og Wozabal (2021) verdsetter gasslager med flerfaktorpris og optimalt kvantiserte prisgitter. [`fast_sddp`](https://arxiv.org/abs/2612.08576) (Wozabal, desember 2026) kjører en tofaktormodell med 100 noder per steg og en porteføljecase med 1000.
- Tensorgitter (5, 25, 125, 625 noder) er derfor **ikke** en rettferdig motstander alene. SDDP må også få kvantiserte gitter.
- Påstanden «SDDP blir upraktisk ved to faktorer» er trolig feil. En fordel må vises, og ventes først ved tre eller flere.

## 2. Modellen

### Tilstand
Tid `t` (periode 1 år), prisfaktorer `x = (x_1 … x_d)`, fyllingsgrader `S = (S_1 … S_n)`.

### Pris
Sone `s_i = +1` eller `−1` for magasin `i`:

```
P_i(t,x) = mu(t) + x_1 + x_2 + s_i x_3            mu(t) = 1 + 0,3 cos(2 pi t)
dx_k     = -a_k x_k dt + sigma_k(t) dB_k          uavhengige B_k
```

| Faktor | Betydning | a_k (per år) | Halveringstid | sigma_k | Stasjonært standardavvik |
|---|---|---|---|---|---|
| x_1 | kortsiktig pris, **som i dag** | 12 | 3 uker | 1,5 (1 + 0,4 cos 2πt) | ca. 0,32 |
| x_2 | langsiktig prisnivå | 1 | 8 måneder | 0,283 | 0,20 |
| x_3 | forskjell mellom to prisområder | 6 | 6 uker | 0,520 | 0,15 |

`d = 1` er nøyaktig dagens modell. Verdiene for x_2 og x_3 er valgt av meg, ikke tilpasset data. De må begrunnes eller kalibreres før de står i en artikkel.

**Soner:** parallelt er første halvdel av magasinene i sone A og resten i sone B, slik at begge soner har fjell- og kystmagasiner. På kaskade er hvert vassdrag i én sone. Kaskade `n = 4` er ett vassdrag og brukes derfor bare med `d ≤ 2`.

### Magasin, belønning og skranker (uendret)
```
C_i dS_i = (q_i(t) + o_(i-1) - o_i) dt + nu_i sqrt(4 S_i (1-S_i)) dW_i
o_i = u_i + b_i        u = turbin, b = forbitapping/flom
U = sum h_i u_i        h_i(S) = 1 + beta_i (S_i - 1/2)

r = sum P_i h_i u_i - gamma/2 U^2 - 1/2 sum (eps_i u_i^2 + eb_i b_i^2)
```
`o_(i-1)` finnes bare på kaskade. Parallelt er `eb = 0`. Skrankene er `0 ≤ u_i ≤ ubar_i`, `b_i ≥ 0` og veggregelen ved fullt og tomt magasin.

### HJB-likningen
Med `W_i = V_(S_i) / C_i`:

```
rho V = V_t
      + sum_k [ -a_k x_k V_(x_k) + 1/2 sigma_k(t)^2 V_(x_k x_k) ]
      + 1/2 sum_i (nu_i/C_i)^2 4 S_i (1-S_i) V_(S_i S_i)
      + max_(u,b) { r + sum_i W_i (q_i + o_(i-1) - o_i) }
```

### Fordelingen av vann ved flere prisområder
La `lam = P - gamma U` med felles pris `P = mu + x_1 + x_2`. Marginalverdien av turbinvann i magasin `i` blir

```
a_i = h_i (lam + s_i x_3)
```

I `vegg.h` er den i dag `h_i · lam`. Bare det leddet endres. `U` vokser fortsatt med `lam`, og skrankene for `lam` er de samme (`P - gamma U_max` til `P`), så løseren beholder strukturen sin.

## 3. Endringer i koden

| Fil | Endring |
|---|---|
| `vegg.h` | sonetillegg `s_i x_3` i `a_i` (to steder i kaskaden, ett i det parallelle) |
| `sim.cu` | `x` blir en vektor; `d` førstederiverte og andrederiverte i residual og Jacobi; `d` støykilder i simulatoren |
| `gnk.py`, `kpu.py` | nettinnganger fra `5 + 3n` til `4 + d + 3n`; x_2 og x_3 skaleres til samme størrelse som x_1; punktutvalg i `d` prisretninger |
| `eksport2.py` | prisgitter i `d` dimensjoner, tensor og kvantisert |
| `sddpcpu.py` | pris per node og magasin (i dag per node). C++-kjernen får sonetillegget. Selve kuttmetoden er uendret |
| Dommer | interpolasjon mellom prisnoder i `d` dimensjoner |

Ny kode legges i egne filer eller bak et flagg, så dagens resultater kan gjenskapes.

Nettet får 28 nye parametere per faktor (2157 → 2213 ved `n = 4`, `d = 3`). Antall deriverte går fra 5 til 7. Jeg venter derfor under 1,5 ganger tid per steg. Om det trengs *flere* steg, er det åpne spørsmålet.

## 4. Kontroller før noe sammenlignes

Alle må bestås. Den andre er en eksakt fasit og den viktigste.

1. **Tilbake til dagens modell:** `x_2 = x_3 = 0` og `sigma_2 = sigma_3 = 0` gir samme residual, simulering og kutt som nå.
2. **Splittet faktor:** Del x_1 i to faktorer med samme `a` og sesongform, der `sigma_A² + sigma_B² = sigma_1²`. Da er `V(t, x_A, x_B, S) = V_1(t, x_A + x_B, S)` eksakt.
   - Et ferdig enfaktornett med samme vekt på x_A og x_B skal gi identisk residual (float64: 1e-12).
   - Et nytt tofaktornett trent fra bunnen skal gi samme verdi som enfaktornettet, innen 0,005 %.
3. **Vannfordeling med soner** mot SLSQP: 300 av 300 tilstander < 5e-5, inkludert vegger og negativ pris.
4. **Residual og Jacobi** mot autodiff i float64 (< 1e-12), og GPU mot CPU på *trente* nett.
5. **SDDP-ukeproblem** mot HiGHS: 200 tilstander, verdi < 1e-6.
6. **Prisgitter:** forventning, varians og ukekorrelasjon for hver faktor mot den kontinuerlige prosessen. Avvik oppgis per gitter.

## 5. SDDP på sitt sterkeste

| Variant | Noder d = 2 | Noder d = 3 |
|---|---|---|
| **Forenklet:** alle faktorer slått sammen til én | 5 | 5 |
| Tensorgitter | 9, 25 | 27, 125 |
| Kvantisert gitter (minste Wasserstein-avstand) | 25, 50, 100 | 50, 100 |

- **Den forenklede varianten er viktig.** Det er den billige løsningen en praktiker ville valgt. Taper den nesten ingenting, betyr de ekstra faktorene lite, og testen er uten verdi.
- Dommeren prøver både nærmeste node og interpolasjon mellom noder. Det beste velges på frø 7.
- 125 og 250 sveip. Antall tilstander per uke (24 eller 48) velges på frø 7, slik at SDDP ikke bruker unødig tid når noder blir mange.
- Full tuning av 7 eller 11 parametere, som før.
- **Uavhengig kontroll:** `fast_sddp` (MIT-lisens) på en forenklet utgave med lineære ukeproblemer og endelig horisont, `n = 4`. Biblioteket støtter ikke uendelig horisont eller ikke-konvekse problemer, så det kontrollerer SDDP-koden vår, men er ikke hovedmotstander. Installeres bare hvis du sier ja.

## 6. PINN

- Låst oppskrift fra natten: `lslutt=1e-5, tau=.3`, bredde 28, 0 % støtte, 5 treningsfrø.
- Tidsbudsjett per kjøring, `n = 4`: 5, 10, 20 og 40 s. For `n = 8`: 10, 20, 40 og 80 s.
- Samme type korreksjonslag som SDDP. Resultater vises **med og uten**.
- Endringer i oppskriften er lov, men bare valgt på frø 7, og de må da brukes på alle `d`.
- **Kjent risiko:** x_2 er treg. Løsningen kan trenge lengre tid i den retningen, og `tau` må kanskje justeres.

## 7. Gjennomføring

| Trinn | Innhold | SDDP, 4 tråder | GPU |
|---|---|---|---|
| 0 | Kode og kontrollene i del 4 | få minutter | få minutter |
| 1 | **Port:** er de nye faktorene verdt noe? `n = 4`, `d = 2` og `3` | ca. 10 min | ca. 10 min |
| 2 | `d = 2`, `n = 4`, parallelt og kaskade, 9–50 noder | ca. 1,5 t | ca. 15 min |
| 3 | `d = 3`, `n = 4` parallelt, 27–125 noder | ca. 2,5 t | ca. 10 min |
| 4 | `d = 2` og `3`, `n = 8`, parallelt og kaskade, utvalgte gitter | ca. 5,5 t | ca. 30 min |
| 5 | Kontrolldom og tabeller | – | ca. 20 min |

Totalt rundt **9–10 timer CPU og 1,5 time GPU i full fart**, altså én natt. Dempet GPU gir omtrent dobbel GPU-tid. 100 noder ved `d = 2` er ikke med i anslaget (ca. 0,8–1 time per system med `n = 4`).

SDDP-anslagene er skalert lineært i antall noder fra 250 sveip med 5 noder (137–329 s). Natten støtter det: 9 mot 5 noder på `n = 16` ga 1,7 ganger tiden, mot 1,8 ventet.

### Porten i trinn 1
Tren PINN med alle faktorene, og sammenlign med en PINN som bare ser én samlet prisfaktor, i samme simulator. Den samlede faktoren er `x_1 + x_2`, modellert som én prosess med tilpasset varians og ukekorrelasjon; områdeforskjellen `x_3` utelates.
- **Forskjell under 0,02 %:** Stopp. Faktorene betyr for lite, og modellen må endres før noe mer kjøres.
- **Ellers:** Gå videre.

## 8. Regler for dommen (låses før kjøring)

- **Mål:** diskontert verdi over 40 år, parvis på felles tilfeldige tall, 100 steg per år, 2048 baner.
- **Frø:** tuning bare på 7. Nye kontrollfrø **53 og 59**, fordi 37 og 47 er sett mange ganger. Jeg fant ingen bruk av 53, 59 eller 103 i denne mappen. **103** foreslås som låst sluttfrø for denne studien. 99 og 101 røres ikke.
- **SDDP regnes som konvergert i gitteret** når dobbelt så mange noder endrer tunet verdi med under 0,01 %.
- **Tid til kvalitet:** tid til 0,02 % under beste verdi *noen av metodene* oppnår. Oppgis for GPU, én CPU-kjerne og fire tråder. Tuning og kompilering oppgis separat.

| Utfall ved d = 3 | Hva artikkelen kan si |
|---|---|
| PINN ≥ SDDP i verdi for alle treningsfrø, og tidsforholdet er minst 3 ganger større enn ved d = 1 | «PINN-en skalerer klart bedre med antall prisfaktorer» |
| PINN ≥ SDDP i verdi, men tidsforholdet vokser lite | «Raskere, men samme skalering» |
| Kvantisert SDDP med få noder er like god og rask | Ingen skaleringspåstand. Sies rett ut |
| PINN < SDDP, eller noen treningsfrø feiler | PINN-en taper her. Finn årsaken før noe annet |

## 9. Hva jeg tror, og hvor sikker jeg er

- **Kode og kontroller:** overkommelig, siden endringene er lokale.
- **PINN-tid:** vokser trolig lite per faktor.
- **SDDP:** klarer trolig `d = 2` godt med 25–50 noder. Tiden blir da rundt 10–30 minutter på `n = 4`, noe som er fullt brukbart i praksis.
- **Den mest sårbare delen av påstanden:** at SDDP *trenger* mange noder. I dag ga 9 noder ingen gevinst over 5. Holder 27 noder ved `d = 3`, er tiden bare ca. 15 minutter på `n = 4`.

Et klart gjennombrudd krever derfor sannsynligvis `d = 3` sammen med `n ≥ 8`, eller flere faktorer enn dette. En naturlig fjerde faktor er brensel- og CO₂-pris (`a = 3`, standardavvik 0,15).

## 10. Litteratur å lese før skriving

- Löhndorf og Wozabal (2021): gasslager med flerfaktorpris og prisgitter
- Wozabal (2026), [`fast_sddp`](https://arxiv.org/abs/2612.08576)
- Downward, Dowson og Baucke (2020), [SDDP med prisprosess i målfunksjonen](https://optimization-online.org/2018/02/6454/). [SDDP.jl](https://sddp.dev/dev/tutorial/objective_states/) har metoden, men kaller den eksperimentell og regnetung
- [InFlow](https://arxiv.org/abs/2609.11339): HJB og periodisk SDDP for lager

Jeg har lest utdrag av disse, ikke hele artiklene.
