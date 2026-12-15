"""Retrieve topocentric ICRF astrometry at Apache Point in UTC."""
from urllib.parse import urlencode
from urllib.request import urlopen
params=dict(COMMAND='140116;',CENTER='705',EPHEM_TYPE='OBSERVER',START_TIME='2005-11-23 05:12',STOP_TIME='2005-11-23 05:16',STEP_SIZE='1 m',QUANTITIES='1,3,9',ANG_FORMAT='DEG',EXTRA_PREC='YES',CSV_FORMAT='YES')
url='https://ssd.jpl.nasa.gov/api/horizons.api?format=text&'+urlencode({k:"'"+v+"'" for k,v in params.items()})
print(url,flush=True)
print(urlopen(url,timeout=45).read().decode())
