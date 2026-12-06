import os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
import json,math,os,re,sys
B=ROOT
R=B+'raw/';O=B
r4=lambda x:round(x,4)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
P=json.load(open(R+'plants.json'))
SH='sh';VO='vo'
M={ # key: ru name in OSM
 'Армянская АЭС':dict(hy='Հայկական ԱԷԿ (Մեծամոր)',ru='Армянская АЭС (Мецамор)',y='1980',
   dhy='Հարավային Կովկասի միակ ատոմակայանը։ Գործում է թիվ 2 էներգաբլոկը (ՎՎԷՌ-440), գործարկվել է 1980 թ., վերագործարկվել՝ 1995 թ.։ Տալիս է երկրի էլեկտրաէներգիայի մոտ մեկ երրորդը։',
   dru='Единственная АЭС на Южном Кавказе. Работает энергоблок №2 (ВВЭР-440), пущен в 1980 г., перезапущен в 1995 г. Даёт около трети электроэнергии страны.'),
 'Разданская ТЭС':dict(hy='Հրազդանի ՋԷԿ',y='1966',dhy='Տեղակայված հզորությամբ ամենամեծ կայանը։ Ներառում է թիվ 5 էներգաբլոկը (≈480 ՄՎտ, 2012 թ.)։ 1960–70-ականների հին բլոկներն աշխատում են սահմանափակ։',
   dru='Крупнейшая станция по установленной мощности. Включает блок №5 (≈480 МВт, 2012). Старые блоки 1960–70-х работают ограниченно.'),
 'Երևանի ՀՇԳՑԷ-1':dict(ru='Ереванская ТЭЦ, ПГУ-1',y='2010',dhy='Շոգեգազային էներգաբլոկ՝ կառուցված Ճապոնիայի (JICA) վարկով։',dru='Парогазовый энергоблок, построен на кредит Японии (JICA).'),
 'Երևանի ՀՇԳՑԷ-2':dict(ru='Ереванская ПГУ-2',y='2021',dhy='ArmPower (Renco) ընկերության շոգեգազային կայան։',dru='Парогазовая станция компании ArmPower (Renco).'),
 'Ванадзорская ТЭС':dict(dhy='Գազային ջերմաէլեկտրակայան Լոռու մարզում։',dru='Газовая ТЭС в Лори.'),
 'Аргельская ГЭС':dict(c=SH,dhy='Հրազդան գետի կասկադի ամենահզոր աստիճանը։',dru='Самая мощная ступень каскада на реке Раздан.'),
 'Канакерская ГЭС':dict(c=SH),'Ереван-1 ГЭС':dict(c=SH),'Ереванская ГЭС №3':dict(c=SH),'Разданская ГЭС':dict(c=SH),
 'Шамбская ГЭС':dict(c=VO,dhy='Որոտան գետի կասկադի միջին աստիճանը։',dru='Средняя ступень каскада на реке Воротан.'),
 'Татевская ГЭС':dict(c=VO,dhy='Կասկադի ստորին աստիճանը․ ջուրը հասնում է դերիվացիոն թունելով։',dru='Нижняя ступень каскада, вода идёт по деривационному тоннелю.'),
 'Спандарянская ГЭС':dict(c=VO,dhy='Կասկադի վերին աստիճանը՝ Սպանդարյանի ջրամբարից ներքև։',dru='Верхняя ступень каскада, ниже Спандарянского водохранилища.'),
 'Մասրիկ 1':dict(hy='«Մասրիկ-1» արևային կայան',ru='СЭС «Масрик-1»',y='2023',dhy='Հայաստանի ամենամեծ արևային կայանը, Գեղարքունիքի մարզ։',dru='Крупнейшая солнечная станция Армении, Гехаркуникская область.'),
 'ВЭС "Лори"':dict(hy='«Լոռի-1» հողմակայան',ru='ВЭС «Лори-1»',y='2005',dhy='Երկրի առաջին հողմակայանը, Պուշկինի լեռնանցք։',dru='Первая ветровая станция страны, Пушкинский перевал.'),
 'Sotk Wind Farm':dict(hy='Սոթքի հողմակայան',ru='ВЭС «Сотк»'),
}
hz=[p for p in P if p['name']=='Разданская ТЭС']
if len(hz)==2: P.remove(sorted(hz,key=lambda p:-p['mw'])[1])
out=[]
for p in P:
    m=M.get(p['name'],{})
    q=dict(id=p['id'],s=p['src'],x=p['x'],y=p['y'],mw=p['mw'],hy=m.get('hy') or p.get('hy'),ru=m.get('ru') or p.get('ru'),en=p.get('en'),c=m.get('c'),dhy=m.get('dhy'),dru=m.get('dru'),yr=m.get('y') or p.get('start'),op=p.get('op'))
    if not q['hy'] and not q['ru'] and q['en']: q['hy']=q['ru']=q['en']
    out.append({k:v for k,v in q.items() if v not in(None,'')})
