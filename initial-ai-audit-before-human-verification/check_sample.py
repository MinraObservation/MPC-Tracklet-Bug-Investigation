"""Score both RA signs at the same timestamps. Never substitute missing frames."""
import json
from collections import defaultdict
from astropy.io import fits
from astropy.wcs import WCS
import numpy as np
from sample import coords,draw
from timing import timing
from controls import measure

targets=json.load(open('draw.json'))
assert targets==draw()
obs=defaultdict(list)
keys={t['id'] for t in targets}
for line in open('rows'):
    if line[5:11] in keys: obs[line[5:11]].append(line)
print('id run vote test band row peak/noise east_err north_err record-UTC record-TAI')
for t in targets:
    key=t['id']
    for b,line in zip('ri',sorted(obs[key],key=lambda l:l[15:32])):
        file="fpC-{run:06d}-".format(**t)+b+"{cam}-{field:04d}.fit.gz".format(**t)
        im,h=fits.getdata(file,header=True)
        trans=WCS(h)
        ra,dec=coords(line)
        for sign in [-1,1]:
            sky=[[(ra*sign)%360,dec]]
            pix=trans.all_world2pix(sky,0)
            label=[key,t['run'],t['sign'],sign,b]
            if not np.all((pix>=6)&(pix<[im.shape[1]-6,im.shape[0]-6])):
                print(*label,'outside')
                continue
            peak,center=measure(im,pix)
            error=(trans.all_pix2world(center,0)-sky)[0]*3600
            _,_,_,utc,tai=timing(h,pix[0,1],line)
            print(*label,*np.round([pix[0,1],peak[0],*error,utc,tai],3))
