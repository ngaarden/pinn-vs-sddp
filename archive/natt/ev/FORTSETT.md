Stoppet 24.12 ca. kl. 02.00 (brukeren trengte pause for natten). 101, 103 og 99 er uroert. Ingenting er committet siden bb85eca, ingen tag v1-frozen.
Ferdig og lagret: SDDP Sira-Kvina 13 200 s (kutt/ev/Y13200_slutt.npz), SDDP n=32 2687 s (kutt/evk/n32_5_lang_slutt.npz), samledom kontroll paa 71/73 for n=16 (3 og 4 faktorer), n=8 og n=4 (natt/ev/slutt_kontroll_a.log).
Fortsett:
1. bash natt/ev/ko_rest_cpu.sh  og  bash natt/ev/ko_rest_gpu.sh samtidig (fire CPU-kjerner + en GPU-prosess). GPU-koeen hopper over Sira-Kvina-tuningen hvis natt/ev/par_Y13200.json finnes.
2. laast_sluttest.py kontroll for Sira-Kvina, n=16 1 faktor og n=32. cpu1-nettene doemmes for seg med BRUKPAR=_Y13200 KUNSIM=1.
3. Skriv PUBLISERING_KLAR.md om til en samlerapport. Deretter commit, tag v1-frozen og laast test EN gang, bare hvis alt er rent.
4. Lean (../FloquetLean, ikke roert): lest, og alle aatte filer kompilert 24.12 kl. 14.02 (kopi, bare standardaksiomer).
Bremser: natt/brems.txt 0.5 og natt/cpu_brems.txt 0.7. Maks fire kjerner SDDP + 1-2 andre: full last paa alle har krasjet PC-en.
NB: Sira-Kvina-tuningen mot 13 200 s ble avbrutt 24.12 kl. 02.17 etter ca. 47 min paa Y13200 (par_Y13200.json finnes IKKE). ko_rest_gpu.sh kjoerer den paa nytt fra start; W6600 ble ferdig: tunet 19.9912 paa froe 7 (logg: domH_Y13200_avbrutt.log).
