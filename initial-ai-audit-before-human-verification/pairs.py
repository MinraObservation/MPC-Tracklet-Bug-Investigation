"""Compare first positions across identifier groups, using the same date and site."""
import re, math
from collections import defaultdict
def pos(l):
    def deg(s):
        a,b,c=map(float,s.split())
        return a*3600+b*60+c
    return float(l[25:32])*86400,deg(l[32:44])*15,deg(l[45:56])*(-1 if l[44]=='-' else 1)
byday=defaultdict(lambda:defaultdict(list))
for l in open('rows'):
    if l[15:19] in ('2005','2006'):
        byday[l[15:25]][l[5:12].strip()].append(l)
def gap(x,y):
    return (x-y+648000)%1296000-648000
for day,groups in byday.items():
    ref={k:pos(min(v,key=lambda l:l[15:32])) for k,v in groups.items() if len(v)==2 and re.fullmatch('[0-9a-f]{6}',k)}
    for k,v in groups.items():
        if len(v)<2 or k in ref:continue
        t,x,y=pos(min(v,key=lambda l:l[15:32]))
        if abs(y)>4680: continue
        for sign in (1,-1):
            matches=sorted((math.hypot(gap(sign*a,x),b-y),p,u-t) for p,(u,a,b) in ref.items() if abs(u-t)<120)
            if matches and matches[0][0]<3:
                print(day,k,sign,matches[0])
                for line in v+groups[matches[0][1]]:print(line.rstrip())

day = byday['2006 10 02']
for first, second in zip(sorted(day['Sar0425'], key=pos), sorted(day['1026c0'], key=pos)):
    t, x, y = pos(first)
    u, a, b = pos(second)
    print("time difference (s), printed RA gap (deg), reflected separation (arcsec)",
          round(u-t, 3), round(abs(gap(a,x))/3600, 6),
          round(math.hypot(gap(-a,x)*math.cos(math.radians(y/3600)), b-y), 4))
