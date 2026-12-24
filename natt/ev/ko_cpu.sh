export CORES=08 FP_FRI=1
python -u sddpjl_ev.py 3x1x3 90 > natt/ev/jl_vaar.log 2>&1
python -u ev_gap.py ev kutt/ev/V355_slutt.npz 20 2000 > natt/ev/gap_V355.log 2>&1
python -u ev_gap.py ev kutt/ev/V355_25.npz 20 2000 >> natt/ev/gap_V355.log 2>&1
powershell.exe -NoProfile -Command '$e=[Environment]::SetEnvironmentVariable("JULIA_NUM_THREADS","1");$p=Start-Process -FilePath "$env:LOCALAPPDATA\Programs\julia-1.13.3\bin\julia.exe" -ArgumentList "--project=../storage-floquet-perf/julia","sddpjl_ev.jl","natt/ev/modell_3x1x3.json","25,50,100,200,300,400,600","natt/ev/jl_kutt.json" -RedirectStandardOutput natt/ev/jl.log -RedirectStandardError natt/ev/jl_err.log -NoNewWindow -PassThru;$p.ProcessorAffinity=8;$p.WaitForExit()'
echo FERDIG
