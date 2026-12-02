import json,os,http.client
from functools import cache
from urllib.parse import urlsplit

C=[(2*x+y%2,y) for y in range(8) for x in range(4)]
I={c:i for i,c in enumerate(C)}
N=[chr(97+x)+str(y+1) for x,y in C]
G=[]
P=[]
for p in range(6):
 G.append([])
 P.append([])
 for x,y in C:
  rank=y if p<4 else 7-y
  ds=(-1,1) if p&1 else (1,) if p<4 else (-1,)
  G[p].append(([I[j] for dy in ds for dx in (-1,1) if (j:=(x+dx,y+dy)) in I],[(I[x+dx,y+dy],I[k]) for dy in ds for dx in (-1,1) if (k:=(x+2*dx,y+2*dy)) in I]))
  mid=14-abs(2*x-7)-abs(2*y-7)
  P[p].append((1 if p<4 else -1)*(0 if p<2 else 285+mid if p&1 else 100+rank*rank+mid))

A=b"\0\0bBwW"
def parse(s):return bytes(A.index(p) if p!=46 else 0 for p in s.encode())
def text(b):return "".join(chr(A[p]) if p else "." for p in b)
def note(m):return "".join(N[i] for i in m)

def jump(a,s,f,i,p,m,v,r):
 go=False
 for j,k in G[p][i][1]:
  e=a[j]
  if e and e>>2!=s and not a[k]:
   go=True;a[i]=a[j]=0
   c=not p&1 and f-3<=k<=f
   a[k]=p|c;t=m+(k,);w=v+100+185*(e&1)
   if c:r.append((w+1,t,bytes(a)))
   else:jump(a,s,f,k,p,t,w,r)
   a[i]=p;a[j]=e;a[k]=0
 if v and not go:r.append((v,m,bytes(a)))

def gen(b,s):
 a=bytearray(b);r=[];f=31 if not s else 3
 own=[(i,p) for i,p in enumerate(b) if p and p>>2==s]
 for i,p in own:jump(a,s,f,i,p,(i,),0,r)
 if not r:
  for i,p in own:
   for j in G[p][i][0]:
    if not b[j]:
     c=not p&1 and f-3<=j<=f
     a[i]=0;a[j]=p|c;r.append((c,(i,j),bytes(a)));a[j]=0;a[i]=p
 return r

def end(n,t):return n>=40 or t>=400
def advance(n,t,v):return (0 if v>=100 else n+1),t+1

def choose(b,s,n,t):
 r=gen(b,s)
 if not r or end(n,t):return None,0
 if len(r)==1:return note(r[0][1]),0
 cap=max(2400,11000-200*(32-b.count(0))-22*max(t-100,0))
 tt={};nodes=0;hist={};moves=cache(gen)
 @cache
 def static(b):
  count=32-b.count(0)
  mat=100*(b.count(2)-b.count(4))+285*(b.count(3)-b.count(5))
  return sum(P[p][i] for i,p in enumerate(b) if p)+int(mat*(24-count)/48)+int((b[:4].count(2)-b[28:].count(4))*count/2)
 def search(b,s,n,t,d,a,z,r=None):
  nonlocal nodes
  if nodes==cap:raise StopIteration
  nodes+=1
  if end(n,t):return 0
  key=b,s,n,t
  e=tt.get(key);m=None
  if e:
   h,v,k,m=e
   if h>=d and (not k or k<0 and v<=a or k>0 and v>=z):return v
  if r is None:r=moves(b,s)
  if not r:return t-10000
  if d<=0 and r[0][0]<100:
   score=static(b)*(1-2*s)+2*(len(r)-len(moves(b,s^1)))
   return int(score*(55-n)/55)+2
  lo=a;best=-11000
  for i,(v,mv,c) in enumerate(sorted(r,key=lambda x:(x[1]==m,x[0],hist.get((s,x[1]),0)),reverse=True)):
   nn,nt=advance(n,t,v)
   h=max(d-1,0)
   if i and h:
    val=-search(c,s^1,nn,nt,h-(i>=3 and d>=4 and v==0),-a-1,-a)
   if not i or not h or val>a:val=-search(c,s^1,nn,nt,h,-z,-a)
   if val>best:best=val;bm=mv
   if val>a:a=val
   if a>=z:
    if v<100:hist[s,mv]=hist.get((s,mv),0)+d*d
    break
  tt[key]=d,best,(1 if best>=z else -1 if best<=lo else 0),bm
  return best
 best=r[0][1];last=0
 for d in range(1,41):
  if nodes+int(last*1.55)>cap:break
  before=nodes
  try:v=search(b,s,n,t,d,-11000,11000,r)
  except StopIteration:break
  last=nodes-before;best=tt[b,s,n,t][3]
  if abs(v)>9000:break
 search=None
 return note(best),nodes

def reply(g):
 moves=g["legal_moves"];b,s,_=g["position"].split();b=parse(b);s=s=="w"
 m=choose(b,s,g["no_capture_plies"],g["plies"])[0] if set(moves)=={note(x[1]) for x in gen(b,s)} else None
 return {"game":g["game"],"move":m if m in moves else moves[0]}

def run():
 u=urlsplit(os.getenv("MAKEFUN_ENV_URL") or os.getenv("GAME_SERVER_URL") or os.getenv("GAME_URL") or os.environ["SERVER_URL"])
 c=(http.client.HTTPSConnection if u.scheme=="https" else http.client.HTTPConnection)(u.netloc)
 def post(route,data=None):
  c.request("POST",u.path.rstrip("/")+route,json.dumps(data or {}),{"Content-Type":"application/json"})
  return json.loads(c.getresponse().read())
 g=post("/game")
 while g["status"]!="done":
  g=post("/move",reply(g)) if g["status"]=="your_move" and g["legal_moves"] else post("/game")

if __name__=="__main__":run()
