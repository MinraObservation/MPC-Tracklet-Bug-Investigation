import json,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from astropy.io import fits
import time
def get(item):
    t,b=item
    run,cam,field=t['run'],t['cam'],t['field']
    name=f'fpC-{run:06d}-{b}{cam}-{field:04d}.fit.gz'
    url=f'https://das.sdss.org/imaging/{run}/40/corr/{cam}/{name}'
    path=Path(name)
    for attempt in range(3):
        try:
            data=path.read_bytes() if path.exists() else urlopen(url,timeout=40).read()
            if not data.startswith(b'\x1f\x8b'): raise ValueError('not gzip')
            path.write_bytes(data)
            h=fits.getheader(path)
            assert (h['RUN'],h['CAMCOL'],h['FILTER'])==(run,cam,b)
            return hashlib.sha256(data).hexdigest()+'  '+name
        except Exception as e:
            error=str(e)
            time.sleep(1)
    return 'FAILED '+name+' '+error
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(get,[(t,b) for t in json.load(open('draw.json')) for b in 'ri']):
            print(line,flush=True)
