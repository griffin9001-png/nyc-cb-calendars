import json,glob,re,math,sys,collections
from shapely.geometry import LineString,MultiLineString,Point
from shapely.ops import linemerge,unary_union
from shapely.strtree import STRtree
OLD=json.load(open(sys.argv[1]))
rows=[]
for f in sorted(glob.glob('part*.json')):rows+=json.load(open(f))
K=math.cos(40.7*math.pi/180)
def toM(lon,lat):return((lon+74.26)*K*111320,(lat-40.5)*110574)
def toLL(x,y):return(x/(K*111320)-74.26,y/110574+40.5)
AB={'AVENUE':'AVE','AV':'AVE','STREET':'ST','BOULEVARD':'BLVD','PARKWAY':'PKWY','EXPRESSWAY':'EXPY','EXPWY':'EXPY','EXPRESS':'EXPY','ROAD':'RD','PLACE':'PL','DRIVE':'DR','HIGHWAY':'HWY','HWY':'HWY','TUNNEL':'TUNL','BRIDGE':'BR','EAST':'E','WEST':'W','NORTH':'N','SOUTH':'S','SAINT':'ST','TERRACE':'TER','LANE':'LN','COURT':'CT','PLAZA':'PLZ','SQUARE':'SQ','TURNPIKE':'TPKE','CONCOURSE':'CONC','CRESCENT':'CRES','THRUWAY':'THWY','EXTENSION':'EXT','APPROACH':'APPR','CIRCLE':'CIR','FREEWAY':'FWY','AND':'','FT':'FORT','BRG':'BR','BRDG':'BR','PY':'PKWY','EP':'EXPY','SOUTHWEST':'SW','SOUTHEAST':'SE','NORTHWEST':'NW','NORTHEAST':'NE','BCH':'BEACH'}
def norm(s):
    s=s.upper().replace('&',' AND ')
    s=re.sub(r"[^A-Z0-9 ]"," ",s)
    w=[AB.get(x,x) for x in s.split()]
    w=[re.sub(r'^(\d+)(ST|ND|RD|TH)$',r'\1',x) for x in w if x]
    return re.sub(r'\bMC ','MC',' '.join(w))
segs=collections.defaultdict(list)
for r in rows:
    if r.get('status')!='2':continue
    g=r['the_geom']['coordinates']
    for part in g:
        ls=LineString([toM(*c) for c in part])
        for nm in {norm(r.get('full_street_name') or ''),norm(r.get('stname_label') or '')}:
            if nm:segs[nm].append(ls)
def dec(s):
    v=list(map(int,s.split(',')));o=[];x=y=0
    for i in range(0,len(v),2):x+=v[i];y+=v[i+1];o.append((x/1e4,y/1e4))
    return o
def enc(pts):
    o=[];px=py=0
    for lon,lat in pts:
        X=round(lon*1e5);Y=round(lat*1e5);o+= [X-px,Y-py];px,py=X,Y
    return ','.join(map(str,o))
