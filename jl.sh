#!/bin/bash
# ./jl.sh modell iterasjonsblokker dybde merke   (en Julia-traad, BelowNormal)
cd "$(dirname "$0")"; J=/c/Users/garde/AppData/Local/Programs/julia-1.13.3/bin/julia.exe
JULIA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$J" --project=julia --gcthreads=1 julia/sddp_jl.jl $1 --iters $2 --depth $3 --suffix "$4" > resultater/jl_$1$4.log 2>&1
