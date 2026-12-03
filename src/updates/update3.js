const fs=require('fs'),vm=require('vm');
const txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
D.INTERESTS=[
{id:"rec",e:"⚽",l:"Sports & recreation",s:"soccer fields, tennis courts, baseball diamonds, pools",k:["tennis","courts","sports","field","recreation","pool","basketball","soccer","baseball","asphalt field"],c:["park","recreation"],g:"parks"},
{id:"parks",e:"🌳",l:"Parks & open space",s:"parks, trees, playgrounds, dog runs",k:["park","trees","playground","dog","greenway","open space"],c:["park","beautification","waterfront"],g:"parks"},
{id:"streets",e:"🚦",l:"Streets & transportation",s:"bike lanes, buses, subways, traffic safety",k:["bike","streets","transit","bus","traffic","parking","pedestrian","bridge","carshare","deliveries"],c:["transport","streets","street"],g:"transport"},
{id:"housing",e:"🏠",l:"Housing",s:"affordable homes, rent, tenants",k:["housing","tenants","affordable","homes"],c:["housing"],g:"landuse"},
{id:"build",e:"🏗️",l:"Development & zoning",s:"new buildings, rezonings, landmarks",k:["rezoning","zoning","development","landmarks","building"],c:["land use","zoning","landmarks","planning"],g:"landuse"},
{id:"env",e:"🌿",l:"Environment",s:"flooding, pollution, waterfront, climate",k:["flooding","pollution","climate","superfund","newtown creek","emissions","resiliency","waterfront","energy storage"],c:["environment","sanitation","resiliency","climate"],g:"parks"},
{id:"safety",e:"🚨",l:"Public safety",s:"police, nightlife, quality of life",k:["police","precinct","safety","quality of life","liquor license","noise"],c:["safety","licensing","sla"],g:"safety"},
{id:"kids",e:"🏫",l:"Education & youth",s:"schools, libraries, youth programs",k:["schools","youth","libraries"],c:["youth","education","school","libraries"],g:"services"},
{id:"health",e:"🩺",l:"Health & seniors",s:"health care, older adults, social services",k:["seniors","health","social services","veterans","mental health","aging"],c:["aging","senior","health","human services","veterans"],g:"services"},
{id:"biz",e:"💼",l:"Local business & jobs",s:"small business, industry, street vendors",k:["jobs","industrial","business","vendors"],c:["economic","business"],g:"landuse"}];
const E={mcf:["🎾","🌳"],bip:["🌿","🌳"],lot3021970003:["🏠","🏗️"],ibz:["💼"],pct90:["🚨"],pct94:["🚨"],lot3070920020:["🏠","🏗️"],lot3068920016:["🌿"],lot3069430163:["🏗️"],lot1005560020:["🏗️"]};
D.MEETINGS.forEach(m=>(m.subj||[]).forEach(s=>{for(const k of s.shapes){if(E[k]){s.e=E[k];break}}if(!s.e)console.log('no emoji',s.label)}));
const j=x=>JSON.stringify(x);
let head=txt.slice(0,txt.indexOf('const UPDATED')).replace('subj?:[{label, shapes:[keys of SHAPES], context?:[keys], area?:true}]','subj?:[{label, shapes:[keys of SHAPES], e:[1-2 emoji for the place, e.g. "🎾","🌳"], area?:true}]');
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
