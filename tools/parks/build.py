# Builds src/parks.json from NYC Parks Properties (NYC Open Data enfh-gkve).
# Usage: python3 tools/parks/build.py all.json   (all.json from the Socrata export, see README.md)
import json,sys,math,warnings
warnings.filterwarnings('ignore',category=DeprecationWarning)
from shapely.geometry import shape,Polygon,MultiPolygon
from shapely.ops import transform
KEEP={'Flagship Park','Community Park','Neighborhood Park','Playground','Jointly Operated Playground',
      'Recreational Field/Courts','Nature Area','Garden','Waterfront Facility','Historic House Park',
      'Managed Sites','Mall','Triangle/Plaza'}   # not Strip, Parkway, Cemetery, Lot, Undeveloped, Operations, Buildings
K=math.cos(40.7*math.pi/180)
toM=lambda x,y,z=None:((x+74.26)*K*111320,(y-40.5)*110574)
toLL=lambda x,y,z=None:(x/(K*111320)-74.26,y/110574+40.5)
TOL=float(sys.argv[2]) if len(sys.argv)>2 else 4.0   # metres
MIN=float(sys.argv[3]) if len(sys.argv)>3 else 150.0 # m², smaller pieces dropped
def enc(pts):
    o=[];px=py=0
    for lon,lat in pts:
        X=round(lon*1e5);Y=round(lat*1e5)
        if o and X==px and Y==py:continue
        o+=[X-px,Y-py];px,py=X,Y
    return ','.join(map(str,o))
out=[]
for r in json.load(open(sys.argv[1])):
    if r.get('typecategory') not in KEEP or r.get('retired'):continue
    g=transform(toM,shape(r['multipolygon'])).buffer(0).simplify(TOL,preserve_topology=True)
    ps=[g] if isinstance(g,Polygon) else list(getattr(g,'geoms',[]))
    rings=[]
    for p in ps:
        if not isinstance(p,Polygon) or p.area<MIN:continue
        rings.append(enc(transform(toLL,p.exterior).coords))
        for h in p.interiors:
            if Polygon(h).area>=MIN*4:rings.append(enc(transform(toLL,h).coords))
    if rings:out.append([r.get('signname') or '',round(float(r.get('acres') or 0),1),rings])
out.sort(key=lambda x:-x[1])
json.dump(out,open(sys.argv[4] if len(sys.argv)>4 else 'src/parks.json','w'),separators=(',',':'))
print(len(out),'parks')
