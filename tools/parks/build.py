# Builds src/parks.json from NYC Parks Properties (NYC Open Data enfh-gkve) plus NY State Parks in the city.
# Usage: python3 tools/parks/build.py all.json state.geojson [tol_m] [min_piece_m2] [out]   (see README.md)
import json,sys,math,warnings
warnings.filterwarnings('ignore',category=DeprecationWarning)
from shapely.geometry import shape,Polygon,MultiPolygon
from shapely.ops import transform
# Substantive parks only: no gardens, triangles, plazas, malls, medians, schoolyards (jointly operated
# playgrounds), cemeteries, lots or buildings, and nothing under MIN_ACRES. Keeps McCarren, McGolrick,
# Grand Ferry, Transmitter, Bushwick Inlet; drops pocket greens.
KEEP={'Flagship Park','Community Park','Neighborhood Park','Playground','Recreational Field/Courts',
      'Nature Area','Waterfront Facility','Historic House Park','Managed Sites'}
MIN_ACRES=1.5
K=math.cos(40.7*math.pi/180)
toM=lambda x,y,z=None:((x+74.26)*K*111320,(y-40.5)*110574)
toLL=lambda x,y,z=None:(x/(K*111320)-74.26,y/110574+40.5)
TOL=float(sys.argv[3]) if len(sys.argv)>3 else 4.0   # metres
MIN=float(sys.argv[4]) if len(sys.argv)>4 else 150.0 # m², smaller pieces dropped
def enc(pts):
    o=[];px=py=0
    for lon,lat in pts:
        X=round(lon*1e5);Y=round(lat*1e5)
        if o and X==px and Y==py:continue
        o+=[X-px,Y-py];px,py=X,Y
    return ','.join(map(str,o))
def dec(s):
    v=list(map(int,s.split(',')));o=[];x=y=0
    for i in range(0,len(v),2):x+=v[i];y+=v[i+1];o.append((x/1e5,y/1e5))
    return o
# Land: union of the community district shapes, which follow the shoreline and piers. State park
# boundaries (Hudson River Park above all) run out to the pierhead line, so they are clipped to it.
import os
from shapely.ops import unary_union
CD=json.load(open(os.path.join(os.path.dirname(__file__),'..','..','src','cd_dcp.json')))
LAND=unary_union([transform(toM,Polygon(dec(r))).buffer(0) for rs in CD.values() for r in rs if len(dec(r))>=3]).buffer(1)
def add(name,acres,geom,clip=False):
    g=transform(toM,shape(geom)).buffer(0)
    if clip:g=g.intersection(LAND)
    g=g.simplify(TOL,preserve_topology=True)
    ps=[g] if isinstance(g,Polygon) else list(getattr(g,'geoms',[]))
    rings=[]
    for p in ps:
        if not isinstance(p,Polygon) or p.area<MIN:continue
        rings.append(enc(transform(toLL,p.exterior).coords))
        for h in p.interiors:
            if Polygon(h).area>=MIN*4:rings.append(enc(transform(toLL,h).coords))
    if rings:out.append([name,round(acres,1),rings])
out=[]
for r in json.load(open(sys.argv[1])):
    a=float(r.get('acres') or 0)
    if r.get('typecategory') in KEEP and not r.get('retired') and a>=MIN_ACRES:add(r.get('signname') or '',a,r['multipolygon'])
# NY State Parks (NYS OPRHP "NY State Park Properties"): Marsha P. Johnson, Gantry Plaza, Shirley Chisholm,
# Hudson River Park, Riverbank, Roberto Clemente, Bayswater Point, Four Freedoms, Clay Pit Ponds.
for f in json.load(open(sys.argv[2]))['features']:
    q=f['properties']
    if q.get('Region_ID')!='12' or 'Aqueduct' in (q.get('Facility_Name') or ''):continue
    add(' '.join((q.get('Facility_Label') or q['Facility_Name']).split()).replace(' Park Park',' Park'),float(q.get('Total_Acres') or 0),f['geometry'],clip=True)
out.sort(key=lambda x:-x[1])
json.dump(out,open(sys.argv[5] if len(sys.argv)>5 else 'src/parks.json','w'),separators=(',',':'))
print(len(out),'parks')
