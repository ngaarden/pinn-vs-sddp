# Sterkere SDDP, tid til kvalitet og speedup (22.12.2026)

**1. PINN-ledelsen holder.** Ingen av de sterkere SDDP-variantene som er testet, slår referansen med K=5 og 3000 iterasjoner.
Ved 1500 iterasjoner var finere SDDP litt bedre enn K=5, men ved 2000 er den fordelen borte for K=15. Finere SDDP med 3000 iterasjoner er ikke testet.
**2. PINN når kvaliteten på sekunder.** Fra 2,5 s (n=4) og 3 s (n=8) er alle nett bedre enn beste SDDP, som brukte 5394 og 7149 s.
**3. Speedup er ca. 27x ved samme kvalitet** (270 s til 10 s ved n=4, 330 s til 12 s ved n=8). Det krever GPU.

Alle tall er diskontert verdi over 40 år, parvis, med veggregel, på frø 31, 37 og 47. Tuning skjer kun på frø 7. Frø 99 og 101 er ikke brukt.

## 1. Spiser sterkere SDDP opp ledelsen?

Alle SDDP-varianter er tunet med de samme 7 parameterne. Tabellen viser % mot sterkeste SDDP (K=5, 52 steg, 3000 iterasjoner).

| n=4, iterasjoner | K=5, 52 steg | K=9, 52 steg | K=15, 52 steg | K=9, 104 steg |
|---|---|---|---|---|
| 400 | −0,072 | −0,054 | −0,077 | −0,102 |
| 700 | −0,044 | −0,036 | −0,034 | −0,062 |
| 1000 | −0,049 | −0,045 | −0,042 | −0,038 |
| 1500 | −0,020 | – | **−0,008** | **−0,011** |
| 2000 | −0,009 | – | **−0,013** | ikke kjørt |
| 3000 | **0** | – | ikke kjørt | ikke kjørt |
| Regnetid ved 1500 | 1839 s | – | 5806 s | 6976 s |

| n=8, iterasjoner | K=5, 52 steg | K=9, 52 steg |
|---|---|---|
| 1000 | −0,042 | −0,085 |
| 1500 | −0,048 | −0,031 |
| 2000 | −0,027 | −0,038 |
| 3000 | **0** | ikke kjørt |

- PINN ligger på **+0,071 til +0,076 %** (n=4, 5–20 s) og **+0,094 til +0,098 %** (n=8, 12–30 s) på samme skala.
- Ved 1500 iterasjoner gir finere SDDP 0,009–0,012 prosentpoeng ved n=4, til ca. 3–4 ganger regnetiden. Ved 2000 iterasjoner er K=15 derimot 0,004 prosentpoeng *dårligere* enn K=5, og 0,005 dårligere enn seg selv ved 1500. Forskjellene er altså på nivå med støyen mellom sjekkpunkter. PINN leder med +0,084 til +0,089 % mot K=15 ved 2000 iterasjoner (9330 s). Ved n=8 er det ingen klar gevinst.
- **Glattet SDDP** (myk overgang mellom kutt, en åttende parameter) gir SDDP +0,005 % (n=4) og +0,008 % (n=8). PINN leder da med +0,070 og +0,089 %.
- Antall iterasjoner betyr mer enn oppløsning. K=5 forbedres fortsatt mot slutten: +0,007 (n=4) og +0,023 (n=8) prosentpoeng fra 2500 til 3000. SDDP er altså ikke helt konvergert.

## 2. Tid til samme kvalitet

% mot sterkeste SDDP. PINN-tallene er snitt av 5 frø, med verste frø i parentes.

| SDDP (tunet), 1 CPU-tråd | n=4 | n=8 |
|---|---|---|
| 200 iterasjoner | 152 s: −0,170 | 196 s: −0,284 |
| 400 | 323 s: −0,072 | 413 s: −0,156 |
| 1000 | 1050 s: −0,049 | 1257 s: −0,042 |
| 2000 | 2816 s: −0,009 | 3306 s: −0,027 |
| 3000 | 5394 s: 0 | 7149 s: 0 |
| 3000, utunet | 5394 s: −0,183 | 7149 s: −0,367 |

| PINN kaldstart, RTX 2080 | n=4 | n=8 |
|---|---|---|
| 2 s | **−2,582 (−13,163)**: 1 av 5 feiler | – |
| 3 s | +0,067 (+0,060) | +0,078 (+0,073) |
| 5 s | +0,071 (+0,070) | +0,086 (+0,078) |
| 10 s (n=4) / 12 s (n=8) | +0,074 (+0,072) | +0,094 (+0,089) |
| 20 s | +0,076 (+0,075) | +0,096 (+0,093) |
| Gammel kode, 1 CPU-kjerne | 270 s: +0,074 | 330 s: +0,093 |
| Ny kode, 1 CPU-kjerne (1 frø) | 15 s: +0,040, 40 s: +0,059 | 30 s: +0,052, 50 s: +0,063 |

