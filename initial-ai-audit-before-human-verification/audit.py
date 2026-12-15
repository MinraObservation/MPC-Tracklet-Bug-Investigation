import numpy as np, re,collections,csv
runs=collections.defaultdict(list)
def sec(x):return sum(int(a)*b for a,b in zip(x.split(':'),(3600,60,1)))
for tr in re.split('<tr[^>]*>',open('f6').read(),flags=re.I):
 d=[re.sub('<[^>]+>','',v).strip() for v in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.I|re.S)]
 if len(d)>=13 and d[0].isdigit() and d[3][:4] in ('2005','2006'):
  runs[d[3].replace('/',' ')].append((int(d[0]),float(d[7]),float(d[8]),sec(d[11]),sec(d[12])))
obs=collections.defaultdict(list)
for l in open('rows'):
 if re.fullmatch('[0-9a-f]{6}',l[5:11]) and l[11]==' ' and l[15:19] in ('2005','2006'):obs[l[5:11]].append(l)
print(len(obs),collections.Counter(map(len,obs.values())),len(runs))
def ra(l):return 15*secfloat(l[32:44])/3600
def secfloat(s):return sum(float(x)*a for x,a in zip(s.split(),[3600,60,1]))
data=[]
for k,v in obs.items():
 if len(v)!=2:continue
 a,b=sorted(v,key=lambda l:l[15:32]); t=float(a[25:32])*86400; r=ra(a); t2=float(b[25:32])*86400
 opts=[(i,x+(t-u)*360.985647/86400) for i,x,y,u,w in runs[a[15:25]] if u-120<t<w+120]
 i,z=min(opts,key=lambda p:abs(abs(p[1])-r),default=(0,999))
 data.append((k,a[15:25],i,t,r,z,ra(b)-r,t2-t))
print('no scan',collections.Counter(d[1] for d in data if not d[2]).most_common(10))
k,date,i,t,r,z,dr,dt=zip(*data); i,t,r,z,dr,dt=map(np.array,(i,t,r,z,dr,dt))
print('quantiles',np.percentile(r-abs(z),[0,1,5,25,50,75,95,99,100]))
for tol in [.25,.5,1,2]:
 m=abs(r+z)<tol;o=abs(r-z)<tol
 print(tol,sum(m&~o),sum(o&~m),sum(m&o),sum(~(o|m)),len(set(i[m&~o])&set(i[o&~m])))
for name in ['0658c1','0d0c11','0d9291']:print(data[k.index(name)])
# each tracklet independently compared to scan, without choosing run by RA
modes=[]
for key,day,run,tt,r0,*_ in data:
 zz=[x+(tt-u)*360.985647/86400 for _,x,y,u,w in runs[day] if u-120<tt<w+120]
 modes.append(zz[0] if len(zz)==1 else np.nan)
z=np.array(modes)
print('unique runs',np.isfinite(z).sum(),np.nanmax(abs(abs(z)-r)))
for tol in [.25,.5,1]:
 m=abs(r+z)<tol;o=abs(r-z)<tol
 print('unique',tol,sum(m&~o),sum(o&~m),sum(m&o),sum(~(o|m)),len(set(i[m&~o])&set(i[o&~m])))
# off-time control
print('offset control',sum(abs(abs(z+5)-r)<.25))
# Use nearby observations excluding test ID and its entire half of the dataset.
# Clustering of RA-time vs -RA-time using robust median from the smooth branch
q=t*360.985647/86400
ids=np.array([int(x,16) for x in k])
phase=np.full(len(t),np.nan)
days=np.array(date)
for day in sorted(set(date)):
 idx=np.where(days==day)[0]
 for parity in (0,1):
  train=idx[ids[idx]%2==parity]; test=idx[ids[idx]%2!=parity]
  train=train[np.argsort(t[train])]
  if len(train)<12:continue
  ix=np.clip(np.searchsorted(t[train],t[test])-6,0,len(train)-12)
  near=train[ix[:,None]+np.arange(12)]
  offsets=np.stack([r[near]-q[near],-r[near]-q[near]])
  cen=np.median(offsets,axis=2)
  vote=(abs(offsets-cen[:,:,None])<.045).sum(axis=2)
  choice=vote.argmax(axis=0); keep=(vote.max(axis=0)>=9)&(vote.min(axis=0)<=3)&(abs(t[near]-t[test,None]).max(axis=1)<1200)
  phase[test[keep]]=cen[choice,np.arange(len(test))][keep]+q[test[keep]]
