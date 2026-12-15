"""Compare first observations by ID, site and UTC night against two SDSS run logs."""
from collections import Counter, defaultdict
import csv, math, re
from math import radians, degrees, cos, sin, asin, atan2

def signed(x):
    return (x+180)%360-180

def angle(s):
    a,b,c=map(float,s.split())
    return abs(a)+b/60+c/3600

def seconds(s):
    return angle(s.replace(':',' '))*3600

def verdict(x,y):
    return 'both' if x and y else 'published' if x else 'reflected' if y else 'neither'

stripe=defaultdict(list)
for tr in re.split('<tr[^>]*>',open('f6').read(),flags=re.I):
    cells=re.findall(r'<td[^>]*>(.*?)</td>',tr,re.I|re.S)
    d=[re.sub('<[^>]+>','',v).strip() for v in cells]
    if len(d)>=13 and d[0].isdigit() and all(x.count(':')==2 for x in d[11:13]):
        stripe[d[3]].append((d[0],float(d[7]),seconds(d[11]),seconds(d[12])))
runs=defaultdict(list)
for line in open('photoRunAll-dr17.par'):
    d=line.split()
    if d and d[0]=='PHOTORUNALL':
        runs[d[5]].append(d)

def nearby(ra,dec,t,d):
    # Rotate equatorial coordinates into the run's great-circle coordinates.
    node,inc=map(float,d[19:21])
    a,b,h=map(radians,(ra-node,dec,inc))
    x=cos(a)*cos(b)
    y=sin(a)*cos(b)*cos(h)+sin(b)*sin(h)
    z=-sin(a)*cos(b)*sin(h)+sin(b)*cos(h)
    mu=degrees(atan2(y,x))+node
    start=float(d[16])
    delta=signed(mu-start)
    expected=(t/86400+int(d[4])-float(d[15]))*360.985647
    length=(int(d[10])-int(d[9])+1)*.15
    return abs(degrees(asin(z)))<1.3 and -1<delta<length+1 and abs(delta-expected)<2.5

totals=Counter()
for v in csv.DictReader(open('classifications.csv')):
    y=v['date'][:4]
    totals[y,int(v['scan_vote']) or int(v['neighbor_vote'])]+=1
print('Original adjusted classifications by year',sorted(totals.items()))
out=csv.writer(open('comparison.csv','w',newline=''),lineterminator='\n')
out.writerow(['site','date','id','n','RA','Dec','test','published_runs','reflected_runs','outcome'])
stats=Counter()
for file in ['645rows','rows']:
    groups=defaultdict(list)
    for l in open(file):
        day=l[15:25].replace(' ','/')
        if file=='rows' and day[:4] in ('2005','2006') and re.fullmatch('[0-9a-f]{6} ',l[5:12]):continue
        groups[day,l[5:12].strip()].append(l)
    for (day,key),obs in groups.items():
        if len(obs)<2:continue
        l=min(obs,key=lambda s:s[15:32])
        site=l[77:80]
        ra=signed(15*angle(l[32:44]))
        dec=angle(l[45:56])*(-1 if l[44]=='-' else 1)
        t=float(l[25:32])*86400
        if abs(dec)<=1.3 and abs(ra)<66:
            test='Stripe82'
            valid=[(run,start+(t-u)*360.985647/86400) for run,start,u,w in stripe[day] if u-120<t<w+120]
            matches=[[run for run,z in valid if abs(signed(sign*ra-z))<.5] for sign in (1,-1)]
        elif day[:4] in ('2005','2006') and abs(dec)>1.3:
            test='other'
            matches=[[d[2]+'/'+d[6] for d in runs[day] if d[6]!='82' and nearby(sign*ra,dec,t,d)] for sign in (1,-1)]
        else:continue
        state=verdict(*matches)
        stats[site,day[:4],test,state]+=1
        out.writerow([site,day,key,len(obs),ra,dec,test,*[' '.join(x) for x in matches],state])
print('site year test result count')
for k,n in sorted(stats.items()):print(*k,n)