- Tiden gjelder tilstander og trening. Oppstart av Python og GPU kommer i tillegg: hele kommandoen tok 9,5 s (n=4, 5 s trening) og 12,4 s (n=8, 8 s trening).
- Pålitelighet: 20 av 20 nye frø lykkes ved n=4 (5 s) og 20 av 20 ved n=8 (10 s).
- Rettferdighet: SDDP kjørte på én CPU-tråd og PINN på GPU. Den nye PINN-koden på én CPU-kjerne slår også beste SDDP, men er bare testet med ett frø per budsjett.
- Loggtidene ble kontrollert ved å kjøre K=5 på nytt: 138 s mot 152 s for 200 iterasjoner. De sterkere kjøringene gikk tre samtidig, så tidene deres kan være noe for høye.

## 3. Hvor speedupen kommer fra

| Per GN-steg, N=4096 | Før (1 CPU-kjerne) | Nå (GPU) |
|---|---|---|
| Jacobi | 80 ms | 7 ms |
| Gram-matrise | 140 ms | 5 ms |
| Løser | 80 ms | 4 ms |
| Linjesøk | ikke målt alene | 8 ms |
| **Sum n=4 / n=8** | **290 / 350 ms** | **24 / 28 ms (ca. 12x)** |

- **Eksakt KKT-løser:** 1,1 ms mot 12 ms for 40 biseksjoner på GPU (11x).
- **Håndskrevet revers** for hele batchen: ingen autodiff og ingen kompilering.
- **Float32-løser** på diagonalskalert matrise: 4 ms mot 27 ms i float64, uten målt kvalitetstap.
- **Ferske tilstander i hvert steg:** 24 576 partikler følger nettets egen policy. Det gir færre steg og fjerner den separate simuleringen.
- **Numerisk kontroll** mot autodiff-verifisert kode for n=4, 8 og 16: residual 1e-14 og Jacobi 3e-13 i float64, 1e-5 og 3e-6 i float32. KKT mot biseksjon: 1e-15.
- Raske nett er også testet i den opprinnelige simulatoren, mot den gamle tuningen: +0,075 til +0,077 % (n=4, 5 s) og +0,098 til +0,104 % (n=8, 12 s).

## 4. n=16

| | Tid | Mot tunet SDDP |
|---|---|---|
| SDDP, 1000 iterasjoner | 2137 s | 0 |
| PINN | 8 s | +0,138 % |
| PINN | 30 s | +0,167 % |

Tre frø. Den opprinnelige simulatoren gir +0,174 til +0,179 % ved 30 s. **Forbehold:** SDDP har bare 1000 iterasjoner her. Ved n=8 ga 1000 til 3000 iterasjoner SDDP 0,042 prosentpoeng, så ledelsen er trolig overvurdert.

## Det som fortsatt kan angripes

1. De sterkere SDDP-kjøringene ble stoppet før 3000 iterasjoner (K=15 ved 2000, 104 steg ved 1500, n=8 med K=9 ved 2000), fordi PC-en skulle brukes. SDDP er ikke helt konvergert, og hver variant er kjørt med ett treningsfrø. Hoppene mellom sjekkpunkter tyder på støy på ca. 0,02 prosentpoeng.
2. Den sterkeste SDDP-en er valgt på kontrollfrøene. Det favoriserer SDDP, ikke PINN.
3. n=16 trenger 3000 SDDP-iterasjoner før tallet brukes i artikkelen.
4. Ledelsen er 0,07–0,10 %. Artikkelen bør legge vekt på tid til kvalitet og skalering, ikke på gevinsten alene.
5. Magasinene er syntetiske og ikke koblet i kaskade.

## Kilder

| Innhold | Fil |
|---|---|
| Samlet test | `resultater/pareto_n{4,8,16}.json`, `pareto4b.log`, `pareto8b.log`, `pareto16.log` |
| Tuning av hvert sjekkpunkt | `resultater/tun_sddp.json` |
| Glattet SDDP | `resultater/glatt_*.json` |
| K=15 ved 2000 iterasjoner | `resultater/kort_K15_2000.json` |
| Pålitelighet | `resultater/robust_n4_5s.json`, `robust_n8_10s.json` |
| Trente nett og tider | `resultater/pareto_pinn_n*.npz` (nett), `pareto_pinn_n*.np.json` (tid, steg) |
| Opprinnelig simulator | `resultater/rask4.log`, `rask8.log`, `rask16.log` |
| Ekvivalens og fart | `resultater/sjekk_gpu.log`, `kkt_fart.log`, `cpufart.log`, `totaltid.log` |
| Sterkere SDDP-kutt og logger | `results/sddpjl/`, `resultater/jl_*.log` |

Kode: `gngpu.py` (GN på GPU), `traingpu.py` (kaldstart), `sddpgpu.py` og `tun_alle.py` (SDDP), `pareto.py` (test).
Kaldstart: `CORES=80 python traingpu.py 4 0 5`
