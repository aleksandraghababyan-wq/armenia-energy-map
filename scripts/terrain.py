import os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','')
import math,json,urllib.request,numpy as np
from PIL import Image
D=ROOT
Z=9
def tx(lon):return (lon+180)/360*2**Z
def ty(lat):r=math.radians(lat);return (1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2**Z
x0,y0=int(tx(42.6)),int(ty(41.75))
x1,y1=int(tx(47.2)),int(ty(38.55))
H=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
for x in range(x0,x1+1):
  for y in range(y0,y1+1):
    f=f'{D}raw/dem/{Z}_{x}_{y}.png'
    if not os.path.exists(f):
      os.makedirs(os.path.dirname(f),exist_ok=True)
      urllib.request.urlretrieve(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png',f)
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    H[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
H=np.maximum(H,-30)
def lon(x):return x/2**Z*360-180
def lat(y):n=math.pi-2*math.pi*y/2**Z;return math.degrees(math.atan(math.sinh(n)))
b=dict(w=lon(x0),e=lon(x1+1),n=lat(y0),s=lat(y1+1))
json.dump(b,open(D+'raw/relief_bounds.json','w'))
cl=math.radians((b['n']+b['s'])/2);px=40075016*math.cos(cl)/(2**Z*256)
gy,gx=np.gradient(H,px);gx*=2.0;gy*=2.0
slope=np.arctan(np.hypot(gx,gy));aspect=np.arctan2(-gx,gy)
az,alt=math.radians(315),math.radians(40)
hs=np.clip(np.sin(alt)*np.cos(slope)+np.cos(alt)*np.sin(slope)*np.cos(az-aspect+math.pi/2),0,1)
flat=math.sin(alt)
def ramp(stops):
  e=np.array([s[0] for s in stops],np.float32);c=np.array([s[1] for s in stops],np.float32)
  out=np.zeros(H.shape+(3,),np.float32)
  for i in range(3): out[...,i]=np.interp(H,e,c[:,i])
  return out
hx=lambda h:[int(h[i:i+2],16) for i in (1,3,5)]
light=ramp([(-30,hx('#cfe6f2')),(0,hx('#e3e6cf')),(700,hx('#e7e4c8')),(1200,hx('#f0e3c6')),(1800,hx('#ead3b2')),(2500,hx('#dfc3a3')),(3200,hx('#d8c6b6')),(3900,hx('#f3eee9')),(5200,hx('#ffffff'))])
dark=ramp([(-30,hx('#16303e')),(0,hx('#1c2329')),(1000,hx('#212930')),(2000,hx('#29313a')),(3000,hx('#313a44')),(4000,hx('#45505c')),(5200,hx('#5b6672'))])
rel=(hs-flat)  # -0.64..0.36
def shade(base,ds,ls):
  f=np.where(rel<0,1+rel*ds,1+rel*ls)
  return np.clip(base*f[...,None],0,255).astype(np.uint8)
Image.fromarray(shade(light,0.75,0.35)).save(D+'terrain-light.jpg',quality=82,optimize=True,progressive=True)
Image.fromarray(shade(dark,0.9,0.9)).save(D+'terrain-dark.jpg',quality=80,optimize=True,progressive=True)
