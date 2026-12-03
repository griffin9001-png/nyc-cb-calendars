const fs=require('fs'),vm=require('vm');
const txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
D.INTERESTS=[
{id:"rec",e:"⚽",l:"Sports & recreation",s:"soccer fields, tennis courts, baseball diamonds, pools",k:["tennis","courts","sports","field","recreation","pool","basketball","soccer","baseball","asphalt field"],c:["park","recreation"],g:"parks"},
{id:"parks",e:"🌳",l:"Parks & playgrounds",s:"parks, trees, playgrounds, dog runs",k:["park","trees","playground","dog","greenway","open space","public space"],c:["park","beautification","waterfront"],g:"parks"},
{id:"streets",e:"🚦",l:"Getting around",s:"bike lanes, buses, subways, crosswalks, parking",k:["bike","streets","transit","bus","traffic","parking","pedestrian","bridge","carshare","deliveries"],c:["transport","streets","street"],g:"transport"},
{id:"housing",e:"🏠",l:"Housing & rent",s:"affordable apartments, rent, tenant rights",k:["housing","tenants","affordable","homes","apartments"],c:["housing"],g:"landuse"},
{id:"build",e:"🏗️",l:"New buildings",s:"what gets built near you, and how tall",k:["rezoning","zoning","development","building","new buildings","construction","development rights"],c:["land use","zoning","planning","ulurp"],g:"landuse"},
{id:"historic",e:"🏛️",l:"Historic buildings",s:"protecting older buildings, changes to their look",k:["landmarks","historic","preservation","historic district","facade","storefront"],c:["landmarks","preservation"],g:"landuse"},
{id:"env",e:"🌿",l:"Environment",s:"flooding, pollution, clean energy, the waterfront",k:["flooding","pollution","climate","superfund","newtown creek","emissions","resiliency","waterfront","energy storage","battery"],c:["environment","sanitation","resiliency","climate"],g:"parks"},
{id:"safety",e:"🚨",l:"Safety & nightlife",s:"police, bars, noise",k:["police","precinct","safety","quality of life","liquor license","noise","nightlife","bars"],c:["safety","licensing","sla"],g:"safety"},
{id:"kids",e:"🏫",l:"Schools & kids",s:"schools, libraries, after-school programs",k:["schools","youth","libraries","kids"],c:["youth","education","school","libraries"],g:"services"},
{id:"health",e:"🩺",l:"Health & seniors",s:"health care, older New Yorkers, help for families",k:["seniors","health","social services","veterans","mental health","aging","shelters"],c:["aging","senior","health","human services","veterans"],g:"services"},
{id:"biz",e:"💼",l:"Local shops & jobs",s:"small businesses, factories and warehouses, street vendors",k:["jobs","industrial","business","vendors","warehouse"],c:["economic","business"],g:"landuse"}];
D.CATS.board.l="Full board meetings";D.CATS.landuse.l="Buildings, housing & business";D.CATS.safety.l="Safety & nightlife";D.CATS.services.l="Schools, health & social services";
const RN={"rezoning":"new buildings","landmarks":"historic buildings","planning":"neighborhood plans","quality of life":"noise & nightlife","full board":"full board meeting","policing":"police"};
const KW={};for(const[k,v]of Object.entries(D.KW))KW[RN[k]||k]=v;D.KW=KW;
Object.assign(D.SYN,{"new buildings":["development","rezoning","building"],"historic":["landmarks","historic"],"nightlife":["liquor license","noise"],"bars":["liquor license","noise & nightlife"],"noise":["quality of life","liquor license","noise & nightlife"]});
const SUM={"667 Kent Ave rezoning for new housing (developer and HPD to present)":"Plan to allow new housing at 667 Kent Ave (developer and the city housing agency to present)",
"Zoning, landmarks and housing applications":"Proposed new buildings, changes to historic buildings, and housing",
"Landmarks, zoning and housing applications":"Proposed new buildings, changes to historic buildings, and housing",
"Land use and rezoning applications":"Proposals for new buildings and changes to what can be built",
"Rezoning at 1900 Shore Pkwy":"Request to allow industrial use on more of 1900 Shore Pkwy",
"Carshare spots and off-hour truck deliveries (DOT)":"Carshare parking spots and nighttime truck deliveries (city transportation department)",
"Zoning and housing applications; agenda to be posted":"Proposed new buildings and housing; agenda to be posted",
"Zoning and housing applications":"Proposed new buildings and housing",
"Transfer of development rights at 62-64 Third Ave":"Request to build bigger at 62-64 Third Ave by buying unused space from a neighboring lot",
"Public hearing on the 1900 Shore Pkwy rezoning":"Public hearing on allowing industrial use on more of 1900 Shore Pkwy",
"Industrial jobs zone for Greenpoint-Williamsburg (City Planning)":"Future of Greenpoint-Williamsburg's factory and warehouse zone (City Planning)"};
const HEAD={"Three proposals: a 12-story building on 86th St, a battery storage site and a Shore Pkwy rezoning":"Three proposals: a 12-story building on 86th St, a battery storage site and industrial use on Shore Pkwy",
"A bigger building at 62-64 Third Ave using transferred development rights":"A request to build bigger at 62-64 Third Ave",
"Public hearing on rezoning part of 1900 Shore Pkwy":"Public hearing: should part of 1900 Shore Pkwy allow industrial use?"};
const WHY={"DOT presents its plans; the committee decides whether to support them before they move ahead.":"The city's transportation department presents its plans; the committee decides whether to support them before they move ahead.",
"The full board hears the public, then weighs in on extending a manufacturing zone toward nearby homes.":"The full board hears from the public, then weighs in on letting industrial uses move closer to nearby homes.",
"The committee reviews a request to move unused building rights onto this East Village site and change its size limits.":"The owner wants to buy unused building space from a neighboring lot so the new building can be larger than normally allowed here."};
const LBL={"667 Kent Ave & 25-27 Hooper St, proposed rezoning":"667 Kent Ave & 25-27 Hooper St, proposed new housing",
"Greenpoint-Williamsburg Industrial Business Zone":"Greenpoint-Williamsburg factory and warehouse zone",
"2601 86th St, proposed rezoning":"2601 86th St, proposed 12-story building",
"1900 Shore Pkwy, proposed rezoning (part of these lots)":"1900 Shore Pkwy, proposed industrial use (part of these lots)",
"62-64 Third Ave, proposed development":"62-64 Third Ave, proposed larger building"};
const used=new Set();const hit=(map,x)=>{if(map[x]!==undefined){used.add(x);return map[x]}return x};
for(const m of D.MEETINGS){m.sum=m.sum.map(x=>hit(SUM,x));m.kw=m.kw.map(x=>RN[x]||x);
 if(m.plain){m.plain.head=hit(HEAD,m.plain.head);m.plain.why=hit(WHY,m.plain.why)}
 (m.subj||[]).forEach(s=>s.label=hit(LBL,s.label));
 m.items=m.items.map(x=>x.replace("Covers zoning, variances, landmarks, housing, DOB, DCP, HPD and LPC matters.","Covers new buildings, historic buildings, housing and related city agency reviews."));
 m.tags=[...new Set([...m.tags,...m.kw])];}
for(const map of[SUM,HEAD,WHY,LBL])for(const k in map)if(!used.has(k))console.log('UNUSED',k);
const j=x=>JSON.stringify(x);
let head=txt.slice(0,txt.indexOf('const UPDATED')).replace('Brooklyn community board meetings','NYC community board meetings');
fs.writeFileSync('data.js',head+`const UPDATED=${j(D.UPDATED)};
const BOARDS=${j(D.BOARDS)};
const CATS=${j(D.CATS)};
const GRP=${j(D.GRP)};
const STAGES=${j(D.STAGES)};
const INTERESTS=${j(D.INTERESTS)};
const KW=${j(D.KW)};
const SYN=${j(D.SYN)};
const ZIPS=${j(D.ZIPS)};
const SHAPES=${j(D.SHAPES)};
const MEETINGS=[
${D.MEETINGS.map(j).join(",\n")}
];
`);console.log('ok');
