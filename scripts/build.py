import os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
import json,re,math,collections,sys
R=ROOT+'raw/'
O=ROOT
d=json.load(open(R+'osm.json'))['elements']
r4=lambda x:round(x,4)
def simp(pts,eps=0.0006):
    if len(pts)<3: return pts
    a,b=pts[0],pts[-1];dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy) or 1e-12
    i,m=0,0
    for k in range(1,len(pts)-1):
        p=pts[k];dd=abs(dy*(p[0]-a[0])-dx*(p[1]-a[1]))/L
        if dd>m:i,m=k,dd
    if m>eps: return simp(pts[:i+1],eps)[:-1]+simp(pts[i:],eps)
    return [a,b]
def geomlist(e):
    if e['type']=='node': return [[(e['lon'],e['lat'])]]
    if e['type']=='way': return [[(p['lon'],p['lat']) for p in e.get('geometry',[]) if p]]
    return [[(p['lon'],p['lat']) for p in m.get('geometry',[]) if p] for m in e.get('members',[]) if m.get('geometry')]
def centroid(e):
    if e['type']=='node': return (e['lon'],e['lat'])
    if 'bounds' in e: b=e['bounds']; return ((b['minlon']+b['maxlon'])/2,(b['minlat']+b['maxlat'])/2)
    pts=[p for g in geomlist(e) for p in g]
    return (sum(p[0] for p in pts)/len(pts),sum(p[1] for p in pts)/len(pts)) if pts else None
def mw(s):
    if not s: return None
    m=re.match(r'\s*([\d.,]+)\s*(GW|MW|MV|kW|W)?',s,re.I)
    if not m: return None
    v=float(m.group(1).replace(',','.'));u=(m.group(2) or 'MW').upper()
    return v*{'GW':1000,'MW':1,'MV':1,'KW':.001,'W':1e-6}[u]
def nm(t): return t.get('name:ru') or t.get('name') or t.get('name:en') or t.get('name:hy')
plants=[]
for e in d:
    t=e.get('tags',{})
    if t.get('power')=='plant' or (t.get('power')=='generator' and t.get('generator:source') in('hydro','wind') ):
        src=t.get('plant:source') or t.get('generator:source')
        if not src: continue
        c=centroid(e)
        if not c: continue
        cap=mw(t.get('plant:output:electricity') or t.get('generator:output:electricity'))
        if t.get('name')=='abandoned' or t.get('disused')=='yes' or 'abandoned:power' in t: continue
        AR=re.compile('[\u0530-\u058F]');CY=re.compile('[\u0400-\u04FF]')
        n0=t.get('name') or ''
        hy=t.get('name:hy') or (n0 if AR.search(n0) else None)
        ru=t.get('name:ru') or (n0 if CY.search(n0) else None)
        plants.append(dict(id=f"{e['type'][0]}{e['id']}",src=src,x=r4(c[0]),y=r4(c[1]),mw=cap,name=ru or hy or t.get('name:en') or (n0 or None),ru=ru,hy=hy,en=t.get('name:en') or (n0 if n0 and not AR.search(n0) and not CY.search(n0) else None),op=t.get('operator'),start=t.get('start_date'),kind='gen' if t.get('power')=='generator' else 'plant'))
# drop generators lying within 1.5 km of a plant of same source (turbines inside plants)
P=[p for p in plants if p['kind']=='plant']
def near(a,b,km): return math.hypot((a['x']-b['x'])*84,(a['y']-b['y'])*111)<km
keep=P+[g for g in plants if g['kind']=='gen' and not any(near(g,p,1.5) and p['src']==g['src'] for p in P)]
print('plants',len(P),'kept gens',len(keep)-len(P),file=sys.stderr)
for p in sorted(keep,key=lambda p:-(p['mw'] or 0))[:25]: print(p['src'],p['mw'],p['name'],p['x'],p['y'],file=sys.stderr)
json.dump(keep,open(R+'plants.json','w'),ensure_ascii=False)
# lines
lines=[]
for e in d:
    t=e.get('tags',{})
    if t.get('power')!='line': continue
    v=t.get('voltage') or ''
    vs=[int(x) for x in re.findall(r'\d+',v)]
    kv=max(vs)//1000 if vs else 0
    if kv<35: continue
    kvc=500 if kv>=330 else 220 if kv>=200 else 110 if kv>=100 else 35
    g=[[r4(x),r4(y)] for x,y in simp(geomlist(e)[0])]
    lines.append(dict(kv=kvc,c=g,n=nm(t),op=t.get('operator'),raw=v))
print('lines',collections.Counter(l['kv'] for l in lines),file=sys.stderr)
subs=[]
for e in d:
    t=e.get('tags',{})
    if t.get('power')!='substation': continue
    vs=[int(x) for x in re.findall(r'\d+',t.get('voltage') or '')]
    kv=max(vs)//1000 if vs else 0
    if kv<35 and not t.get('name') and t.get('substation') not in('transmission','converter'): continue
    c=centroid(e)
    if c: subs.append(dict(x=r4(c[0]),y=r4(c[1]),kv=kv,name=nm(t),type=t.get('substation'),op=t.get('operator')))
print('subs',len(subs),file=sys.stderr)
gas=[]
for e in d:
    t=e.get('tags',{})
    if t.get('man_made')=='pipeline' and t.get('substance')=='gas':
        gas.append(dict(c=[[r4(x),r4(y)] for x,y in simp(geomlist(e)[0])],loc=t.get('location'),n=nm(t),op=t.get('operator')))
# solar density grid 0.04 deg
grid=collections.Counter()
for e in d:
    t=e.get('tags',{})
    if t.get('power')=='generator' and t.get('generator:source')=='solar':
        c=centroid(e)
        if c: grid[(round(c[0]/0.04),round(c[1]/0.04))]+=1
solar=[[r4(i*0.04),r4(j*0.04),n] for (i,j),n in grid.items()]
sevan=[]
for e in d:
    if e.get('tags',{}).get('natural')=='water': sevan=[[r4(x),r4(y)] for x,y in simp(geomlist(e)[0],0.003)]
json.dump(dict(lines=lines,subs=subs,gas=gas,solar=solar),open(R+'net.json','w'),ensure_ascii=False,separators=(',',':'))
print('gas',len(gas),'solar cells',len(solar),'sevan',len(sevan),file=sys.stderr)