out+=[dict(id='c1',s='hydro',x=44.938,y=40.548,mw=34,hy='Սևանի ՀԷԿ',ru='Севанская ГЭС',c=SH,yr='1949',ap=1,dhy='Ստորգետնյա ՀԷԿ, կասկադի վերին աստիճանը․ ջուրը վերցնում է Սևանա լճից։',dru='Подземная ГЭС, верхняя ступень каскада: берёт воду из озера Севан.'),
      dict(id='c2',s='hydro',x=44.606,y=40.296,mw=70.5,hy='Արզնիի ՀԷԿ',ru='Арзнинская ГЭС',c=SH,yr='1956',ap=1)]
CASC=[['Սևանի ՀԷԿ','Հրազդանի ՀԷԿ','Արգելի ՀԷԿ','Արզնիի ՀԷԿ','Քանաքեռ ՀԷԿ','Երևան-1 ՀԷԿ','Երևան 3 ՀԷԿ'],['Սպանդարյան ՀԷԿ','Շամբ ՀԷԿ','Տաթևի հիդրոէլեկտրակայան']]
ids=[[next((p['id'] for p in out if p.get('hy')==n),None) for n in c] for c in CASC]
print('cascade ids',ids,file=sys.stderr)
net=json.load(open(R+'net.json'));geo=json.load(open(R+'geo.json'))
PROV={'Tavush':('Տավուշ','Тавуш'),'Lori':('Լոռի','Лори'),'Shirak':('Շիրակ','Ширак'),'Gegharkunik':('Գեղարքունիք','Гехаркуник'),'Vayots Dzor':('Վայոց ձոր','Вайоц Дзор'),'Syunik':('Սյունիք','Сюник'),'Ararat':('Արարատ','Арарат'),'Aragatsotn':('Արագածոտն','Арагацотн'),'Armavir':('Արմավիր','Армавир'),'Kotayk':('Կոտայք','Котайк'),'Erevan':('Երևան','Ереван')}
ne=json.load(open(R+'ne_10m_admin_1_states_provinces.geojson'))
en_of={(f['properties'].get('name_ru') or f['properties']['name']).replace('ская область','ская обл.'):f['properties']['name'] for f in ne['features'] if f['properties'].get('adm0_a3')=='ARM'}
def cen(ring):
    a=cx=cy=0
    for (x0,y0),(x1,y1) in zip(ring,ring[1:]):
        f=x0*y1-x1*y0;a+=f;cx+=(x0+x1)*f;cy+=(y0+y1)*f
    return (r4(cx/(3*a)),r4(cy/(3*a))) if a else ring[0]
prov=[]
for p in geo['provinces']:
    en=en_of.get(p['name'],p['name']);hy,ru=PROV.get(en,(en,en))
    big=max(p['rings'],key=len);prov.append(dict(hy=hy,ru=ru,rings=p['rings'],lp=cen(big) if en!='Erevan' else None))
