import json,collections,glob
m={}
for f in glob.glob('/home/claude/ref/housingstrategy/data/footprints_d*.geojson'):
    for x in json.load(open(f))['features']:
        p=x['properties']
        if p.get('Class_CD') and p.get('Class_Desc','').strip(): m[p['Class_CD'].strip()]=p['Class_Desc']
rows=[]
with open('/mnt/user-data/uploads/Improvements2027Dump.txt',encoding='latin-1') as f:
    for l in f:
        p=[x.strip() for x in l.rstrip('\r\n').split('~')]
        if len(p)>=14: rows.append(p)
AREA={'MAIN AREA','MAIN','MAIN-GROUND FLOOR','MAIN-UPPER FLOOR','UPPER FLOOR AREA','ADDITION','ADDITION TO MAIN','ADDITION TO MAIN','BASEMENT (FINISHED)','MEZZANINE-FINISHED AREA','MEZZANINE-OFFICE AREA','MEZZANINE-DISPLAY AREA'}
print('class of upper floor segs:',collections.Counter(('*' if r[6]=='*' else 'coded') for r in rows if r[5] in('MAIN-UPPER FLOOR','UPPER FLOOR AREA')))
print('class of commercial main:',collections.Counter(('*' if r[6]=='*' else 'coded') for r in rows if r[1]=='Commercial' and r[5] in('MAIN AREA','ADDITION TO MAIN')))
def occ(r):
    st=r[2];cd=r[6]
    d=(m.get(cd) or '').lower()
    if st[:1]=='B' or 'apartment' in d: return 2
    if r[1] in('Residential','Mobile Home') or st[:1] in 'AEM': return 1
    if 'apartment' in d or 'dwelling' in d or 'hotel' in d and False: return 2
    if any(w in d for w in('office','bank','medical','clinic','professional','dental')):return 3
    if any(w in d for w in('retail','store','shopping','restaurant','supermarket','market','convenience','mercantile','discount','department','cafeteria')):return 4
    return 5 if d else 6
attrs={r['OBJECTID']:r for r in json.load(open('parcels_attrs.json'))}
P=json.load(open('parcels_zoned.json'));pidn2pid={}
for p in P:
    a=attrs.get(p['oid'])
    if a and a.get('PROP_ID') not in(None,''):pidn2pid[p['pidn']]=str(int(float(a['PROP_ID'])))
seg=collections.defaultdict(list)
for r in rows:
    if r[5] in AREA:seg[r[11]].append(r)
data=json.load(open('/home/claude/build/parcels.json'))
box=lambda r:31.748<r[7]<31.772 and -106.505<r[6]<-106.470
ex=0;chg=0;mixed=0
for r in data:
    pid=pidn2pid.get(r[0]);S=seg.get(pid)
    if not S or r[18]!=1:continue
    # building-level dominant occ for '*' class segments
    by=collections.defaultdict(lambda:collections.Counter())
    for s in S:
        if s[6] not in('*',''):by[s[12]][occ(s)]+=float(s[9] or 0)
    tot=collections.Counter()
    for s in S:
        a=float(s[9] or 0)
        if s[6] not in('*',''):o=occ(s)
        else:
            c=by.get(s[12]) or (sum(by.values(),collections.Counter()))
            o=c.most_common(1)[0][0] if c else (1 if s[1]=='Residential' else 6)
        tot[o]+=a
    mix=';'.join(f'{k}:{round(v)}' for k,v in sorted(tot.items()) if v>0)
    if box(r):
        nonres=sum(v for k,v in tot.items() if 3<=k<=5);allk=sum(v for k,v in tot.items() if 1<=k<=5)
        if len(tot)>1 and sum(1 for k in tot if tot[k]>0)>1:mixed+=1
    r[13]=mix or r[13]
    if tot:
        o=tot.most_common(1)[0][0]
        if o!=r[10]:chg+=1
        r[10]=o
print('main occ changed',chg,'downtown mixed',mixed)
with open('/home/claude/build/parcels.json','w') as f:
    f.write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in data)+'\n]\n')