for eps in [.025,.05,.1,.2]:
 m=abs(phase+r)<eps;o=abs(phase-r)<eps
 print('held-out',eps,sum(m&~o),sum(o&~m),sum(m&o),sum(~(o|m)),sum((m&~o&(z>.25))|(o&~m&(z<-.25))),sum((m^o)&(abs(z)>.25)))
print('no prediction',sum(np.isnan(phase)))
print('residuals',collections.Counter(np.round((abs(phase)-r)[np.isfinite(phase)],2).tolist()).most_common(14))
print('large residuals',collections.Counter(i[(abs(abs(phase)-r)>.05)]).most_common(12))
for delay in np.unique(np.rint(dt/71.7)):
 b=np.rint(dt/71.7)==delay
 print('intervals',delay,sum(b),sum(b&(abs(abs(phase)-r)>.25)),np.nanpercentile((z-np.sign(z)*r)[b],[5,50,95]) if b.any() else '')
# Exploratory filter step correction derived after examining the residuals
step=360.985647/86400
tc=t-71.65*(np.rint(dt/71.7)==3)
zc=z+(tc-t)*step+.12
print('scan after correction',np.nanpercentile(abs(abs(zc)-r),[50,95,99,100]))
q=tc*360.985647/86400
ids=np.array([int(x,16) for x in k])
phase=np.full(len(t),np.nan)
days=np.array(date)
for day in sorted(set(date)):
 idx=np.where(days==day)[0]
 for parity in (0,1):
  train=idx[ids[idx]%2==parity]; test=idx[ids[idx]%2!=parity]
  train=train[np.argsort(t[train])]
  if len(train)<8:continue
  ix=np.clip(np.searchsorted(t[train],t[test])-4,0,len(train)-8)
  near=train[ix[:,None]+np.arange(8)]
  offsets=np.stack([r[near]-q[near],-r[near]-q[near]])
  cen=np.median(offsets,axis=2)
  vote=(abs(offsets-cen[:,:,None])<.045).sum(axis=2)
  choice=vote.argmax(axis=0); keep=(vote.max(axis=0)>=6)&(vote.min(axis=0)<=2)&(abs(t[near]-t[test,None]).max(axis=1)<800)
  phase[test[keep]]=cen[choice,np.arange(len(test))][keep]+q[test[keep]]
for tol in [.025,.05,.1]:
 def flag(p):
  return ((abs(p-r)<tol).astype(int)-(abs(p+r)<tol).astype(int))
 s=flag(zc);h=flag(phase)
 result=np.where(s!=0,s,h)
 print('step correction',tol,'scan',sum(s==-1),sum(s==1),'neighbors',sum(h==-1),sum(h==1),'conflicts',sum(s*h<0),'total',sum(result==-1),sum(result==1),sum(result==0))
 if tol==.05:
  result05=result.copy()
  with open('classifications.csv','w') as f:
   w=csv.writer(f);w.writerow(['id','date','run_or_0','ra_deg','scan_signed_deg','neighbor_signed_deg','scan_vote','neighbor_vote'])
   w.writerows(zip(k,date,i,r,zc,phase,s,h))
import matplotlib.pyplot as plt
a=i==5895
fig,ax=plt.subplots(figsize=(10,5))
u=tc[a]/3600
ax.plot(sorted(u),zc[a][np.argsort(u)],color='#186695',label='Signed scan estimate',lw=2)
ax.scatter(u,r[a],s=9,c='#c34b17',label='MPC first positions',alpha=.65)
ax.axhline(0,c='grey',lw=.8)
ax.set(xlabel='Approximate scan hour (UT, adjusted for filter timing)',ylabel='Right ascension relative to 0h (degrees)',title='SDSS run 5895   /   23 November 2005')
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig('scan.png',dpi=160)
print('run 5895',sum(a),sum(a&(zc<-.05)),sum(a&(zc>.05)))
print("fraction",sum(result05==-1)/len(k),sum(result05==-1)/sum(result05!=0),(sum(result05==-1)+sum(result05==0))/len(k))
