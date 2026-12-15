"""Local background test for a preselected r/i/g path in field 409."""
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.stats import beta

def measure(image, xy):
    # Centroid positive flux in a fixed 11x11 window. Estimate sky in its rim.
    y,x=np.mgrid[-5:6,-5:6]
    rim=np.maximum(abs(x),abs(y))>=4
    center=np.rint(xy).astype(int)
    u,v=center.T
    cut=image[v[:,None,None]+y,u[:,None,None]+x].astype(float)
    cut-=np.median(cut[:,rim],axis=1)[:,None,None]
    noise=np.maximum(1,1.4826*np.median(abs(cut[:,rim]),axis=1))
    weight=np.maximum(cut,0)*(~rim)
    total=np.maximum(1,weight.sum((1,2)))
    delta=np.column_stack([(weight*a).sum((1,2))/total for a in (x,y)])
    return cut[:,~rim].max(axis=1)/noise,center+delta

if __name__=='__main__':
    frames=[fits.getdata(b+'.fit.gz',header=True) for b in 'rig']
    w=WCS(frames[0][1])
    start=[360-625.13/240,-2296.9/3600]
    p=w.all_world2pix([start],0)[0]
    rng=np.random.default_rng(58950409)
    pts=rng.uniform([30,30],[2017,1458],size=(101000,2))
    pts=pts[np.linalg.norm(pts-p,axis=1)>20][:100000]
    assert len(pts)==100000
    pts=np.vstack([p,pts])
    result=[]
    for block in np.array_split(pts,50):
        sky=w.all_pix2world(block,0)
        peaks,offsets=[],[]
        for (im,h),steps in zip(frames,[0,1,4]):
            predicted=sky+np.array([.3,.1])*steps/3600
            transform=WCS(h)
            pix=transform.all_world2pix(predicted,0)
            assert np.all((pix>=6)&(pix<[im.shape[1]-6,im.shape[0]-6]))
            peak,center=measure(im,pix)
            peaks.append(peak)
            offsets.append((transform.all_pix2world(center,0)-predicted)*3600)
        err=np.linalg.norm(offsets,axis=2)
        result.append(np.column_stack([np.min(peaks,axis=0),err.max(axis=0),
                         np.linalg.norm(offsets[2]-offsets[0],axis=1)]))
    a=np.vstack(result)
    print('target min_peak/noise max_position_error motion_error_arcsec',a[0])
    for threshold in [4,6,8]:
        for tol in [.3,.5]:
            bright=a[:,0]>=threshold
            near=bright & (a[:,1]<=tol)
            good=near & (a[:,2]<=tol)
            k=good[1:].sum()
            print(threshold,tol,'target',good[0],'controls bright/position/motion',
                  bright[1:].sum(),near[1:].sum(),k,'one-sided 95% area upper',
                  beta.ppf(.95,k+1,len(pts)-1-k))
