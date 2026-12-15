"""Compare MPC ADES for 140116 with the archived 705 pair and JPL prediction."""
import json, math, sys
from pathlib import Path
from subprocess import run
import xml.etree.ElementTree as ET
from astropy.time import Time
from astropy.io import fits
from sample import coords
from timing import timing

def fetch(desig):
    payload=json.dumps(dict(desigs=[desig],output_format=['XML'])).encode()
    # curl supports a JSON body on GET as required by this endpoint.
    raw=run(['curl','-fsS','--max-time','90','-X','GET','-H','Content-Type: application/json',
             '-d',payload.decode(),'https://data.minorplanetcenter.net/api/get-obs'],
            check=True,capture_output=True).stdout
    return json.loads(raw)

if '--fetch' in sys.argv:
    root=ET.fromstring(fetch('140116')[0]['XML'])
    fields='permID obsID trkID stn obsTime ra dec mag band ref'.split()
    records=[{k:e.findtext(k) for k in fields} for e in root.iter('optical')
             if e.findtext('stn')=='645' and e.findtext('obsTime').startswith('2005-11-23')]
    print(json.dumps(records,indent=2))
    sys.exit()
a,b=sorted([row for row in open('rows') if row[5:11]=='0d0c11'],key=lambda l:l[15:32])
ra,dec=coords(a)
def gap(x,y):
    return math.hypot((x-(360-ra))*3600*math.cos(math.radians(dec)),(y-dec)*3600)
first,second=sorted(json.load(open('mpc645.json')),key=lambda r:r['obsTime'])
_,mid,t,_,_=timing(fits.getheader('r.fit.gz'),926.5297,a)
stamp=Time(first['obsTime'])
print('645 first minus modeled UTC midpoint seconds',round((stamp-Time(mid)).sec,4))
print('705 first minus 645 first seconds',round(t-(stamp-Time('2005-11-23')).sec,4))
print('645 first to reflected 705 first arcsec',round(gap(float(first['ra']),float(first['dec'])),4))
print('645 interval seconds',round((Time(second['obsTime'])-stamp).sec,4))
print('705 interval seconds',round((float(b[25:32])-float(a[25:32]))*86400,4))
lines=Path('horizons.log').read_text().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()
assert '05:12' in lines[0] and '05:13' in lines[1]
frac=(stamp-Time('2005-11-23T05:12:00')).sec/60
def interp(i):
    return sum(w*float(l.split(',')[i]) for w,l in zip([1-frac,frac],lines[:2]))
print('Horizons at first 645 UTC, ICRF deg, east/north arcsec per hour',
      [round(interp(i),9) for i in (3,4,5,6)])
print('Horizons to reflected 705 first arcsec',round(gap(interp(3),interp(4)),4))
