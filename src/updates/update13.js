const fs=require('fs'),vm=require('vm');let txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,JOIN,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
const O=[40.8098,-73.9481],B="https://cbmanhattan.cityofnewyork.us/cb10/event/";
const mk=(d,t,title,h,cat,kw,tags,sum,place,url)=>({st:"posted",h,cb:110,d,t,title,cat,place:place||"CB10 District Office, 4th Floor",addr:place&&place.startsWith("Online")?"215 West 125th St":"215 West 125th St",ll:O,items:[place?"Location from the board's event listing":"No room listed; check with the board office (212-749-3105)","Agenda not posted yet"],sum,kw,tags,src:url});
const N=[
mk("2026-12-08","6:30 PM","Transportation, Landmarks and Historic Preservation Committee","Streets and historic buildings: agenda not posted yet","transport",["streets","historic buildings"],["transportation","streets","landmarks","historic","central harlem"],["Streets, transit and historic buildings in Central Harlem; agenda to be posted"],"CB10 District Office, 4th Floor",B+"committee-meeting-transportation-landmarks-and-historic-preservation-15-5-2-2-2-3-2-2-2/2026-12-08/"),
mk("2026-12-09","6:30 PM","Parks & Recreation Committee","Parks and recreation: agenda not posted yet","parks",["parks"],["parks","recreation","green infrastructure","central harlem"],["Upkeep, access and plans for Central Harlem's parks and play spaces; agenda to be posted"],null,B+"parks-recreation-committee-3-3-3-2/2026-12-09/"),
mk("2026-12-10","6:30 PM","Economic Development, Technologies and Communications Committee","Local business and jobs: agenda not posted yet","econ",["jobs"],["economic development","business","jobs","technology"],["Local business, jobs and technology in Central Harlem; agenda to be posted"],"CB10 District Office, 4th Floor",B+"committee-meeting-economic-development-technologies-and-communications-14-9/2026-12-10/"),
mk("2026-12-14","6:30 PM","Arts and Culture Committee","Arts and culture: agenda not posted yet","services",["public space"],["arts","culture","heritage","central harlem"],["Community arts, culture and heritage programs; agenda to be posted"],null,B+"committee-meeting-arts-and-culture-14-2-6-2-3/2026-12-14/"),
mk("2026-12-15","6:30 PM","Education, Youth and Libraries Committee","Schools, youth and libraries: agenda not posted yet","youth",["schools","youth","libraries"],["schools","education","youth","libraries"],["Schools, youth programs and libraries; agenda to be posted"],null,"https://cbmanhattan.cityofnewyork.us/cb10/event/committee-meeting-education-youth-libraries-03-21-23-5-6/"),
mk("2026-12-16","6:30 PM","Public Safety Committee","Police and safety: agenda not posted yet","safety",["police","safety"],["public safety","police","crime"],["Police and neighborhood safety; agenda to be posted"],"CB10 District Office, 4th Floor",B+"committee-meeting-public-safety-18-2-5/2026-12-16/"),
mk("2026-12-17","10:00 AM","Senior Task Force","Issues for older residents: agenda not posted yet","human",["seniors"],["seniors","aging"],["Needs and concerns of older residents; agenda to be posted"],null,B+"juneteenth-2-4/2026-12-17/"),
mk("2026-12-17","6:30 PM","Land Use & Housing Committee","New buildings and housing: agenda not posted yet","landuse",["new buildings","housing"],["land use","zoning","housing","new buildings"],["New buildings and housing in Central Harlem; agenda to be posted"],null,B+"committee-meeting-land-use-16-2-2-2/2026-12-17/"),
mk("2026-12-21","6:30 PM","Health and Human Services Committee","Health and social services: agenda not posted yet","human",["social services"],["health","human services","mental health"],["Health, mental health and social services; agenda to be posted"],null,B+"committee-meeting-health-and-human-services-10-2-2-2-2-2/2026-12-21/"),
mk("2026-12-23","6:30 PM","Executive Committee","Board leadership business","board",["budget"],["executive committee"],["Board officers and committee chairs plan upcoming business"],"Online (Zoom)",B+"committee-meeting-executive-2023-02-28-5-3-2-2/2026-12-23/"),
mk("2026-12-28","6:30 PM","Government & Budget Committee","District budget priorities: agenda not posted yet","board",["budget"],["budget","government"],["The board's budget requests to the city; agenda to be posted"],"CB10 District Office, 4th Floor",B+"committee-meeting-housing-17-6-2-3-4-2-2/2026-12-28/")];
N.find(m=>m.d==="2026-12-21").items.push("The listing shows 6:30 AM to 8:30 PM; 6:30 PM is likely, confirm");
N.forEach(m=>{if(m.place==="CB10 District Office, 4th Floor"&&!m.items[0].startsWith("Location"))m.items[0]="Location from the board's event listing"});
D.MEETINGS=[...D.MEETINGS,...N].sort((a,b)=>a.d.localeCompare(b.d)||a.t.localeCompare(b.t)||a.cb-b.cb);
const miss=N.flatMap(m=>m.kw).filter(k=>!D.KW[k]);if(miss.length)console.log("MISSING",miss);
const j=x=>JSON.stringify(x);const head=txt.slice(0,txt.indexOf('const UPDATED'));
fs.writeFileSync('data.js',head+`const UPDATED=${j(D.UPDATED)};
const JOIN=${j(D.JOIN)};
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
`);console.log(D.MEETINGS.length);
