# Mer inntekt fra vannkraftkaskaden

**Arbeidsnotat · Sira-Kvina · 24. desember 2026**

Målvariabelen er forventet diskontert driftsinntekt med felles sluttvann. Den nye metoden simulerer parallelle virtuelle magasiner, én kopi per policy, og gjennomfører en fast vektet sum av handlingene deres. På kontrollbanene gir den 20,036314 mot 20,035060 for nett 1 og 20,021457 for W6600. Den koster flere nettkall. Nedenfor skiller vi mellom eksakte identiteter, målinger og hypoteser om ytterligere inntekt.

## 1. Modellen som gjør konstruksjonen mulig

Bruk fysiske vannmengder v = CS, med diagonal kapasitetsmatrise C. For en kjede er B identiteten med −1 rett under diagonalen. La a = (u,b) være turbintapping og forbitapping i rater, A = [B B], q observert tilsig, h = 1/365 og β = exp(−ρh). Da gjelder

    v⁺ = v + h(q−Aa),   0 ≤ v⁺ ≤ C1,   0 ≤ u ≤ ū,   b ≥ 0.

Med konstante energiutbytter k, prispåslag d og felles pris P er inntekt per tidsenhet

    R(a) = cᵀa − ½aᵀHa,
    c = ((P1+d)⊙k, 0),
    H = blokkdiag(diag(ε)+γkkᵀ, diag(ε/2)) ≻ 0.

Dette følger direkte av frem_ i fp_sim.cu, systemoppsettet i ev.py og fp_gpuk.py. ev_sy setter både magasinavhengig fallkorreksjon og direkte lagringsstøy til null. Tilsig og pris er fortsatt stokastiske. Den felles værfaktoren er eksogen. Den resulterende økonomien er

    J = E[Σₜ βᵗ h Rₜ(aₜ) + βᵀ F(v_T,x_T)].

Korreksjonene nedenfor bruker bare informasjon tilgjengelig før beslutningen. Det følger av lineær vannbalanse at kontinuerlige tilpasninger av tapping kan sammenlignes over hele banen, ikke bare i samme tilstand.

## 2. Eksakt forbedring ved blanding av gjennomførbare baner

Alle virtuelle kopier starter med samme magasin og observerer nøyaktig samme eksogene historie. Kopi i kjører sin egen styring i sin egen virtuelle tilstand. Velg w på simplekset før banen begynner. Utfør a = Σ wᵢaᵢ fysisk. Anta induktivt at v = Σ wᵢvᵢ. Da er

    v⁺ = Σ wᵢvᵢ + h(Σ wᵢq − AΣ wᵢaᵢ) = Σ wᵢvᵢ⁺.

Alle skranker bevares ved konveksitet. Dermed er policyen kausal og gjennomførbar. Det er generelt feil å la alle nett se bare det fysiske magasinet og bruke samme lønnsomhetsformel. Fukting, tap, prisrespons eller virkningsgrad som avhenger ikke-lineært av lagring krever en ny analyse.

Utvid kvadratet. For hvert steg og hver bane gjelder

    R(Σ wᵢaᵢ) − Σ wᵢR(aᵢ)
      = ½ Σ wᵢ ‖aᵢ−ā‖²_H
      = ½ Σ_{i<j} wᵢwⱼ ‖aᵢ−aⱼ‖²_H.

Det lineære salgsleddet kansellerer. Premien kommer fra redusert markedspåvirkning, turbinkostnad og forbitappingskostnad. Dette er en forbedring mot det vektede gjennomsnittet. Å slå den beste komponenten krever mer.

Sett Dᵢⱼ = E Σ βᵗh ‖aᵢ−aⱼ‖²_H og L(w) = βᵀ E[F(Σ wᵢvᵢ)−Σ wᵢF(vᵢ)]. Da

    J(w) = Σ wᵢJᵢ + ½ Σ_{i<j} wᵢwⱼ Dᵢⱼ + L(w).

For konkav sluttverdi er L ≥ 0. Multilineær ekstrapolasjon utenfor faktorgitteret kan gi negative vekter i hale.py. Derfor evalueres sluttvannet eksplisitt også på blandingen. Ingen antakelse om fortegn på L brukes i rapporterte verdier.