ALIAS={'Marine Parkway - Gil Hodges Memorial Bridge and Approaches':['Marine Py-Gil Hodges Memorial Brg'],'Ed Koch - Queensboro Bridge and Approaches':['Ed Koch Queensboro Brg'],'Robert F Kennedy (Triborough) Bridge and Approaches':['Robert F Kennedy Brg'],'Southern Parkway (Belt Parkway)':['Belt Pkwy'],'Verrazano Bridge and Approaches':['Verrazzano Brg'],'Outerbridge Crossing and Approaches':['Outerbridge Crossing','Outerbridge Crossing Brg'],'Dr. Martin Luther King Jr. Expressway (Willowbrook Parkway)':['Dr M L King Jr Expy'],'Drumgoole Boulevard':['Drumgoole Rd E','Drumgoole Rd W'],'Arthur V. Sheridan Expressway':['Sheridan Blvd'],'Dr M L King Jr Boulevard':['Dr M L King Jr Blvd','University Ave'],'Joe DiMaggio Highway (West Side Highway)':['West St','Henry Hudson Pkwy'],'TransManhattan Expressway':['Cross Bronx Expy','Trans Manhattan Expy'],'Richmond Pkwy':['Korean War Veterans Pkwy'],'Richmond Town Road':['Richmond Rd'],'7 Avenue':['7 Ave S','Adam Clayton Powell Jr Blvd'],'8 Avenue':['Frederick Douglass Blvd','Central Park W'],'West 59 Street':['Central Park S'],'30 Street':['30 St','W 30 St','E 30 St']}
STRICT={'Joe DiMaggio Highway (West Side Highway)':['12 Ave']}
out=[];miss=[];stats=[0,0]
for name,hwy,polys in OLD:
    old=[LineString([toM(*p) for p in dec(s)]) for s in polys]
    alts={name};m0=re.match(r'(.*?)\s*\((.*?)\)\s*(.*)',name)
    if m0:alts|={(m0.group(1)+' '+m0.group(3)).strip(),m0.group(2),(m0.group(2)+' '+m0.group(3)).strip()}
    for a in list(alts):
        a2=re.sub(r'\s+and Approaches$','',a,flags=re.I);alts.add(a2)
        for p in re.split(r'\s+-\s+|/',a2):alts.add(p.strip())
    alts|=set(ALIAS.get(name,[]))
    cand=[];seen=set()
    for a in alts:
        k=norm(a)
        if k in seen:continue
        seen.add(k);cand+=segs.get(k,[])
    if not cand:miss.append(name);out.append([name,hwy,polys,'OLD']);continue
    zone=unary_union([o.buffer(120) for o in old])
    # bridge gaps between pieces of the same street (up to 1.5 km)
    for i in range(len(old)):
        for j in range(i+1,len(old)):
            a,b=old[i],old[j];ends=[(Point(a.coords[p]),Point(b.coords[q])) for p in (0,-1) for q in (0,-1)]
            pa,pb=min(ends,key=lambda e:e[0].distance(e[1]))
            if pa.distance(pb)<1500:zone=zone.union(LineString([pa,pb]).buffer(120))
    # connected components of same-name segments (shared endpoints within 3 m)
    par=list(range(len(cand)))
    def f(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    E=[];own=[]
    for i,c in enumerate(cand):
        for k in (0,-1):E.append(Point(c.coords[k]));own.append(i)
    tr=STRtree(E)
    for j,pt in enumerate(E):
        for k in tr.query(pt.buffer(3)):
            if E[k].distance(pt)<3:par[f(own[j])]=f(own[k])
    comp=collections.defaultdict(list)
    for i in range(len(cand)):comp[f(i)].append(cand[i])
    sel=[c for c in cand if c.intersects(zone) and c.intersection(zone).length>=0.5*c.length];_ids={id(c) for c in sel}
    for a in STRICT.get(name,[]):
        sel+=[c for c in segs.get(norm(a),[]) if c.intersects(zone) and c.intersection(zone).length>=0.5*c.length]
    for cs in comp.values():
        inside=sum(c.intersection(zone).length for c in cs if c.intersects(zone))
        if inside>=min(150,0.4*sum(o.length for o in old)):sel+=[c for c in cs if id(c) not in _ids];_ids|={id(c) for c in cs}
    for _ in range(4):
        ids={id(x) for x in sel};ends=[Point(x.coords[i]) for x in sel for i in (0,-1)]
        from shapely.strtree import STRtree as _T
        if not ends:break
        tr=_T(ends);add=[]
        for c in cand:
            if id(c) in ids or c.length>600:continue
            a0=Point(c.coords[0]);a1=Point(c.coords[-1])
            if any(ends[k].distance(a0)<2 for k in tr.query(a0.buffer(2))) and any(ends[k].distance(a1)<2 for k in tr.query(a1.buffer(2))):add.append(c)
        if not add:break
        sel+=add
    if not sel:miss.append(name+' (no overlap)');out.append([name,hwy,polys,'OLD']);continue
    u=unary_union(sel)
    m=u if isinstance(u,LineString) else linemerge(u)
    lines=list(m.geoms) if isinstance(m,MultiLineString) else [m]
    lines.sort(key=lambda l:-l.length);kept=[];cov=None
    for l in lines:
        if cov is not None and l.intersection(cov).length>0.8*l.length:continue
        kept.append(l);cov=l.buffer(55) if cov is None else cov.union(l.buffer(55))
    # close small gaps: join piece ends of this street that sit within 60 m of each other
    ends=[(i,Point(l.coords[k])) for i,l in enumerate(kept) for k in (0,-1)]
    allu=unary_union(kept);bridges=[]
    for a_ in range(len(ends)):
        i,p=ends[a_]
        if allu.distance(p)>=0 and sum(1 for l in kept if l.distance(p)<1)>1:continue
        best=None
        for b_ in range(len(ends)):
            j,q=ends[b_]
            if j==i:continue
            d=p.distance(q)
            if 1<d<60 and (best is None or d<best[0]):best=(d,q)
        if best:bridges.append(LineString([p,best[1]]))
    if bridges:
        u=linemerge(unary_union(kept+bridges));kept=list(u.geoms) if isinstance(u,MultiLineString) else [u]
    lines=[l.simplify(2.5) for l in kept]
    stats[0]+=sum(len(p) for p in polys);stats[1]+=len(lines)
    out.append([name,hwy,[enc([toLL(*c) for c in l.coords]) for l in lines],'NEW'])
print('unmatched',len(miss),miss[:40])
print('pieces old',sum(len(x[2]) for x in OLD),'new',sum(len(x[2]) for x in out))
# old polylines that stay old need re-encoding at 1e5
final=[]
for name,hwy,ps,k in out:
    if k=='OLD':ps=[enc(dec(s)) for s in ps]
    final.append([name,hwy,ps])
json.dump(final,open(sys.argv[2],'w'),separators=(',',':'))
