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
