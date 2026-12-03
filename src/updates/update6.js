const fs=require('fs'),vm=require('vm');const txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
const by=Object.fromEntries(D.INTERESTS.map(i=>[i.id,i]));
by.safety=Object.assign(by.safety,{e:"🚨",l:"Public safety",s:"police, crime, emergency services",k:["police","precinct","nypd","crime","safety","corrections","fire","emergency"],c:["safety"],g:"safety"});
const bars={id:"bars",e:"🍽️",l:"Bars & restaurants",s:"liquor licenses, outdoor dining, late-night noise",k:["liquor license","bars","restaurants","outdoor dining","nightlife","noise","sidewalk cafe"],c:["licens","sla"],g:"landuse"};
const arts={id:"arts",e:"🎭",l:"Arts & culture",s:"museums, theaters, public art, street fairs",k:["culture","arts","museum","theater","public art","street fairs","festival"],c:["cultur","arts"],g:"services"};
by.biz.k.push("cannabis","dispensary","shops","permits");
Object.assign(by.health,{l:"Health & social services",s:"health care, senior centers, shelters, food pantries"});
by.env.s="flooding, pollution, clean energy, climate";
D.INTERESTS=["rec","parks","streets","housing","build","historic","env","clean","safety","bars","biz","arts","kids","health"].map(id=>({bars,arts})[id]||by[id]);
D.CATS.safety.l="Public safety";
const KW={};for(const[k,v]of Object.entries(D.KW))if(k!="noise & nightlife")KW[k]=v;KW["bars & restaurants"]="#e8a200";KW["business licenses"]="#e8a200";D.KW=KW;
D.SYN.bars=["liquor license","bars & restaurants"];D.SYN.noise=["quality of life","liquor license"];D.SYN.nightlife=["liquor license","bars"];D.SYN.restaurants=["liquor license","outdoor dining"];D.SYN.cannabis=["dispensary","business licenses"];
for(const m of D.MEETINGS){
 const lic=/licens|sla/i.test(m.title);
 if(lic&&m.cat=="safety")m.cat="econ";
 m.kw=m.kw.map(k=>k=="noise & nightlife"?(/cannabis/i.test(m.title)?"business licenses":"bars & restaurants"):k);
 m.tags=m.tags.filter(t=>t!="noise & nightlife");m.tags=[...new Set([...m.tags,...m.kw])];}
const j=x=>JSON.stringify(x);const head=txt.slice(0,txt.indexOf('const UPDATED'));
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
`);
for(const i of D.INTERESTS){const n=D.MEETINGS.filter(m=>{const h=(m.tags.join(" ")+" "+m.sum.join(" ")+" "+m.items.join(" ")).toLowerCase();return i.k.some(w=>h.includes(w))||i.c.some(w=>m.title.toLowerCase().includes(w))});console.log(i.l,n.length,i.id=="safety"||i.id=="bars"?n.map(m=>m.cb+" "+m.title).join("; "):"")}
