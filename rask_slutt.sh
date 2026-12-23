# 40 aar som i hovedstudien. Tuning paa froe 7 (30 aar), dom paa kontrollfroe 31.
R=../storage-floquet-perf/results/sddpjl; export CORES=81 GEN=4 TY=30 P=1024 Y=40
python rask_tun.py 4 results/sddpjl/rask_n4_M48_s0_25.json $R/model_head_n4_K5_E8_long_it3000.json,tunedR_4.json nett/net_4_w28_s0G5s.npy,nett/net_4_w28_s1G5s.npy,nett/net_4_w28_s2G5s.npy,nett/net_4_w28_s0K.npy,nett/net_4_w28_s0L.npy 31
python rask_tun.py 8 results/sddpjl/rask_n8_M48_s0_25.json $R/model_head_n8_K5_E8_long_it3000.json,tunedR_8.json nett/net_8_w28_s0G12s.npy,nett/net_8_w28_s1G12s.npy,nett/net_8_w28_s2G12s.npy,nett/net_8_w28_s0K.npy,nett/net_8_w28_s0M.npy 31
P=1024 Y=40 KASK=1 python rask_dom.py 4 31 results/sddpjl/model_kask_n4_K5_W52_E8_it600.json results/sddpjl/rask_kask4_M16_s0_40.json results/sddpjl/rask_kask4_M48_s0_25.json