CT={'ARM':('Հայաստան','Армения'),'GEO':('Վրաստան','Грузия'),'AZE':('Ադրբեջան','Азербайджан'),'IRN':('Իրան','Иран'),'TUR':('Թուրքիա','Турция')}
countries=[dict(id=c['id'],rings=c['rings']) for c in geo['countries']]
rivers=[dict(hy={'Аракс':'Արաքս','Кура':'Կուր'}[r['name']],ru=r['name'],c=r['c'],w=2) for r in geo['rivers']]
lakes=[dict(hy='Սևանա լիճ',ru='оз. Севан',rings=l['rings'],big=1) for l in geo['lakes']]
# OSM extras if present
arm_rings=None
if os.path.exists(R+'osm2.json') and open(R+'osm2.json').read(1)=='{':
    from build import simp as _simp
    def simp(pts,eps):
        if len(pts)>3 and pts[0]==pts[-1]:
            a=pts[0];i=max(range(len(pts)),key=lambda j:(pts[j][0]-a[0])**2+(pts[j][1]-a[1])**2)
            return _simp(pts[:i+1],eps)[:-1]+_simp(pts[i:],eps)
        return _simp(pts,eps)
    d=json.load(open(R+'osm2.json'))['elements']
    if os.path.exists(R+'osm3.json'): d+=json.load(open(R+'osm3.json'))['elements']
    RIV={'Hrazdan':('Հրազդան','Раздан'),'Vorotan':('Որոտան','Воротан'),'Debed':('Դեբեդ','Дебед'),'Akhurian':('Ախուրյան','Ахурян'),'Akhuryan':('Ախուրյան','Ахурян'),'Arpa':('Արփա','Арпа'),'Aghstev':('Աղստև','Агстев'),'Kasakh':('Քասաղ','Касах'),'Azat':('Ազատ','Азат'),'Vedi':('Վեդի','Веди'),'Pambak':('Փամբակ','Памбак'),'Dzoraget':('Ձորագետ','Дзорагет'),'Voghji':('Ողջի','Вохчи'),'Meghri':('Մեղրի','Мегри'),'Metsamor':('Մեծամոր','Мецамор'),'Aras':('Արաքս','Аракс'),'Araks':('Արաքս','Аракс'),'Marmarik':('Մարմարիկ','Мармарик'),'Getik':('Գետիկ','Гетик'),'Yeghegis':('Եղեգիս','Егегис')}
    rv=[]
    for e in d:
        t=e.get('tags',{})
        if t.get('waterway')=='river':
            en=(t.get('name:en') or '').replace(' River','').replace(' river','')
            if en in RIV and e.get('geometry'):
                pts=[(p['lon'],p['lat']) for p in e['geometry']]
                rv.append(dict(hy=RIV[en][0],ru=RIV[en][1],c=[[r4(x),r4(y)] for x,y in simp(pts,0.0008)],w=2 if en in('Aras','Araks') else 1.3))
    if rv: rivers=rv+[r for r in rivers if r['ru']=='Кура']
    lk=[]
    for e in d:
        t=e.get('tags',{})
        if t.get('natural')=='water':
            rings=[]
            if e['type']=='way' and e.get('geometry'): rings=[[(p['lon'],p['lat']) for p in e['geometry']]]
            elif e['type']=='relation':
                ways=[[(p['lon'],p['lat']) for p in m['geometry']] for m in e.get('members',[]) if m.get('role')=='outer' and m.get('geometry')]
                # join ways into rings
                while ways:
                    r=ways.pop(0)
                    changed=True
                    while changed and r[0]!=r[-1]:
                        changed=False
                        for i,w in enumerate(ways):
                            if w[0]==r[-1]: r+=w[1:];ways.pop(i);changed=True;break
                            if w[-1]==r[-1]: r+=w[::-1][1:];ways.pop(i);changed=True;break
                    rings.append(r)
            area=0
            for r in rings:
                area+=abs(sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(r,r[1:])))/2
            if area<0.00012: continue
            nm=t.get('name:hy') or t.get('name');ru=t.get('name:ru') or nm
            big='Севан' in (ru or '') or 'Sevan' in (t.get('name:en') or '')
            lk.append(dict(hy=nm,ru=ru,rings=[[[r4(x),r4(y)] for x,y in simp(r,0.0005 if big else 0.0003)] for r in rings],big=1 if big else 0,a=area))
    if lk: lakes=sorted(lk,key=lambda l:-l['a'])
    for e in d:
        t=e.get('tags',{})
        if e['type']=='relation' and t.get('admin_level')=='2' and t.get('ISO3166-1')=='AM':
            ways=[[(p['lon'],p['lat']) for p in m['geometry']] for m in e.get('members',[]) if m.get('role')=='outer' and m.get('geometry')]
            rings=[]
            while ways:
                r=ways.pop(0);changed=True
                while changed and r[0]!=r[-1]:
                    changed=False
                    for i,w in enumerate(ways):
                        if w[0]==r[-1]: r+=w[1:];ways.pop(i);changed=True;break
                        if w[-1]==r[-1]: r+=w[::-1][1:];ways.pop(i);changed=True;break
                rings.append(r)
            arm_rings=[[[r4(x),r4(y)] for x,y in simp(r,0.0004)] for r in rings if len(r)>20]
    print('osm2: rivers',len(rv),'lakes',len(lk),'arm rings',arm_rings and [len(r) for r in arm_rings],file=sys.stderr)
    def join(e):
        ways=[[(p['lon'],p['lat']) for p in m['geometry']] for m in e.get('members',[]) if m.get('role')=='outer' and m.get('geometry')]
        rs=[]
        while ways:
            r=ways.pop(0);ch=True
            while ch and r[0]!=r[-1]:
                ch=False
                for i,w in enumerate(ways):
                    if w[0]==r[-1]: r+=w[1:];ways.pop(i);ch=True;break
                    if w[-1]==r[-1]: r+=w[::-1][1:];ways.pop(i);ch=True;break
            rs.append(r)
        return rs
    op=[]
    for e in d:
        t=e.get('tags',{})
        if e['type']=='relation' and t.get('admin_level')=='4' and e.get('members'):
            rs=[r for r in join(e) if len(r)>10]
            big=max(rs,key=len)
            rr=[[[r4(x),r4(y)] for x,y in simp(r,0.0005)] for r in rs]
            hy=t.get('name:hy') or t.get('name');ru=t.get('name:ru') or hy
            op.append(dict(hy=hy.replace(' մարզ',''),ru=ru.replace(' область','').replace('ская','ск').replace('Ереван','Ереван'),rings=rr,lp=None if 'Երևան' in hy else cen([(x,y) for x,y in big])))
    if len(op)>=10:
        for p in op:
            for n in (4,3):
                hit=[v for v in PROV.values() if v[0][:n]==p['hy'][:n]]
                if len(hit)==1: p['hy'],p['ru']=hit[0];break
        prov=op
    print('osm prov',len(op),[p['hy'] for p in op],file=sys.stderr)
