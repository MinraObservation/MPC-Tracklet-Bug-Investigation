"""Direct first-position comparisons. No run table, timing adjustment or vote needed."""
import gzip, hashlib, re
from datetime import date
from collections import defaultdict, Counter
from pathlib import Path
from urllib.request import urlretrieve
from scipy.spatial import cKDTree
import numpy as np
from sample import coords

path=Path('ADR4.gz')
if not path.exists():
    urlretrieve('https://faculty.washington.edu/ivezic/sdssmoc/ADR4.dat.gz',path)
assert hashlib.sha256(path.read_bytes()).hexdigest()=='185f2abe173c0170535e2cae0440b1baf121807c9db86f61763a13c19afb6ca0'
groups=defaultdict(list)
for row in open('rows'):
    if re.fullmatch('[0-9a-f]{6} ',row[5:12]) and row[15:19] in ('2005','2006'):
        groups[row[5:11]].append(row)
itf=defaultdict(list)
for key,group in groups.items():
    if len(group)!=2: continue
    a,b=sorted(group,key=lambda x:x[15:32])
    day=(date(*map(int,a[15:25].split()))-date(1858,11,17)).days
    itf[day].append((key,*coords(a),float(a[25:32])*86400,
                     (float(b[25:32])-float(a[25:32]))*86400,int(a[15:19])))
catalog=defaultdict(list)
with gzip.open(path,'rt') as f:
    for n,line in enumerate(f,1):
        row=line.split()
        mjd,ra,dec=map(float,row[7:10])
        day=int(mjd)
        if day in itf:
            catalog[day].append((ra,dec,(mjd-day)*86400,row[0]))
        if row[0]=='sec1ac': print('ADR4 example',line[:340].strip())
print('ADR4 rows',n,'ITF pairs',sum(map(len,itf.values())))
shifted=0
counts=Counter()
diffs=defaultdict(list)
examples={'0d0c11','1026c0'}
for day,records in itf.items():
    if not catalog[day]:
        counts['no catalog day']+=len(records)
        continue
    arr=np.array([v[:3] for v in catalog[day]])
    # Near the equator, use signed RA and Dec with no cos(dec) correction.
    arr[:,0]=(arr[:,0]+180)%360-180
    arr[:,:2]*=3600
    tree=cKDTree(arr[:,:2])
    points=np.array([r[1:3] for r in records])*3600
    for s in (-1,1):
        controls=tree.query_ball_point(points*[s,1]+[0,30],1.)
        shifted+=sum(any(abs(arr[i,2]-record[3])<180 for i in ids) for record,ids in zip(records,controls))
    matches=[tree.query_ball_point(points*[s,1],1.) for s in (-1,1)]
    for record,left,right in zip(records,*matches):
        key,ra,dec,t,dt,year=record
        hits=[(sign,i) for sign,ids in zip((-1,1),(left,right)) for i in ids if abs(arr[i,2]-t)<180]
        if len(hits)!=1:
            counts['multiple' if hits else 'neither']+=1
            continue
        sign,i=hits[0]
        counts['reflected' if sign==-1 else 'printed']+=1
        if abs(dt-71.7)<2:
            diffs[year,sign].append(arr[i,2]-t)
        if key in examples: print(key,sign,catalog[day][i],round(arr[i,2]-t,3))
print(counts)
print('One-step pairs, year/sign, n, ADR4 minus ITF label seconds p05/50/95')
for k,v in sorted(diffs.items()): print(k,len(v),np.round(np.percentile(v,[5,50,95]),3))
print('30 arcsec north control, matching sign-ID combinations',shifted)
