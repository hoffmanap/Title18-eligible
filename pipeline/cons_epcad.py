"""Adds construction class (col 20) and exterior-wall codes (col 21) to parcels.json from the EPCAD improvements export.
Construction class is the third letter of the EPCAD commercial class code (Marshall & Swift-style):
 A steel frame/fireproof, B reinforced concrete/structural, C masonry, D wood frame, S metal.
 R = residential class (no construction class; wall finish code only), H = manufactured home, U = no class on file."""
import json,collections
GR={'MAIN AREA','MAIN','MAIN-GROUND FLOOR','ADDITION','ADDITION TO MAIN'};UP={'MAIN-UPPER FLOOR','UPPER FLOOR AREA'}
BS={'BASEMENT (FINISHED)','BASEMENT (UNFINISHED)'};MZ=('MEZZANINE',)
seg=collections.defaultdict(lambda:collections.defaultdict(list))
for l in open('/mnt/user-data/uploads/Improvements2027Dump.txt',encoding='latin-1'):
    r=[x.strip() for x in l.rstrip('\r\n').split('~')]
    if len(r)<14:continue
    d=r[5]
    if d in GR or d in UP or d in BS or d.startswith(MZ):seg[r[11]][r[12]].append(r)
def klass(r):
    cd=r[6]
    if len(cd)==4 and cd[2] in 'ABCDS':return cd[2]
    if r[1]=='Mobile Home' or (len(cd)==3 and cd[-1]=='A' and cd[:2].isdigit()):return 'H'
    if len(cd)==2 and cd[0] in 'RM' and cd[1].isdigit():return 'R'
    return None
data=json.load(open('/home/claude/build/parcels.json'));cnt=collections.Counter()
for r in data:
    del r[20:]
    r+=['U','']
    if r[18]!=1:continue
    B=seg.get(str(r[19]))
    if not B:continue
    best=None
    for k,S in B.items():
        gross=sum(float(s[9] or 0) for s in S)
        if best is None or gross>best[0]:best=(gross,S)
    S=best[1];kc=collections.Counter();wc=collections.Counter()
    for s in S:
        a=float(s[9] or 0)
        if s[5] in GR:
            c=klass(s)
            if c:kc[c]+=a
            for t in s[7].replace(' ','').split(','):
                if t:wc[t]+=a
    if not kc:
        for s in S:
            c=klass(s)
            if c:kc[c]+=float(s[9] or 0)
    if kc:r[20]=kc.most_common(1)[0][0]
    r[21]=','.join(t for t,_ in wc.most_common(2))
    cnt[r[20]]+=1
print(cnt)
with open('/home/claude/build/parcels.json','w') as f:
    f.write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in data)+'\n]\n')
# downtown box + fits summary
box=lambda r:-106.505<r[6]<-106.470 and 31.750<r[7]<31.770
print('downtown buildings by class:',collections.Counter(r[20] for r in data if box(r) and r[8]>0))
print('citywide improved sized by class:',collections.Counter(r[20] for r in data if r[8]>0))