**Kriterium for to kandidater.** La A være best, B svakere, Δ = J_A−J_B ≥ 0 og α andelen B. Uten terminalkorreksjonen er merverdien α(D/2−Δ)−Dα²/2. Ved D > 0 er optimal andel

    α* = max(0, ½−Δ/D),    gevinst = (D/2−Δ)₊²/(2D).

Ved D = 0 velges A. Den svakere policyen er verdifull når D > 2Δ. Resultatet er også en tilstrekkelig forbedringsbetingelse ved konkav sluttverdi. Det gir en direkte test for om man skal inkludere et nytt nett eller et sett SDDP-kutt.

**Flere kandidater.** Velg referanse 1, dᵢ = aᵢ−a₁, Gᵢⱼ = E Σ βᵗh dᵢᵀHdⱼ. Siden zᵀGz = E Σ βᵗh ‖Σ zᵢdᵢ‖²_H ≥ 0, er maksimering av

    f(w) = (J + diag(G)/2)ᵀw − wᵀGw/2

et konkavt kvadratisk problem. Det løses én gang på piloten. Feilen i målet er eksakt L. Dersom |L| ≤ δ uniformt, taper maksimatoren av f høyst 2δ mot optimal blanding for samme populasjon. Dette er ikke en generaliseringsgaranti. KKT gir ∇ᵢf = λ når wᵢ > 0 og ∇ᵢf ≤ λ ellers. Maksimal koordinatgradient minus wᵀ∇f er en øvre grense for gjenstående gevinst i dette surrogatet ved konkavitet.

## 3. Hvilke nye styringer bør vi trene?

For nåværende blanding ā og en ny gjennomførbar bane a, sett d = a−ā. Den ensidige marginalinntekten i driftsleddet er eksakt

    g(a) = E Σ βᵗh (cₜ−Hāₜ)ᵀdₜ.

Med en andel α blir gevinsten αg − α²D/2. Legg til differansen av sluttverdier. Prisene som neste styring bør møte under trening er derfor

    turbine i: kᵢ(P+dᵢ−γ kᵀū_mix) − εᵢ ū_mix,i
    forbitapping i: −εᵢ b_mix,i/2.

Her betyr ū_mix blandingens faktiske turbintapping. Den kan beregnes før det nye nettet velger handling. Ny styring har egne virtuelle magasiner. Tilleggsinformasjonen fra de andre styringene er kausal. Den lineære oppgaven er å flytte vann til dager og turbiner med høy marginalinntekt. Tilfeldig variasjon mellom nett er ikke et mål i seg selv.

For en differensierbar konkav F inngår også βᵀ E[∇F(v̄_T)ᵀ(v_T−v̄_T)]. Et supergradientvalg gir en øvre støtte ved knekk. Dersom den lineære oppgaven løses globalt over alle tilpassede, gjennomførbare baner, er maksimal lineær gevinst en øvre grense for optimalitetsgapet ved konkavitet. Et trent nett gir bare en kandidat. Dets oppnådde lineære verdi er ingen øvre grense. Reoptimaliser alle vektene etter hver ny kandidat. Kontroller terminalleddet med den virkelige evaluatoren.

**Hvis vektene skal endres i drift.** Et fritt bytte av vekter kan skape vann. Ved tid t kan nye vekter brukes når Vₜw_ny = v_fysisk, der Vₜ har virtuelle vannvolumer som kolonner, i tillegg til simplekskravet. Med fem nett og fire magasiner er det ved full affin rang ingen fri retning. Med minst seks finnes en nullretning og ved indre vekter kan den brukes lokalt. Et alternativ er å starte alle kopiene på nytt fra faktisk v ved et forhåndsvalgt tidspunkt. Garantien gjelder da bare innen hvert segment, og terminaleffekten må tas med.

## 4. Aktiv mengde og økonomisk gradienttap

