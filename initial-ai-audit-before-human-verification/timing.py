"""Predict mid-exposure assuming the header time is the first row readout."""
from astropy.io import fits
from astropy.time import Time, TimeDelta
from datetime import datetime
from collections import defaultdict

def timing(h, y, line):
    midnight=Time(datetime.strptime(line[15:25],'%Y %m %d'),scale='utc')
    stamp=float(line[25:32])*86400
    first=Time(h['TAI']/86400,format='mjd',scale='tai')
    mid=first+TimeDelta((y*h['C_OBS']*1e-6-float(h['EXPTIME'])/2),format='sec')
    utc=(mid-midnight).sec
    tai=(mid.tai.mjd-midnight.utc.mjd)*86400
    return first.utc.iso,mid.utc.iso,stamp,stamp-utc,stamp-tai

if __name__=='__main__':
    obs=defaultdict(list)
    for line in open('rows'):
        obs[line[5:12].strip()].append(line)
    print('id file row firstUTC midUTC record_seconds record-minus-midUTC record-minus-midTAI_label')
    # Fitted rows in pixels.log and frame_checks.log. Field 444 uses the
    # predicted initial position from pixels.log, not a detection.
    for key,frames in [('0d0c11',[('r.fit.gz',926.5297),('i.fit.gz',930.3487)]),
                       ('0d0c11',[('pr.fit.gz',648.74)]),
                       ('Sar0425',[('pair338.gz',656.184),('pair338i.gz',658.035),('pair338g.gz',661.141)]),
                       ('1026c0',[('pair338.gz',656.184),('pair338i.gz',658.035)])]:
        for line,(file,y) in zip(sorted(obs[key],key=lambda l:l[15:32]),frames):
            first,mid,t,u,a=timing(fits.getheader(file),y,line)
            print(key,file,y,first,mid,round(t,3),round(u,3),round(a,3))
