import json,os,http.client as H
from functools import cache
from urllib.parse import urlsplit

C=[(2*x+y%2,y)for y in range(8)for x in range(4)]
I={c:i for i,c in enumerate(C)}
N=[chr(97+x)+str(y+1)for x,y in C]
G=[];P=[]
for p in range(6):
 g=[];q=[];G+=[g];P+=[q]
 for x,y in C:
  r=y if p<4 else 7-y
  d=(-1,1)if p&1 else(1,)if p<4 else(-1,)
  g+=[([I[j]for v in d for u in(-1,1)if(j:=(x+u,y+v))in I],[(I[x+u,y+v],I[k])for v in d for u in(-1,1)if(k:=(x+2*u,y+2*v))in I])]
  m=14-abs(2*x-7)-abs(2*y-7)
  q+=[(1 if p<4 else-1)*(0 if p<2 else 285+m if p&1 else 100+4*r*r//3+m)]

A=b".\0bBwW"
def parse(s):return bytes(map(A.index,s.encode()))
def text(b):return bytes(A[p]for p in b).decode()
def note(m):return"".join(N[i]for i in m)

def jump(a,s,f,i,p,m,v,r):
 g=0
 for j,k in G[p][i][1]:
  e=a[j]
  if e and e>>2!=s and not a[k]:
   g=1;a[i]=a[j]=0
   c=not p&1 and f-3<=k<=f
   a[k]=p|c;t=m+(k,);w=v+100+185*(e&1)
   if c:r.append((w+1,t,bytes(a)))
   else:jump(a,s,f,k,p,t,w,r)
   a[i]=p;a[j]=e;a[k]=0
 if v and not g:r.append((v,m,bytes(a)))

def gen(b,s):
 a=bytearray(b);r=[];f=3 if s else 31
 o=[(i,p)for i,p in enumerate(b)if p and p>>2==s]
 for i,p in o:jump(a,s,f,i,p,(i,),0,r)
 if not r:
  for i,p in o:
   for j in G[p][i][0]:
    if not b[j]:
     c=not p&1 and f-3<=j<=f
     a[i]=0;a[j]=p|c;r.append((c,(i,j),bytes(a)));a[j]=0;a[i]=p
 return r

def end(n,t):return n>=40 or t>=400
def advance(n,t,v):return(0 if v>=100 else n+1),t+1

def choose(b,s,n,t):
 r=gen(b,s)
 if not r or end(n,t):return None,0
 if len(r)==1:return note(r[0][1]),0
 cap=max(5000,25000-450*(32-b.count(0))-55*max(t-100,0))
 tt={};tm={};kl={};nd=0;hs={};M=cache(gen)
 @cache
 def E(b):
  k=32-b.count(0)
  m=100*(b.count(2)-b.count(4))+285*(b.count(3)-b.count(5))
  return sum(P[p][i]for i,p in enumerate(b)if p)+int(m*(24-k)/48)+int((b[:4].count(2)-b[28:].count(4))*k/2),m
 def S(b,s,n,t,d,a,z,r=None):
  nonlocal nd
  if nd==cap:raise OSError
  nd+=1
  if end(n,t):return 0
  K=b,s,n,t;e=tt.get(K);m=tm.get((b,s))
  if e:
   h,v,k,m=e
   if h>=d:
    if not k:return v
    if k>0 and v>a:a=v
    elif k<0 and v<z:z=v
    if a>=z:return v
  if r is None:r=M(b,s)
  if not r:return t-10000
  if d<=0 and r[0][0]<100:
   sc,mt=E(b);u=1-2*s
   return sc*u+3*(len(r)-len(M(b,s^1)))-int(mt*u*n/55)+2
  lo=a;B=-11000;km=kl.get(t)
  for i,(v,mv,c)in enumerate(r if len(r)<2 else sorted(r,key=lambda x:(x[1]==m,x[0],x[1]==km,hs.get((s,x[1]),0)),reverse=True)):
   nn,nt=advance(n,t,v);h=max(d-1,0)
   if i and h:rd=i>=3 and d>=4 and v==0;val=-S(c,s^1,nn,nt,h-rd,-a-1,-a)
   if not i or not h or val>a and(rd or a+1<z):val=-S(c,s^1,nn,nt,h,-z,-a)
   if val>B:B=val;bm=mv
   if val>a:a=val
   if a>=z:
    if v<100:hs[s,mv]=hs.get((s,mv),0)+d*d;kl[t]=mv
    break
  if not e or d>=e[0]:tt[K]=d,B,(1 if B>=z else-1 if B<=lo else 0),bm
  tm[b,s]=bm
  return B
 B=r[0][1];L=0
 for d in range(1,41):
  if nd+int(L*1.55)>cap:break
  o=nd
  try:v=S(b,s,n,t,d,-11000,11000,r)
  except OSError:break
  L=nd-o;B=tt[b,s,n,t][3]
  if abs(v)>9000:break
 S=None
 return note(B),nd

def reply(g):
 M=g["legal_moves"];b,s,_=g["position"].split();b=parse(b);s=s=="w"
 m=choose(b,s,g["no_capture_plies"],g["plies"])[0]if set(M)=={note(x[1])for x in gen(b,s)}else None
 return{"game":g["game"],"move":m if m in M else M[0]}

def run():
 u=urlsplit(next(os.environ[k]for k in("MAKEFUN_ENV_URL","GAME_SERVER_URL","GAME_URL","SERVER_URL")if os.getenv(k)))
 c=getattr(H,"HTTP"+"S"*(u.scheme=="https")+"Connection")(u.netloc)
 def p(r,d=None):
  c.request("POST",u.path.rstrip("/")+r,json.dumps(d or{}),{"Content-Type":"application/json"})
  return json.loads(c.getresponse().read())
 g=p("/game")
 while g["status"]!="done":g=p("/move",reply(g))if g["status"]=="your_move"and g["legal_moves"]else p("/game")

if __name__=="__main__":run()
