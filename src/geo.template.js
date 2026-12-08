// District outlines and streets. Built into ../geo.js by build.py.
const DEC5=s=>{const v=s.split(",").map(Number),o=[];let x=0,y=0;for(let i=0;i<v.length;i+=2){x+=v[i];y+=v[i+1];o.push([x/1e5,y/1e5])}return o};
// Community districts: NYC DCP via NYC Open Data (5crt-au7u), simplified with shared borders kept identical, 1e-5 degree precision.
const CD=Object.fromEntries(Object.entries(__CDE__).map(([k,r])=>[k,r.map(DEC5)]));
// Streets: NYC street centerline (CSCL, NYC Open Data), 1e-5 degree precision.
const STREETS=__STE__.flatMap(([n,t,p])=>p.map(s=>[n,t,DEC5(s)]));
// Parks: NYC Parks Properties (NYC Open Data enfh-gkve), built by tools/parks/build.py. [name, acres, rings].
const PARKS=__PKE__.map(([n,a,r])=>[n,a,r.map(DEC5)]);
