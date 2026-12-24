#!/bin/bash
# En GPU-prosess om gangen: venter paa laasen og slipper den naar kommandoen er ferdig. Bruk: bash v2/experiments/gpu.sh python -u skript.py ...
L=v2/logs/.gpulaas; export CORES=${CORES:-0F} PYTHONIOENCODING=utf-8
while ! mkdir $L 2>/dev/null; do sleep 1; done
trap 'rmdir $L' EXIT
"$@"
