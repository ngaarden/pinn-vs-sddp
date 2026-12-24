"""Dom av de frosne v3-policyene mot en tunet SDDP. python v2/experiments/dom_mot_sddp.py kuttfil [froe,froe] [baner]"""
import os,sys,subprocess
f=sys.argv[1];fr=sys.argv[2] if len(sys.argv)>2 else '71,73';P=sys.argv[3] if len(sys.argv)>3 else '1024';C='v2/checkpoints/'
e=dict(os.environ,KORR='1',SDDP=f,VSFIL=f)
for s in fr.split(','): subprocess.run([sys.executable,'v2/experiments/evaluer.py',s,P,'v3','s1=nett/ev/t60_w28dir_s1.npy']+['W%d=%sv3_W%d_HW56.npy'%(i,C,i) for i in (1,2,3)]+['eW%d=%sv3_eW%d_HW56.npy'%(i,C,i) for i in (1,2,3)],env=e,check=True)
