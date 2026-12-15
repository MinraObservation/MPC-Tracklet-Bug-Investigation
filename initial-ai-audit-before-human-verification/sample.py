"""Frozen time-only field prediction and stratified draw. No target pixels read."""
from collections import defaultdict
import csv, hashlib, json
from pathlib import Path

def coords(row):
    h,m,s=map(float,row[32:44].split())
    d,n,v=map(float,row[45:56].split())
    return ((3600*h+60*m+s)/240, (d+n/60+v/3600)*(-1 if row[44]=='-' else 1))

def draw():
    obs=defaultdict(list)
    for row in open('rows'):
        if row[15:25] in ('2005 11 23','2006 10 02'):
            obs[row[5:11]].append(row)
    groups=defaultdict(list)
    for record in csv.DictReader(open('classifications.csv')):
        run=int(record['run_or_0'])
        key=record['id']
        sign=int(record['scan_vote'])
        if run not in (5895,6425) or not sign or key in ('0d0c40','0d0c11','1026c0'): continue
        a,b=sorted(obs[key],key=lambda l:l[15:32])
        dt=(float(b[25:32])-float(a[25:32]))*86400
        if abs(dt-71.7)>2: continue
        ra,dec=coords(a)
        if abs(dec+.734)<.10: cam=2
        elif abs(dec-.1025)<.10: cam=4
        else: continue
        anchor,t0=(409,18795.83) if run==5895 else (338,19163.48)
        # Estimate row readout from printed time plus half exposure on the TAI clock.
        delta=float(a[25:32])*86400+26.954-t0
        field=anchor+int(delta//35.825)
        if not 4 < delta%35.825 < 32 or abs(field-anchor)<3: continue
        rank=hashlib.sha256(('minra-20261215-'+key).encode()).hexdigest()
        groups[run,sign].append((rank,key,cam,field,a.strip(),b.strip()))
    result=[]
    for (run,sign),pool in sorted(groups.items()):
        for rank,key,cam,field,a,b in sorted(pool)[:3]:
            result.append(dict(run=run,sign=sign,pool=len(pool),id=key,cam=cam,field=field))
    return result

if __name__=='__main__':
    print(json.dumps(draw(),indent=2))
