from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
import numpy as np, warnings
warnings.filterwarnings('ignore',module='astropy')
def fit(x,y):
 j,k=round(x),round(y); m=im[k-6:k+7,j-6:j+7].astype(float); Y,X=np.mgrid[-6:7,-6:7]; m-=np.median(m); noise=max(1,np.median(abs(m))*1.483)
 def res(p):
  u,v,h,s,b=p
  return (m-b-h*np.exp(-((X-u)**2+(Y-v)**2)/(2*s*s))).ravel()
 p=least_squares(res,[0,0,max(m[4:9,4:9].max(),1),1.6,0],bounds=([-4,-4,0,.7,-np.inf],[4,4,np.inf,3.5,np.inf])).x
 return np.array([j+p[0],k+p[1],p[2]/noise,p[3]])

# Positions are copied directly from the listed ITF measurements.
def show(file,coords):
 global im
 im,h=fits.getdata(file,header=True)
 points=WCS(h).all_world2pix(coords,0)
 p=fit(*points[0])
 print(file,h['TAIHMS'],'position',points.round(2).tolist(),'fit',p.round(3),
       'east/north residuals (arcsec)',((p[:2]-points)[:,::-1]*.396).round(3).tolist())

def measurements(path, key):
    with open(path) as source:
        rows = sorted((row for row in source if row[5:12].strip() == key),
                      key=lambda row: row[15:32])
    result = []
    for row in rows:
        h, m, s = map(float, row[32:44].split())
        d, dm, ds = map(float, row[45:56].split())
        result.append([(h + m/60 + s/3600)*15,
                       (d + dm/60 + ds/3600)*(-1 if row[44]=='-' else 1)])
    return result

sar = measurements('rows', 'Sar0425')
candidate = measurements('rows', '1026c0')
older = measurements('645rows', '2016-21')
assert (len(sar), len(candidate), len(older)) == (3, 2, 3)
for index, band in enumerate(['', 'i', 'g']):
    coords = [sar[index]]
    if index < len(candidate):
        ra, dec = candidate[index]
        coords.append([360-ra, dec])
    show(f'pair338{band}.gz', coords)
for field, sign in [(367, -1), (371, 1)]:
    for band, (ra, dec) in zip(['', 'i', 'g'], older):
        show(f'test{field}{band}.gz', [[sign*ra, dec]])
