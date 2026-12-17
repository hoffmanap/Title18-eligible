import json,glob,collections,math
from shapely.geometry import Polygon
from shapely.strtree import STRtree
from shapely.ops import unary_union
exec(open('join_zoning.py').read().split("zones=[]")[0].split("import numpy as np")[1])  # esri_to_shapely
P=json.load(open('parcels_zoned.json'))
SPECIAL={'PMD','S-D','U-P','P-R 1','P-R 2','P-C','P-I','SRR','G-MU','I-MU','R-MU'}
keep=lambda z: bool(z) and (z[0] in 'AC' or z in SPECIAL or z=='SCZ')
P=[p for p in P if keep(p['zl'])]
zones=sorted({p['zl'] for p in P}); zi={z:i for i,z in enumerate(zones)}
polys=[Polygon(p['ring']).buffer(0) for p in P]
tree=STRtree(polys)
KX,KY=94630.0,110900.0; SQFT=10.7639
def sqft(g): return g.area*KX*KY*SQFT
B=[]
for f in glob.glob('sgeo/p*.json'):
    for x in json.load(open(f)).get('features',[]):
        g=x.get('geometry')
        if g and g.get('rings'): B.append((x['attributes'],esri_to_shapely(g['rings'])))
print('buildings',len(B))
bl=collections.defaultdict(list)   # parcel idx -> list of (full_sqft, portion_sqft, height, prim, cls, bidx)
span=collections.Counter()
for bi,(a,g) in enumerate(B):
    if g.is_empty: continue
    full=sqft(g)
    if full<300: continue
    hits=tree.query(g,predicate='intersects'); got=[]
    for j in hits:
        ia=sqft(g.intersection(polys[j]))
        if ia>=150 and ia>=0.10*full: got.append((j,ia))
    for j,ia in got:
        bl[j].append((full,ia,a['HEIGHT'] or 0,a['PRIM_OCC'],a['OCC_CLS'],bi,len(got)))
print('parcels with buildings',len(bl))
def occ(prim):
    prim=prim or ''
    if prim in('Single Family Dwelling','Manufactured Home'): return 1
    if prim=='Multi - Family Dwelling': return 2
    if prim in('Professional/Technical Services','Medical Office/Clinic','Personal and Repair Services','General Services','Veterinary/Pet '): return 3
    if prim in('Retail Trade','Food/Drugs/Chemicals','Wholesale Trade'): return 4
    if prim=='Unclassified' or not prim: return 6
    return 5
def fixaddr(a):
    t=a.split(' ')
    if len(t)>=3 and t[1] not in ('N','S','E','W','NE','NW','SE','SW',''): return ' '.join([t[0]]+t[2:]+[t[1]])
    return a
def enc(ring):
    o=[];px=py=0
    for k,(x,y) in enumerate(ring):
        X=round(x*1e5);Y=round(y*1e5)
        o+= [X,Y] if k==0 else [X-px,Y-py]; px,py=X,Y
    return ','.join(map(str,o))
rec=[]
for k,p in enumerate(P):
    bs=sorted(bl.get(k,[]),key=lambda t:-t[1])
    if bs:
        m=bs[0]; fp=round(m[0]); h=round(m[2],2); oc=occ(m[3]); sp=m[6]
        oth=round(sum(t[1] for t in bs[1:])); nb=len(bs)
        mix=collections.defaultdict(float)
        for t in bs: mix[occ(t[3])]+=t[1]
        mixs=';'.join(f'{c}:{round(v)}' for c,v in sorted(mix.items()))
    else: fp=h=oc=oth=nb=sp=0; mixs=''
    rec.append([p['pidn'],zi[p['zl']],p['sc'],round(p['ac']*43560) if p['ac'] and p['ac']>0 else round(p['area']*10.7639),int(p['yb']) if p['yb'] else 0,fixaddr(p['addr']),round(p['lon'],5),round(p['lat'],5),fp,h,oc,oth,nb,mixs,enc(p['ring']),sp])
with open('/home/claude/build/parcels.json','w') as f:
    f.write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rec)+'\n]\n')
print('with building',sum(1 for r in rec if r[8]),'of',len(rec))
imp=lambda c:c[:1] in 'ABEFJLM'
nb0=[r for r in rec if not r[8]]
print('no bldg',len(nb0),'assessor-improved among them',sum(1 for r in nb0 if imp(r[2])))
box=lambda r:-106.505<r[6]<-106.470 and 31.750<r[7]<31.770
dt=[r for r in rec if box(r)]; print('downtown',len(dt),'no bldg',sum(1 for r in dt if not r[8]),'improved-no-bldg',sum(1 for r in dt if not r[8] and imp(r[2])))
