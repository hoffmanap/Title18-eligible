import json,collections,glob,math
rows=[]
with open('/mnt/user-data/uploads/Improvements2027Dump.txt',encoding='latin-1') as f:
    for l in f:
        p=[x.strip() for x in l.rstrip('\r\n').split('~')]
        if len(p)>=14: rows.append(p)
m={}
for f in glob.glob('/home/claude/ref/housingstrategy/data/footprints_d*.geojson'):
    for x in json.load(open(f))['features']:
        p=x['properties']
        if p.get('Class_CD') and p.get('Class_Desc','').strip(): m[p['Class_CD'].strip()]=p['Class_Desc']
GROUND={'MAIN AREA','MAIN','MAIN-GROUND FLOOR','ADDITION','ADDITION TO MAIN'}
UPPER={'MAIN-UPPER FLOOR','UPPER FLOOR AREA'}
BASE={'BASEMENT (FINISHED)','BASEMENT (UNFINISHED)'}
B=collections.defaultdict(lambda: dict(g=0,u=0,b=0,z=0,cls=collections.Counter(),yb=0,st='',prop=None,t=''))
for r in rows:
    d=r[5]; a=float(r[9] or 0); k=(r[11],r[12])
    b=B[k]; b['prop']=r[11]; b['st']=r[2]; b['t']=r[1]
    if d in GROUND: 
        b['g']+=a
        if r[6] not in('*',''): b['cls'][r[6]]+=a
        if r[8] and r[8]!='0': b['yb']=max(b['yb'],int(r[8]))
    elif d in UPPER: b['u']+=a
    elif d in BASE: b['b']+=a
    elif d.startswith('MEZZANINE'): b['z']+=a
bld=[b for b in B.values() if b['g']+b['u']>0]
print('buildings',len(bld),'properties',len({b['prop'] for b in bld}))
byprop=collections.defaultdict(list)
for b in bld: byprop[b['prop']].append(b)
def occ_of(state,cd):
    s=state[:1]
    if s in 'AE' or state.startswith('M'): return 1
    if s=='B': return 2
    desc=(m.get(cd) or '').lower()
    if 'apartment' in desc: return 2
    if any(w in desc for w in ('office','bank','medical','clinic','professional','dental')): return 3
    if any(w in desc for w in ('retail','store','shopping','restaurant','supermarket','market','convenience','mercantile','discount','department','cafeteria')): return 4
    if desc: return 5
    return 6
def summarize(b):
    g,u=b['g'],b['u']; plate=g if g>0 else u
    above=1
    if g>0 and u>0: above=1+math.ceil(u/g-0.05)
    elif g==0 and u>0: above=2
    above=min(above,8); tot=above+(1 if b['b']>0 else 0)
    gross=g+u+b['b']+b['z']
    cd=b['cls'].most_common(1)[0][0] if b['cls'] else ''
    return dict(plate=plate,stories=tot,gross=gross,occ=occ_of(b['st'],cd),cd=cd,yb=b['yb'])
# parcel join
attrs={r['OBJECTID']:r for r in json.load(open('parcels_attrs.json'))}
P=json.load(open('parcels_zoned.json')); pid_by_pidn={}
for p in P: 
    a=attrs.get(p['oid']); 
    if a and a.get('PROP_ID') not in (None,''): pid_by_pidn[p['pidn']]=str(int(float(a['PROP_ID'])))
data=json.load(open('/home/claude/build/parcels.json'))
cov=0; upd=0; sizeunk_fixed=0; changed=collections.Counter()
for r in data:
    r+= [0,0,0]  # gross, stories, src
    pid=pid_by_pidn.get(r[0]); bs=byprop.get(pid) if pid else None
    if not bs: continue
    cov+=1
    S=sorted((summarize(b) for b in bs),key=lambda s:-s['gross'])
    s=S[0]
    had=r[8]>0
    mix=collections.defaultdict(float)
    for x in S: mix[x['occ']]+=x['gross']
    r[8]=round(s['plate']); r[10]=s['occ']; r[12]=len(S); r[11]=round(sum(x['plate'] for x in S[1:]))
    r[13]=';'.join(f'{c}:{round(v)}' for c,v in sorted(mix.items()))
    r[16]=round(s['gross']); r[17]=s['stories']; r[18]=1
    if s['yb']: r[4]=s['yb']
    if not had: sizeunk_fixed+=1
print('parcels with EPCAD building:',cov,' newly sized (had no footprint):',sizeunk_fixed)
imp=lambda c:c[:1] in 'ABEFJLM'
print('improved w/o any size now:',sum(1 for r in data if imp(r[2]) and r[8]==0),'of',sum(1 for r in data if imp(r[2])))
print('no size at all:',sum(1 for r in data if r[8]==0))
box=lambda r:-106.505<r[6]<-106.470 and 31.750<r[7]<31.770
print('downtown improved w/o size:',sum(1 for r in data if box(r) and imp(r[2]) and r[8]==0),'of',sum(1 for r in data if box(r) and imp(r[2])))
with open('/home/claude/build/parcels.json','w') as f:
    f.write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in data)+'\n]\n')
