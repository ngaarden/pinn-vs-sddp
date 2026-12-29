> **Oppdatert 2026-12-22:** nyeste og gjeldende tall står i `NATT_RAPPORT.md`. Ledelsen på +0,139 / +0,154 % er erstattet: med fri forbitapping likt for alle og tunet SDDP er kaskadeledelsen 0,03–0,05 % med korreksjonslag, og SDDP ligger litt foran uten.

> **Oppdatert senere 2026-12-22:** tallene i del 2 brukte 12 år, som er for kort. Med 40 år og en bedre konvergert SDDP (`RASK_SDDP.md`) ligger PINN (85 s) +0,139 / +0,154 % foran; 60 s uten støtte ligger 0,168 % bak.
> **Åpent:** SDDP-modellen kan planlegge med frivillig forbitapping til neste magasin, men simulatoren tillater det ikke. Det kan svekke SDDP og må rettes før sluttest.

# Kaskade: vann fra et magasin renner inn i det neste (2026-12-22)

## 1. Enkel kaskade med eksakt fasit (`kask_fasit.py`)
Modellen i `storage-floquet/floquet/model.py`: ingen harde grenser, ingen fallhøyde. Feil målt mot Riccati-løsningen.

| n | frø | tid (GPU) | feil vannverdi | feil tapping | før (`storage-floquet`) |
|---|---|---|---|---|---|
| 4 | 0 | 10 s | 0,004 % | 0,007 % | 0,06 % (11–15 min), 165 % med et annet frø |
| 8 | 0 / 1 | 35 s | 0,012 / 0,008 % | 0,035 / 0,030 % | 428 % (8753 s), ikke løst |

n=8 feilet også her i første forsøk (624 % og 101 %). Det som løste det: verdien skaleres med n²/2, og støtten fra startregelen tas bort saktere.
n=4 er kjørt med ett frø, før skaleringen ble lagt inn.

## 2. Realistisk kaskade (`kaskade.py`, `julia/sddp_kask.jl`)
Harde grenser, turbingrenser, fallhøyde, flom videre til neste magasin. n=4 er ett vassdrag; n=8 er definert som to vassdrag, men er ikke kjørt.
- Vanndelingen ved fulle/tomme magasiner er sjekket mot scipy SLSQP (`kask_qp.py`): 95 % av 150 veggtilstander har avvik < 5e-5, største 0,015. 44 av tilstandene er utelatt fordi løseren der tapper forbi turbinen, noe simulatoren ikke tillater.
- Kuttene i SDDP er sjekket mot numerisk derivasjon: 3e-8.

Simulert på kontrollfrø 31 (1024 baner, 12 år), mot SDDP.jl K=5, 600 iterasjoner, 485 s på én CPU-tråd, beste av 8 faste korreksjoner:

| PINN (kaldstart, GPU) | frø 0 | frø 1 |
|---|---|---|
| 40 s, 10 % støtte | −0,221 % | −0,130 % |
| 60 s, ingen støtte | −0,087 % | ikke kjørt |
| **85 s, 3 % støtte** | **+0,105 %** | **+0,114 %** |

Standardfeil ca. 0,013 %. Beste enkle regel: −8,5 %.

## Forbehold
- SDDP er ikke ferdig konvergert (600 mot 3000 iterasjoner i hovedstudien) og ikke tunet skikkelig. +0,11 % er derfor ikke en endelig ledelse.
- To treningsfrø, bare n=4, 12 år simulert. Treningsoppsettet ble justert underveis mot frø 7 og SDDP-vannverdiene; frø 31 ble kjørt én gang til slutt.
- Tidene er GPU mot én CPU-tråd.
- Frø 99 og 101 er ikke brukt.
