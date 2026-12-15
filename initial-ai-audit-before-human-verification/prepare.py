"""Expand table snapshots and obtain missing SDSS images from the public archive."""
import gzip
import hashlib
from pathlib import Path
from urllib.request import urlopen
import shutil
import sys

images={}
for run,cam,field,prefix in [(5895,2,409,''),(5895,2,444,'p'),(6425,4,338,'pair338'),(3384,2,367,'test367'),(3384,2,371,'test371')]:
    for band in ('rg' if field==444 else 'rig'):
        key=prefix+(band+'.fit' if run==5895 else band.strip('r'))+'.gz'
        images[key]=f'https://das.sdss.org/imaging/{run}/40/corr/{cam}/fpC-{run:06d}-{band}{cam}-{field:04d}.fit.gz'
for line in Path('checksums.txt').read_text().splitlines():
    expected,name=line.split()
    path=Path(name)
    if name in images and '--images' not in sys.argv:
        continue
    if not path.exists():
        tmp=Path(name+'.part')
        source=urlopen(images[name],timeout=90) if name in images else gzip.open(name+'.gz')
        with source,tmp.open('wb') as dest:
            shutil.copyfileobj(source,dest)
        if hashlib.sha256(tmp.read_bytes()).hexdigest()!=expected:
            raise ValueError('Check changed input '+name)
        tmp.rename(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError('Check changed input '+name)
    print('Verified',name)