La W være vannverdien i fysiske enheter. Den lokale allokatoren maksimerer R(a)−WᵀAa. Hold den aktive flaten Ea=e fast og velg en basismatrise Z for nullrommet til E. KKT-stasjonaritet i tillatte retninger er Zᵀ(c−Ha−AᵀW)=0. Differensiering gir

    P_E = Z(ZᵀHZ)⁻¹Zᵀ,
    δa = −P_E AᵀδW,
    M_E = A P_E Aᵀ.

Fordi P_E H P_E = P_E, er tapt sann lokal Hamilton-verdi eksakt ½δWᵀM_EδW så lenge begge optimum ligger på samme aktive flate. Over et skifte av flate følger øvre grense ½δWᵀAH⁻¹AᵀδW ved å bruke den perturberte løsningens variasjonsulikhet og fullføre kvadratet. Dette gjelder den lokale kvadratiske allokatoren.

Med en glatt konkav fortsettelsesverdi er den negative Hessianen av Q/h lik H_eff = H − βh Aᵀ E[∇²_v V] A. Derfor er øyeblikksmålet M_E en proxy. Langtidsvirkning krever H_eff eller parede utrullinger. I fullstegstilfellet er den riktige vannverdien β E[∇_v V(t+h,x′,v⁺)], ved den valgte ettertilstanden. Feil i prisprognose, usikkerhet eller aktive skranker kan endre rangeringen.

**Treningsmål uten en kjent optimal vannverdi.** Bruk den virtuelle blandingen som lærer og beregn (v̄,ā) fra samme historie. Minimer

    max_{a∈K(v̄)} [R(a)−WθᵀAa] − [R(ā)−WθᵀAā].

Danskin gir gradient A(ā−aθ) i W. Ved sterk konkavitet er tapet minst ½‖aθ−ā‖²_H. Hvis læreren har en annen fordeling mellom turbin og forbitapping enn allokatoren kan realisere, optimer denne fordelingen først ved å holde o=u+b fast. Det bevarer alle ettertilstander og kan bare øke løpende inntekt. En enkelt Markov-policy kan likevel mangle lærerens hukommelse. Godkjenn eleven på egne inntektsbaner.

## 5. Hvor sitter følsomheten i Sira-Kvina?

I pilotens 128 baner, to år, nett 1 og 365 døgn per år identifiserte vi aktive grenser med toleranse 10⁻⁵ for u, b og neste normaliserte magasin. Kombiner relevante rader fra I og A til E. Med LLᵀ = H⁻¹ og Q = I − (EL)†EL er LQ et hvitnet tangentrom og M_E = (ALQ)(ALQ)ᵀ. Pseudoinversen tåler redundante grenser. Dette er et estimat av aktiv flate. Svakt aktive skranker kan ha forskjellige ensidige responser.

| Kraftverk | Kapasitet / maks turbin i døgn | Turbin ved grense | Neste lager ved grense | Diagonal i gjennomsnittlig M |
|---|---:|---:|---:|---:|
| 1 | 161,84 | 83,47 % | 0,38 % | 1,19 |
| 2 | 45,32 | 75,56 % | 10,50 % | 3,07 |
| 3 | 3,20 | 28,96 % | 22,20 % | 6,99 |
| 4 | 4,96 | 37,82 % | 12,84 % | 95,50 |

Egenverdier 95,980, 7,285, 2,967 og 0,509. Første retning er om lag (−0,0004, −0,0007, −0,0732, 0,9973). Den forklarer 89,92 % av sporet ved isotrop feil i fysisk vannverdi. Hvis feilen gjelder gradienten i normalisert magasin, må matrisen transformeres med C⁻¹ på begge sider. Prosenten er ingen måling av andel tapt inntekt. Den lave egenkostnaden ε₄ = 0,005637 gir H₄₄ = 0,005970. Når bare siste turbin er fri, er responsen på W₄ lik −1/H₄₄ ≈ −167,5. Et avvik på 0,001 kan da endre tappingen med 0,168 rateenheter før en grense treffes.

Test én billig modifikasjon W₄ ← W₄ − q(S₄−½). Den svarer til å legge −C₄q(S₄−½)²/2 til verdien. Positiv q øker vannverdien ved lav fylling og senker den ved høy fylling. Kjør begge fortegn. For pilotinntekt j(q) og liten δ estimeres stigning og krumning ved (j(δ)−j(−δ))/(2δ) og (2j(0)−j(δ)−j(−δ))/δ². Bare når krumningen er positiv og estimatet er stabilt gir kvotienten et nytt lokalt maksimum. Bruk de faktisk testede policyene ved skifter av aktiv flate.

