import sys,os,json,math
F0=-3.5023
T=[(17,0.15,(21,1.24,(12,1.83,-0.08,0.02),(19,-0.02,-0.02,0.25)),(4,0.9,(24,0.33,0.08,1.03),-0.03)),
(15,-0.05,(20,6.65,(12,1.81,-0.08,0.05),(23,5.49,0.21,-0.01)),(5,-0.28,-0.03,(18,-2.12,0.05,0.65))),
(10,-0.16,(1,5.58,(12,1.83,-0.08,0.04),(24,0.48,-0.04,0.2)),(5,-0.3,-0.04,(14,0.69,-0.03,0.38))),
(10,-0.16,(22,0.5,(28,0.97,-0.08,0.04),(20,5.74,-0.03,0.19)),(5,-0.3,-0.04,(14,0.69,-0.03,0.27))),
(10,-0.16,(1,5.58,(12,1.83,-0.08,0.03),(24,0.48,-0.03,0.18)),(12,0.73,(2,1.52,-0.05,0.05),(19,-0.01,-0.03,0.24))),
(10,-0.16,(21,1.31,(26,0.02,-0.09,-0.03),(13,0.46,0.17,-0.03)),(6,0.52,-0.03,(14,0.7,-0.04,0.18))),
(15,-0.05,(20,6.65,(12,1.81,-0.07,0.04),(2,6.32,0.15,-0.03)),(3,0.5,0.18,(26,0.02,-0.04,0.08))),
(10,-0.16,(22,0.5,(16,2.36,-0.08,-0.0),(13,0.52,0.17,-0.02)),(24,0.45,(14,0.84,-0.07,0.07),(3,0.65,0.17,0.0))),
(9,-1.44,(8,0.11,(24,0.45,-0.02,0.15),(16,2.36,-0.08,-0.01)),(5,-0.3,-0.06,(27,6.85,0.14,-0.02))),
(11,-2.55,(26,0.14,(3,0.18,-0.02,-0.09),(27,4.45,-0.07,0.06)),(5,-0.43,-0.08,(24,0.45,-0.0,0.14))),
(11,-2.55,(26,0.14,(3,0.18,-0.02,-0.09),(7,0.21,0.05,-0.07)),(5,-0.43,-0.07,(26,-0.17,-0.06,0.1))),
(15,0.36,(12,1.19,(27,6.21,-0.08,-0.01),(26,0.14,-0.03,0.09)),(3,0.5,0.13,0.02)),
(11,-2.55,(26,0.14,(3,0.18,-0.02,-0.09),(25,2.8,0.07,-0.06)),(5,-0.43,-0.07,(26,-0.17,-0.06,0.09))),
(11,-2.55,(26,0.14,(3,0.18,-0.02,-0.09),(27,4.45,-0.06,0.05)),(5,-0.43,-0.07,(24,0.45,-0.01,0.09))),
(15,0.36,(8,0.11,(24,0.45,-0.02,0.13),(9,-1.76,-0.07,0.0)),(3,0.5,0.11,0.01)),
(26,0.0,(23,6.57,(0,0.55,-0.09,0.02),(26,-0.17,-0.04,0.07)),(25,4.1,(29,0.7,0.02,0.12),-0.07))]
W=[1/math.log2(i+1) for i in range(1,11)]
C=[0]
for w in W:C.append(C[-1]+w)
def cl(x,a,b):return a if x<a else b if x>b else x
def mn(a):return sum(a)/len(a) if a else 0
def md(a):
 if not a:return 0
 s=sorted(a);m=len(s);return s[m//2] if m%2 else (s[m//2-1]+s[m//2])/2
def sl(xs,ys):
 n=len(xs)
 if n<2:return 0
 mx=mn(xs);my=mn(ys);d=sum((x-mx)**2 for x in xs)
 return sum((x-mx)*(y-my) for x,y in zip(xs,ys))/d if d>0 else 0
def pj(lv,r0,dr,H):
 c=lv;t=0
 for i in range(30):
  c*=math.exp(cl(dr+(r0-dr)*(0.5**(i/H)),-0.2,0.45));t+=c
 return t
def pc(a):
 n=len(a);o=sorted(range(n),key=lambda i:a[i]);r=[0]*n;i=0
 while i<n:
  j=i
  while j+1<n and a[o[j+1]]==a[o[i]]:j+=1
  v=(i+0.5*(j-i+1))/n
  for k in range(i,j+1):r[o[k]]=v
  i=j+1
 return r
def pb(a):
 f=[1]
 for p in a:
  g=[0]*(len(f)+1)
  for i,v in enumerate(f):g[i]+=v*(1-p);g[i+1]+=v*p
  f=g
 return f
def ck(a):
 n=len(a);m=min(n,15);tp=a[:m];tl=pb(a[m:]);km=min(10,n)
 cc=[[0]*(km+1) for _ in range(m)]
 for s in range(m):
  for k in range(1,km+1):cc[s][k]=sum(q/C[max(k,min(1+s+t,10))] for t,q in enumerate(tl))
 ex=[pb([tp[j] for j in range(m) if j!=i]) for i in range(km)]
 es=[pb(tp)[0]*tl[0]]
 for k in range(1,km+1):
  e=0
  for i in range(k):e+=W[i]*a[i]*sum(q*cc[h][k] for h,q in enumerate(ex[i]))
  es.append(e)
 mx=max(es);return max(k for k,e in enumerate(es) if e>=mx-0.001)
def sg(x):return 1/(1+math.exp(-cl(x,-30,30)))
def ev(t,x):
 while isinstance(t,tuple):t=t[2] if x[t[0]]<=t[1] else t[3]
 return t
def ws(d,k):
 hi=len(d)-3*k
 return sum(d[max(0,hi-3):hi]) if hi>0 else 0
def solve(s):
 try:
  gs=s["games"]
  if not isinstance(gs,list):raise ValueError
  seen=set();U=[]
  for g in gs:
   if not isinstance(g,dict) or not isinstance(g["id"],str):raise ValueError
   if g["id"] in seen:continue
   seen.add(g["id"]);U.append(g)
  ds=[]
  for g in U:
   if float(g["visits"])>=25000:
    d=[float(z) for z in g["daily_visits"]]
    if len(d)>=2:ds.append(sl(list(range(len(d))),[math.log1p(z) for z in d]))
  dr=md(ds) if ds else 0
  B=[]
  for g in U:
   v=float(g["visits"])
   if v>=25000:continue
   d=[float(z) for z in g["daily_visits"]];n=len(d)
   fv=float(g["favorites"])/max(1,v);se=float(g["avg_session_min"]);ag=float(g["days_since_release"])
   ax=[i for i,z in enumerate(d) if z>0];ay=[math.log(d[i]) for i in ax];na=len(ax)
   ts=md([(ay[b]-ay[a])/(ax[b]-ax[a]) for a in range(na) for b in range(a+1,na)]) if na>=2 else 0
   s1=sl(list(range(n)),[math.log1p(z) for z in d]) if n>=2 else 0
   m3=mn(d[-3:]);lv=max(md(d[-5:]),0.4*m3);nd=max(1,100000-v);sm=sum(d)
   r3=math.log((ws(d,0)+3)/(ws(d,1)+3))
   jm=math.log((m3+1)/max(1,md(d[:-3]) if n>3 else md(d) if n else 0))
   t2=sum(sorted(d)[-2:])/sm if sm>0 else 0
   mj=max([math.log(d[i]/d[i-1]) for i in range(1,n) if d[i]>0 and d[i-1]>0],default=0)
   pk=max(range(n),key=lambda i:d[i]) if n else 0
   pp=min(0,math.log((d[-1]+1)/(d[pk]+1))) if n else 0
   pr=[(d[i-1],d[i]) for i in range(1,n) if d[i]>0 and d[i-1]>0]
   ic=sum(1 for a,b in pr if b>a)/len(pr) if pr else 0
   av=[d[i] for i in ax];ma=mn(av)
   cv=math.sqrt(mn([(z-ma)**2 for z in av]))/ma if av and ma>0 else 0
   nz=na/n if n else 0
   rt=cl(ts,-0.05,0.35)
   p5=math.log((pj(lv,rt,dr,5)+1)/nd);p30=math.log((pj(lv,rt,dr,30)+1)/nd)
   fc=math.log((m3*30+30)/nd)
   w=na/(na+4);th=ts*w+0.03*(1-w);rh=cl(th,-0.05,0.35)
   p12=math.log((pj(lv,rh,dr,12)+1)/nd)
   hl=4+14*cl((fv*10+math.log1p(se)/2)/2,0,1)
   pst=math.log((pj(lv,rt,dr,hl)+1)/nd)
   sab=fv*10*math.log1p(se)
   p60=math.log((pj(lv,rh,dr,10000)+1)/nd)
   pl=math.log((pj(lv,cl(th-0.35/math.sqrt(max(1,na)),-0.05,0.35),dr,12)+1)/nd)
   B.append([g["id"],ts,p12,fv,se,m3,s1,r3,jm,t2,mj,pp,ic,cv,nz,p5,p30,fc,pst,sab,p60,pl,lv,ag,ma])
  if not B:return []
  pf=pc([b[3] for b in B]);ps=pc([b[4] for b in B]);pt=pc([b[1] for b in B]);pm=pc([b[5] for b in B])
  rows=[]
  for i,b in enumerate(B):
   sz=pf[i]+ps[i];yg=1 if b[23]<=4 else 0;lm=math.log1p(b[5])
   rows.append([b[6],b[7],b[8],b[9],b[10],b[11],b[12],b[13],b[14],b[15],b[16],b[17],sz,pt[i],pm[i],b[18],b[19],b[20],b[21],yg*dr*10,yg*(lm+sz),yg*sz,1 if b[23]==1 else 0,math.log1p(b[22]),b[3]*10,math.log1p(b[23]),dr*10,math.log1p(b[24]),pf[i],ps[i]])
  if len(B)<8:
   o=sorted(range(len(B)),key=lambda i:(-B[i][2],B[i][0]));pr=[sg(B[i][2]) for i in o];ids=[B[i][0] for i in o]
  else:
   pa=[sg(F0+sum(ev(t,x) for t in T)) for x in rows]
   o=sorted(range(len(B)),key=lambda i:(-pa[i],-B[i][1],B[i][0]));pr=[pa[i] for i in o];ids=[B[i][0] for i in o]
  if dr<=-0.016 and sum(pr)<3.6 and max(pr)<0.65:return []
  return ids[:ck(pr)]
 except Exception:
  return []
def run(a,b):
 try:
  with open(a) as f:s=json.load(f)
 except Exception:
  s=None
 r=solve(s) if s is not None else []
 with open(b,"w") as f:f.write(json.dumps({"ranked":r}))
if __name__=="__main__":
 if len(sys.argv)>=3:run(sys.argv[1],sys.argv[2])
 else:
  os.makedirs("/output",exist_ok=True)
  if os.path.isdir("/input"):
   for fn in sorted(os.listdir("/input")):
    if fn.endswith(".in") and os.path.isfile("/input/"+fn):run("/input/"+fn,"/output/"+fn[:-3]+".out")
