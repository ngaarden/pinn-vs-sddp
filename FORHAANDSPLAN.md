# Forhåndsplan for å styrke SDDP (skrevet 23.12.2026 kl. 16.15, før noen av kjøringene)

PINN-nettene er frosne: `dbell_kas4_P`, `dbell_kas16_T`, `direkte_kas16x3_v`, `direkte_kas16x4_v`, `nett/ev/t60_w28dir` og `t60_w28dirv`. De trenes eller velges ikke på nytt, uansett hva SDDP oppnår.

1. **Sira–Kvina, 3×5×5:** fortsett fra 3307 s til 6600 s. Gir doblingen under 0,005 % på frø 7 (tunet), regnes SDDP som konvergert. Ellers fortsett til 13 200 s.
2. **n = 16, tre faktorer:** 3×5×3 fra 1805 til 3600 s, og et finere gitter til samme totaltid.
3. **n = 16, fire faktorer:** 3×3×3×3 fra 1811 til 3600 s, og et finere gitter til samme totaltid.
4. SDDP-referansen er den varianten som er best på frø 7. Den dømmes så på 71 og 73, og resultatet erstatter tabellen, også hvis PINN taper.
5. **Trengs PINN-treningen?** Samme finpuss på inntekt, samme budsjett, fra (a) tilfeldig nett, (b) nett tilpasset SDDP sin verdifunksjon, (c) PINN.
6. **Uavhengig revisor:** vannbalanse og inntekt regnes på nytt i float64 med egen kode for PINN og SDDP.
7. **SDDP.jl** brukes som kontroll av vår egen SDDP på Sira–Kvina.

Frø 99, 101 og 103 brukes ikke. Den låste sluttesten venter på gjennomgang av koden.

## Tillegg 23.12 kl. 16.35, før noen dom mot de nye SDDP-kjøringene

Tre nett er for få til et troverdig usikkerhetsanslag. For n = 16 med tre og fire faktorer trenes derfor frø 3 og 4 med **nøyaktig samme oppskrift** (60 s, 60 s diskret Bellman, 20 runder finpuss). **Alle fem nett rapporteres**, uansett resultat. Nettene som fantes fra før, røres ikke.
- 17.58: dobling 3307 -> 6605 s ga +0,007 % paa froe 7 (over 0,005 %). Fortsetter til 13 200 s etter regelen.
- 20.15: PINN paa fire CPU-kjerner faar ogsaa froe 3 og 4 (samme oppskrift, 60 og 300 s). Alle fem rapporteres. Paa 1 kjerne gjentas 240 s med standard batch.
- 23.12 kl. 23.30 (foer kjoering): n = 16, en faktor, faar ny SDDP paa 2700 s (fire kjerner, fra bunnen), slik n = 32 faar. Referansen er den som er best paa froe 7. PINN-nettene er frosne.