## 6. Reduksjon med økonomiske vekter og periodiske moder

For en periodisk referansebane og lineær feiltransport eₜ₊₁ = Fₜeₜ måles lokal konsekvens med Lₜ = h E[M_E|t]. For feil i en annen koordinat med vannverdijacobi Dₜ erstattes M_E av DₜᵀM_EDₜ. Den diskonterte konsekvensen over én periode med N steg er

    O = Σ_{j=0}^{N−1} βʲ ΦⱼᵀLⱼΦⱼ,    Φ₀=I, Φⱼ₊₁=FⱼΦⱼ.

Ved repetisjon med monodromi P=Φ_N tilfredsstiller observabilitetsgramianen G = O + βᴺ PᵀGP. Rekken Σᵢ β^(Ni)(Pⁱ)ᵀOPⁱ konvergerer når spektralradiusen til β^(N/2)P er under én. Dette følger av geometrisk avtagende potensnormer etter et endelig transientledd. Diskontering alene utelukker ikke ustabil feiltransport. Ved stokastiske F kreves en analyse av andre momenter og forventet konjugasjon, ikke produkt av middelmatriser.

Anta nå at bare initialfeilen komprimeres og at dens sentrerte kovarians er Σ. For en rang-r lineær rekonstruksjon R er forventet kvadratisk kostnad ½‖G^(1/2)(I−R)Σ^(1/2)‖²_F. Hvite koordinater gir en eksakt løsning. La U inneholde topp-r egenvektorer til Σ^(1/2)GΣ^(1/2). Velg R = Σ^(1/2)UUᵀΣ^(−1/2) på støtten. Da er restkostnaden nøyaktig halvparten av summen av de forkastede egenverdiene ved beste rang-r-approksimasjon. Det er feilens kovarians som trengs, ikke kovariansen til fylling alene.

Dette beviser et resultat for den lineære, kvadratiske modellen. For faktisk policy trengs i tillegg kontroll på endring av okkupasjonsmål, avvik i tangentdynamikk og skifte av aktive flater. Ved tilstandsavhengig M og korrelert feil kan E[eᵀMe] ikke faktoriseres i to middelverdier. Estimer i så fall direkte paret verdi per sesong og aktiv mengde. Ikke komprimer bort øvrige retninger på grunnlag av de fire egenverdiene i del 5.

## 7. Sikker kunnskap om verdigapet

En dual for konstant fallhøyde kan bygges uten et separat globalt ikke-lineært optimeringsproblem. Velg en integrerbar vannpris λₜ som er kjent ved t og adder nullleddet βᵗ λₜᵀ(vₜ+hqₜ−hAaₜ−vₜ₊₁). For k ≥ 1 er vₖ valgt før faktorinnovasjonen ved k, så vi kan erstatte λₖ i koeffisienten til vₖ med mₖ=E[λₖ|historie til k−1]. Hvis vₖ har direkte ny støy gjelder ikke dette trinnet. Samling av ledd og separat maksimering over boksene gir

    U(λ) = E[λ₀ᵀv₀ + Σₜ βᵗh(λₜᵀqₜ + ψₜ(λₜ))
           + Σ_{k=1}^{T−1} β^(k−1) Σᵢ Cᵢ(βmₖᵢ−λₖ₋₁,ᵢ)₊
           + β^(T−1) sup_{0≤z≤C} {β F(z,x_T)−λ_T₋₁ᵀz}],

    ψₜ(λ) = sup_{0≤u≤ū,b≥0} [(cₜ−Aᵀλ)ᵀa − ½aᵀHa].

