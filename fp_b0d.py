"""Hvorfor er SDDP svakere med to faktorer? 3x3-gitter, uten fallhoeyde: variant paa kommandolinja"""
import fp_sddpcpu as SC,sys
from fp_eksport import lag
nm,sv,M,gen,mk,fri,nst=sys.argv[1],*map(int,sys.argv[2:8]);m=lag('par',2,(3,3));SC.lag(m,sv,M,log=20,lagre='kutt/fp0/diag_'+nm+'_%s.json',ved=(60,sv),maks=mk,gen=gen,friske=fri,nstopp=nst)
