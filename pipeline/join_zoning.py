import json,glob
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.strtree import STRtree
from shapely.ops import unary_union
import numpy as np

def esri_to_shapely(rings):
    polys=[];holes=[]
    for r in rings:
        if len(r)<4: continue
        p=Polygon(r)
        if p.is_empty: continue
        # esri: clockwise = exterior (negative shapely signed area)
        a=sum((r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1]) for i in range(len(r)-1))
        (polys if a<0 else holes).append(p.buffer(0))
    if not polys:
        polys=[Polygon(r).buffer(0) for r in rings if len(r)>=4]
        holes=[]
    g=unary_union(polys)
    if holes: g=g.difference(unary_union(holes))
    return g

zones=[]
for f in glob.glob('zpages/p*.json'):
    for x in json.load(open(f)).get('features',[]):
        g=esri_to_shapely(x['geometry']['rings'])
        if g.is_empty: continue
        a=x['attributes']; zones.append((g,(a['ZONELABEL'] or '').strip(),(a['ZONE_'] or '').strip(),(a['LABEL'] or '').strip()))
print('zones',len(zones))
tree=STRtree([z[0] for z in zones])

attrs={r['OBJECTID']:r for r in json.load(open('parcels_attrs.json'))}
out=[];miss=0
for f in glob.glob('ppages/p*.json'):
    for x in json.load(open(f)).get('features',[]):
        g=x.get('geometry')
        if not g or not g.get('rings'): miss+=1; continue
        pg=esri_to_shapely(g['rings'])
        if pg.is_empty: miss+=1; continue
        pt=pg.representative_point()
        idx=tree.query(pt,predicate='intersects')
        z=zones[idx[0]] if len(idx) else None
        a=attrs.get(x['attributes']['OBJECTID'],{})
        out.append(dict(oid=x['attributes']['OBJECTID'],pidn=a.get('PIDN'),sc=(a.get('STATE_CD') or '').strip(),
            yb=a.get('YR_BLT'),ac=a.get('LAND_ACRES'),
            addr=' '.join(str(a.get(k) or '').strip() for k in ('SITUS_NUM','SITUS_DIR','SITUS_STRE')).strip(),
            zip=a.get('SITUS_ZIP'),imp=a.get('X022_IMP_V'),
            lon=round(pt.x,6),lat=round(pt.y,6),
            zl=z[1] if z else None, zc=z[2] if z else None, zlab=z[3] if z else None,
            area=round(pg.area*(111320**2)*0.8529,0), # approx m2 at lat 31.8
            ring=[[round(c[0],5),round(c[1],5)] for c in max(pg.geoms,key=lambda q:q.area).exterior.coords] if pg.geom_type=='MultiPolygon' else [[round(c[0],5),round(c[1],5)] for c in pg.exterior.coords]))
print('parcels',len(out),'no geom',miss,'no zone',sum(1 for o in out if not o['zl']))
json.dump(out,open('parcels_zoned.json','w'))
import collections
print(collections.Counter(o['zl'] for o in out).most_common(45))