Terminalsupremumet tillater ekstra informasjon og er dermed konservativt. Uavhengig av om F er konkav er J* ≤ U når alle ledd er gyldig beregnet. For konkave kutt kan siste ledd finnes med lineær optimering ved ikke-negative interpolasjonsvekter. Ved negative vekter må en gyldig øvre konvolutt brukes. Forbitapping har løsning bᵢ = (−(Bᵀλ)ᵢ)₊/(εᵢ/2). Turbinene har uᵢ = clip((cᵢ−(Bᵀλ)ᵢ−γkᵢU)/εᵢ,0,ūᵢ), U = kᵀu. Høyresiden av siste likning er ikke-økende i U. Dermed finnes entydig total produksjon ved skalart rotsøk. En numerisk prøveløsning undervurderer supremumet. Bruk tangentens boksstøtte for å legge til et sertifisert restledd.

**Lokalisering av tap.** Trekk en evaluert policy fra U. Etter forventning er gapet summen av ikke-negative lokale bidrag. Turbinbidraget er ψ minus realisert justert inntekt. Lagerbidraget per koordinat er

    (Cᵢ−vₖᵢ)(dₖᵢ)₊ + vₖᵢ(−dₖᵢ)₊,   dₖ = βmₖ−λₖ₋₁.

I tillegg kommer terminalgapet. Et stort positivt d i et halvtomt magasin angir mulig verdi av mer vann der. Det kan også skyldes dårlig dualpris. Minimer først grensen på treningsbaner, frys λ og vurder gap og forbedringsforslag på separate baner. Den samme λ kan brukes for to styringer hvis den er definert på felles eksogen historie, eksempelvis ved en fast virtuell referanse. Da er forskjellen i totale gap nøyaktig den motsatte forskjellen i inntekt.

Ved simulering av m kan man bruke betinget forventningsrette indre trekk. Konveksitet av positiv del gir en konservativ forventningsgrense ved Jensen. En tilfeldig enkeltsimulering er ingen sikker øvre grense. Et lært m med ukjent skjevhet gir ingen garanti. Alternativt behold λₖ direkte inne i positiv del. Det er en gyldig, ofte løsere, banerelaksasjon. For en uendelig periode må det dessuten finnes en gyldig terminalmajorant. Ingen ny tallfestet optimalitetsgrense er beregnet her.

## 8. Kontinuerlig rand og et konkret bytte av tapping

I den tørre deterministiske modellen ρV = max_{u≥0}[(p−V′)u−cu²/2], V(0)=0, p,c,ρ>0, blir ρV=(p−V′)²/(2c) på positiv indre gren uten øvre binding. Med V′(0+)=p følger V=ps+o(s), dermed V′=p−√(2cρp)√s+o(√s) og V=ps−(2/3)√(2cρp)s^(3/2)+o(s^(3/2)). Positivt tilsig eller diffusjon endrer balansen. For σ²(s) av orden s blir diffusjonsleddet ved denne profilen av orden √s og kan dominere rabattleddet av orden s. En universell 3/2-arkitektur er derfor ubegrunnet.

Ved fullt magasin og venstremaksimum av forskjellen f er f′₋ ≥ 0. En tillatt ikke-positiv drift bidrar dermed ikke positivt til øvre estimat. For additiv normalstøy før klipping er d E[clip(y+σZ,0,1)]/dy = Φ((1−y)/σ)−Φ(−y/σ) ved dominert konvergens for σ>0. I hovedforsøket er σ=0. Ingen av disse asymptotikkene er nødvendig for å forklare blandingsgevinsten.

Et diagnostisk bytte senker turbin i med z nå og øker den med z neste steg, med alle andre handlinger uendret på en virtuell referanse. Mellomliggende volum endres med hBᵢz, og to steg etter er det gjenopprettet. Ved konstant fallhøyde er den eksakte inntektsendringen

    h z (βmᵢ,t+1−mᵢ,t) − h(1+β)Hᵢᵢ z²/2,    m=c−Ha.

Positiv z krever blant annet plass oppstrøms, vann nedstrøms og fremtidig ledig turbin. Neste marginalpris og kapasitet er ukjent ved valget. Et bytte bestemt fra realisert fremtid er bare en diagnose. Med kjent robust handlingsintervall kan forventet differanse brukes og z klippes til intervallet. Hvis intervallet er trivielt må andre steg få eksplisitt tilpasset recourse, og formelen for fast bytte kan ikke brukes direkte.
