import zipfile,re,json,numpy as np,datetime as dt
z=zipfile.ZipFile('../storage-floquet-perf/data/nve_tilsig_2026/zip/tekstfil_format_2026.zip');n=z.namelist()
print([m for m in n if 'orge' in m or 'orway' in m][:8]);q=[m for m in n if re.search(r'(?<!\d)(26\.26|26\.20|25\.24)\.',m)];print(q)
if q: print(z.read(q[0])[:700]);print(z.read(q[0])[-150:])
r=json.load(open('../storage-floquet-perf/data/prices_NO2_SE3.json'));print(len(r),r[0],r[-1])
