"""Bygger C++-kjernene hvis de mangler (de ligger ikke i git). Krever g++ i PATH (MSYS2 ucrt64). python bygg.py bygger alle som mangler."""
import subprocess
from pathlib import Path
HER=Path(__file__).resolve().parent
KILDE={'sddpkjerne2.dll':'sddpkjerne.cpp','fp_sddpkjerne.dll':'fp_sddpkjerne.cpp','ekte_sddpkjerne.dll':'ekte_sddpkjerne.cpp','ev_sddpkjerne.dll':'ev_sddpkjerne.cpp'}
(HER/'ptx').mkdir(exist_ok=True)
def dll(navn):
    f=HER/navn
    if not f.exists(): subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-w','-shared','-static','-o',str(f),str(HER/KILDE[navn])],check=True)
    return str(f)
if __name__=='__main__':
    for k in KILDE: print(dll(k))
