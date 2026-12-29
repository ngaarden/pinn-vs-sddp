# Hva finnes fra før? (søk 23.12.2026)

Lest i sammendrag og utdrag, ikke hele artikler, med mindre det står noe annet. **Alt må leses skikkelig før innsending.** Et nettsøk kan ikke bevise at noe er nytt.

## Nærmest oss

| Arbeid | Hva de gjør | Forskjellen fra oss |
|---|---|---|
| [Valuing operational flexibility in hybrid energy systems](https://www.sciencedirect.com/science/article/pii/S030626192600070X) (Applied Energy 2026) | PINN/Deep Galerkin på HJB for gasskraft, vind og lager med to tilfeldige priser | Referansen er en analytisk lineær-kvadratisk modell. Sammendraget nevner verken SDDP eller kaskade. **Må siteres.** |
| [TS-DDR](https://arxiv.org/html/2405.14973) (arXiv 2405.14973, første del av teksten gjennomgått) | Nevral beslutningsregel for vann- og varmekraft i Bolivia, 11 vannkraftverk. 0,15 % bak SDDP etter 0,4 t trening mot 1,1 t | Lærer policyen med dualverdier fra optimeringen, ikke en likning for vannverdien. Beste modellfrie RL lå 2,4 % bak. **Viktigste sammenligning.** |
| [Hjelmeland, Fraktal/Lyse 2022](https://www.sintef.no/contentassets/106baff79dc44ca5897fea4c51b1cfa7/pl3_3-hjelmeland_fraktal.pdf) (lysark, lest) | RL mot SDP/SDDP med norsk kraftprodusent | Likt på ukesverdier, ca. 20 % dårligere på timesnivå |
| [Hajji, HEC Montréal 2024](https://biblos.hec.ca/biblio/memoires/hajji_iheb_m2024.pdf) (masteroppgave) | REINFORCE mot SDDP for Québec | 0,3 % mellom metodene, uklart i utdraget hvem som er best |
| [ν-SDDP](https://arxiv.org/abs/2112.00874) (ICLR 2022), [TranSDDP](http://proceedings.mlr.press/v202/kim23r/kim23r.pdf) (ICML 2023) | Nett som foreslår kutt til SDDP | Lærer av mange ferdigløste problemer. Vi løser ett problem uten fasit |

## Bakgrunn som må med

- **SDDP med uendelig horisont og sykluser:** [Dual dynamic programming over an infinite horizon](https://arxiv.org/pdf/2303.02024). Vår SDDP er av denne typen, så metodedelen må plassere den mot denne.
- **HJB for vannkraft med klassiske metoder:** [kaskade med Lagrange-relaksering](https://arxiv.org/pdf/2311.00794) og [pumpekraft med tilstandsgrenser](https://arxiv.org/pdf/1909.06854). Få tilstander om gangen.
- **PINN for HJB:** [policyiterasjon med feilgrenser](https://arxiv.org/pdf/2508.01718). De advarer om at lav residual ikke gir god styring, fordi styringen kommer fra gradienten. Det passer med det vi så.
- **Kontinuerlig mot diskret likning:** [PhiBE](https://arxiv.org/pdf/2405.12535) og [Monotone Neural Policy Iteration](https://arxiv.org/html/2605.07116v2). **Viktig nyanse:** diskret residual er brukt før. Vårt bidrag er å måle hva feil tidssteg koster i inntekt, og at etterlæring fra en ferdig PINN retter det.
- **Andreordens trening av PINN:** [Robust and accurate PINNs](https://arxiv.org/pdf/2612.19408) og energi-naturlig gradient (Müller og Zeinhofer). Gauss–Newton er altså ikke nytt i seg selv.

## Hva vi forsvarlig kan påstå

- **Kan ikke påstås som nytt:** PINN for HJB, Gauss–Newton for PINN, diskret Bellman-residual, nevrale policyer mot SDDP.
- **Fant ingen som har gjort:** HJB-PINN på kaskader med mange magasiner målt mot en tunet SDDP, med samme dommer og samme tilfeldige tall, på en tidels prosent eller finere. Skriv «så vidt vi vet».