if arm_rings:
    for c in countries:
        if c['id']=='ARM': c['rings']=arm_rings
TOWNS=[['Երևան','Ереван',44.513,40.177,1],['Գյումրի','Гюмри',43.847,40.789,1],['Վանաձոր','Ванадзор',44.488,40.813,1],['Հրազդան','Раздан',44.766,40.497,0],['Սևան','Севан',44.954,40.555,0],['Դիլիջան','Дилижан',44.863,40.741,0],['Իջևան','Иджеван',45.149,40.879,0],['Արմավիր','Армавир',44.038,40.155,0],['Եղեգնաձոր','Ехегнадзор',45.332,39.763,0],['Սիսիան','Сисиан',46.032,39.521,0],['Գորիս','Горис',46.338,39.507,0],['Կապան','Капан',46.406,39.208,1],['Մեղրի','Мегри',46.245,38.904,0],['Մարտունի','Мартуни',45.306,40.140,0],['Արթիկ','Артик',43.972,40.617,0],['Ալավերդի','Алаверди',44.663,41.097,0],['Աշտարակ','Аштарак',44.362,40.299,0],['Աբովյան','Абовян',44.626,40.274,0],['Վարդենիս','Варденис',45.73,40.18,0],['Ջերմուկ','Джермук',45.67,39.84,0],['Ստեփանավան','Степанаван',44.38,41.01,0],['Թալին','Талин',43.87,40.39,0]]
PEAKS=[['Արագած','Арагац',4090,44.2017,40.5317],['Մասիս (Արարատ)','Арарат',5137,44.2983,39.7019],['Կապուտջուղ','Капутджух',3906,46.016,39.152],['Աժդահակ','Аждаак',3597,44.946,40.240]]
CTRY=[[CT['GEO'][0],CT['GEO'][1],44.25,41.42],[CT['AZE'][0],CT['AZE'][1],46.35,40.75],[CT['IRN'][0],CT['IRN'][1],45.7,38.62],[CT['TUR'][0],CT['TUR'][1],43.15,39.95],['Նախիջևան (Ադրբ.)','Нахичевань (Азерб.)',45.2,39.35]]
rb=json.load(open(R+'relief_bounds.json'))
s=json.dumps(dict(plants=out,casc=ids,towns=TOWNS,peaks=PEAKS,ctry=CTRY,countries=countries,provinces=prov,lakes=lakes,rivers=rivers,relief=rb,**net),ensure_ascii=False,separators=(',',':'))
open(O+'data.json','w').write(s);print('bytes',len(s),'plants',len(out),file=sys.stderr)
