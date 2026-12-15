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

import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,2,figsize=(8,7))
for n,(pref,field) in enumerate([('',409),('p',444)]):
 cat=np.genfromtxt('pg' if n else 'f5',delimiter='\t',skip_header=41)
 cat=cat[np.isfinite(cat).all(axis=1)&(cat[:,4]<19)&(cat[:,4]>14)]
 sky=cat[:,:2]-10.1*cat[:,2:4]/3600000
 for j,band in enumerate('rg' if n else 'rgi'):
  im,h=fits.getdata(pref+band+'.fit.gz',header=True); w=WCS(h)
  x,y=w.all_world2pix(sky,0).T; pos=np.c_[x,y]; pos=pos[(x>8)&(x<2040)&(y>8)&(y<1481)]
  found=np.array([fit(*p) for p in pos]); ok=(found[:,2]>7)&(np.linalg.norm(found[:,:2]-pos,axis=1)<3)
  def A(p):return np.c_[p,np.ones(len(p))]
  test=ok & (np.arange(len(ok))%2==0)
  ok &= ~test
  for _ in range(4):
   coef=np.linalg.lstsq(A(pos[ok]),found[ok,:2],rcond=None)[0]
   err=np.linalg.norm(A(pos)@coef-found[:,:2],axis=1)
   ok &= err<.8

  print(field,band,h['TAIHMS'],sum(ok),sum(test),np.median(err[test]),np.median(err[test])*.396)
  for key in ['0d0c11','0d0c12','0d0c13','0d0c17','0d0c18']:
   l=next(l for l in open('rows') if l[5:11]==key)
   def deg(s):return sum(float(x)*a for x,a in zip(s.split(),[3600,60,1]))/3600
   a=deg(l[32:44])*15;dec=-deg(l[45:56])
   xy=(A(w.all_world2pix([[a if n else 360-a,dec]],0))@coef)[0]
   if min(xy)<18 or xy[0]>2029 or xy[1]>1470:continue
   obj=fit(*xy)
   print(key,xy.round(2),obj.round(2),((obj[:2]-xy)[::-1]*.396).round(3))
   if key=='0d0c11':
    # row readout difference relative to the first r detection
    if not n and band=='r':
     reference_time=h['TAI']+xy[1]*.0263
     pair=sorted([row for row in open('rows') if row[5:11]==key],key=lambda row:row[15:32])
     first,last=pair
     interval=(float(last[25:32])-float(first[25:32]))*86400
     east=54000*(deg(last[32:44])-deg(first[32:44]))
     north=-3600*(deg(last[45:56])-deg(first[45:56]))
    elapsed=h['TAI']+xy[1]*.0263-reference_time
    shift=np.array([east if n else -east,north])*elapsed/interval
    projected=xy+shift[::-1]/.396
    print('elapsed, prediction, fit',elapsed,shift,fit(*projected))
    if band=='i':continue
    x,y=xy;u,v=round(x),round(y);m=im[v-26:v+27,u-26:u+27].astype(float);m-=np.median(m)
    a1=ax[n,j];a1.imshow(m.T/(1.483*np.median(abs(m))),origin='lower',cmap='gray',vmin=-2,vmax=10,extent=np.array([v-y-26.5,v-y+26.5,u-x-26.5,u-x+26.5])*.396)
    a1.add_patch(plt.Circle((0,0),.85,fill=False,color='#f8b844',linewidth=1.3))
    if elapsed>1:a1.add_patch(plt.Circle(shift,1.1,fill=False,color='#55d4fc',linewidth=1.5))
    a1.set_title(f"Field {field}   /   {band}   /   {h['TAIHMS']} TAI",fontsize=10)
    if not j:a1.set_ylabel('North (arcsec)')
    if n:a1.set_xlabel('East (arcsec)')
fig.suptitle('0d0c11   |   SDSS run 5895, camera column 2',fontsize=15)
fig.tight_layout(rect=[0,.10,1,1])
fig.text(.5,.02,'Gold shows the initial position. Blue follows the corresponding motion. Times refer to row 1.',ha='center',fontsize=9)
fig.text(.5,.055,'Top   Reflected position      /      Bottom   Published position, about 21 minutes later',ha='center')
fig.savefig('fields.png',dpi=150)
