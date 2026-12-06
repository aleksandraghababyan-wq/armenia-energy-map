import os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
import json,math,sys
R=ROOT+'raw/'
BB=(42.0,38.2,47.6,42.0)
r4=lambda x:round(x,4)
def simp(pts,eps):
    if len(pts)<3: return pts
    a,b=pts[0],pts[-1];dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
    i,m=0,0
    for k in range(1,len(pts)-1):
        p=pts[k];dd=abs(dy*(p[0]-a[0])-dx*(p[1]-a[1]))/L if L else math.hypot(p[0]-a[0],p[1]-a[1])
        if dd>m:i,m=k,dd
    if m>eps: return simp(pts[:i+1],eps)[:-1]+simp(pts[i:],eps)
    return [a,b]
def clip(poly):
    def c(pts,inside,inter):
        out=[]
        for i in range(len(pts)):
            cur,prev=pts[i],pts[i-1]
            if inside(cur):
                if not inside(prev): out.append(inter(prev,cur))
                out.append(cur)
            elif inside(prev): out.append(inter(prev,cur))
        return out
    def ix(x):return lambda a,b:(x,a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]))
    def iy(y):return lambda a,b:(a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]),y)
    p=poly
    for ins,it in ((lambda q:q[0]>=BB[0],ix(BB[0])),(lambda q:q[0]<=BB[2],ix(BB[2])),(lambda q:q[1]>=BB[1],iy(BB[1])),(lambda q:q[1]<=BB[3],iy(BB[3]))):
        if not p: break
        p=c(p,ins,it)
    return p
def polys(g):
    return g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
def prep(g,eps,doclip=True):
    res=[]
    for poly in polys(g):
        ring=[tuple(q[:2]) for q in poly[0]]
        if doclip: ring=clip(ring)
        if len(ring)<4: continue
        ring=simp(ring+[ring[0]],eps)
        if len(ring)>=4: res.append([[r4(x),r4(y)] for x,y in ring])
    return res
RU={'ARM':'Армения','GEO':'Грузия','AZE':'Азербайджан','IRN':'Иран','TUR':'Турция'}
out={'countries':[],'provinces':[],'lakes':[],'rivers':[]}
for f in json.load(open(R+'ne_10m_admin_0_countries.geojson'))['features']:
    a=f['properties']['ADM0_A3']
    if a in RU: out['countries'].append(dict(id=a,name=RU[a],rings=prep(f['geometry'],0.004 if a!='ARM' else 0.0015)))
for f in json.load(open(R+'ne_10m_admin_1_states_provinces.geojson'))['features']:
    p=f['properties']
    if p.get('adm0_a3')=='ARM':
        n=p.get('name_ru') or p['name']; n=n.replace('ская область','ская обл.')
        out['provinces'].append(dict(name=n,rings=prep(f['geometry'],0.0015,False)))
for f in json.load(open(R+'ne_10m_lakes.geojson'))['features']:
    if f['properties'].get('name') in('Lake Sevan',):
        out['lakes'].append(dict(name='оз. Севан',rings=prep(f['geometry'],0.002,False)))
for f in json.load(open(R+'ne_10m_rivers_lake_centerlines.geojson'))['features']:
    n=f['properties'].get('name')
    if n in('Aras','Kura'):
        g=f['geometry'];ls=g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]
        for l in ls:
            pts=[tuple(q[:2]) for q in l if BB[0]-.5<=q[0]<=BB[2]+.5 and BB[1]-.5<=q[1]<=BB[3]+.5]
            if len(pts)>1: out['rivers'].append(dict(name={'Aras':'Аракс','Kura':'Кура'}[n],c=[[r4(x),r4(y)] for x,y in simp(pts,0.003)]))
s=json.dumps(out,ensure_ascii=False,separators=(',',':'))
open(R+'geo.json','w').write(s)
print(len(s),[(c['id'],sum(map(len,c['rings']))) for c in out['countries']],len(out['provinces']),len(out['lakes']),len(out['rivers']),file=sys.stderr)
