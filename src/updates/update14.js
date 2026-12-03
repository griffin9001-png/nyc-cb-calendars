const fs=require('fs'),vm=require('vm');let txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,JOIN,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
const C4=[40.7598,-73.9917],C2=[40.7286,-73.9978],B10=[40.6257,-74.0226],B17=[40.6374,-73.9368];
const E4="https://cbmanhattan.cityofnewyork.us/cb4/events/",E10="https://cbbrooklyn.cityofnewyork.us/cb10/event/",E17="https://cbbrooklyn.cityofnewyork.us/cb17/event/";
const m=(o)=>Object.assign({st:"posted",items:["Agenda not posted yet"]},o);
const c4=(d,title,h,cat,kw,tags,sum,extra)=>m({h,cb:104,d,t:"6:30 PM",title,cat,place:"CB4 office, Suite 208 (in person or Zoom)",addr:"630 9th Ave",ll:C4,sum:[sum],kw,tags,src:E4+d+"/",items:extra||["Hybrid meeting; agenda not posted yet"]});
const N=[
c4("2026-12-09","Clinton/Hell's Kitchen Land Use Committee","Hell's Kitchen buildings and housing: agenda not posted yet","landuse",["new buildings","housing"],["land use","zoning","housing","hell's kitchen","clinton"],"New buildings and housing in Clinton and Hell's Kitchen; agenda to be posted"),
c4("2026-12-10","Waterfront, Parks & Environment Committee","Waterfront, parks and environment: agenda not posted yet","parks",["parks","waterfront"],["parks","waterfront","environment","hudson river park"],"Parks, the waterfront and the environment; agenda to be posted"),
c4("2026-12-14","Arts, Culture, Education & Schools Committee","Arts, culture and schools: agenda not posted yet","youth",["schools"],["arts","culture","schools","education"],"Arts, culture, education and schools; agenda to be posted"),
c4("2026-12-15","Chelsea Land Use Committee","Chelsea buildings and housing: agenda not posted yet","landuse",["new buildings","housing"],["land use","zoning","housing","chelsea"],"New buildings and housing in Chelsea; agenda to be posted"),
c4("2026-12-16","Transportation Planning Committee","Streets and transit: agenda not posted yet","transport",["streets","transit"],["transportation","streets","bike","bus","traffic"],"Streets, buses, bikes and traffic; agenda to be posted"),
c4("2026-12-17","Economic Development & Public Safety Committee","Local business and safety: agenda not posted yet","econ",["jobs","safety"],["economic development","business","public safety","police"],"Local business and public safety; agenda to be posted"),
c4("2026-12-28","Executive Committee","Board leadership business","board",["budget"],["executive committee"],"Board officers and committee chairs plan upcoming business"),
m({h:"Board leadership business",cb:102,d:"2026-12-15",t:"6:30 PM",title:"Executive Committee",cat:"board",place:"CB2 conference room + Zoom",addr:"3 Washington Square Village",ll:C2,items:["Approval of the prior month's minutes and other board business; registration required"],sum:["Board officers and committee chairs plan upcoming business"],kw:["budget"],tags:["executive committee"],src:"https://cbmanhattan.cityofnewyork.us/cb2/event/executive-valerie-de-la-rosa-chair-18/"}),
m({h:"Wine and beer license for a 64th St seafood market",cb:310,d:"2026-12-08",t:"7:00 PM",title:"Police and Public Safety Committee",cat:"econ",place:"CB10 office: room not listed (livestreamed on YouTube)",addr:"CB10 office: 8119 5th Ave",ll:B10,items:["Review of a new SLA wine, beer and cider license application: BK Seafood Market, 842 64th Street"],sum:["New wine, beer and cider license for BK Seafood Market at 842 64th St"],kw:["bars & restaurants","business licenses"],tags:["liquor license","wine and beer","police","public safety","bay ridge"],src:E10+"police-and-public-safety-committee-26/"}),
m({h:"Health of older residents in Bay Ridge and Dyker Heights",cb:310,d:"2026-12-10",t:"7:00 PM",title:"Older Adult Issues, Housing, Health and Welfare Committee",cat:"human",place:"CB10 office: room not listed (livestreamed on YouTube)",addr:"CB10 office: 8119 5th Ave",ll:B10,items:["Department of Health presentation of the CD10 Community Health Profiles, focused on hearing health and older adults"],sum:["The city health department presents local health data on hearing health and older adults"],kw:["seniors"],tags:["seniors","aging","health","hearing"],src:E10+"older-adult-issues-housing-health-and-welfare-committee-9/"}),
m({h:"Local business: agenda not posted yet",cb:317,d:"2026-12-15",t:"7:00 PM",title:"Commerce Committee",cat:"econ",place:"Online (Webex)",addr:"CB17 office: 4112 Farragut Rd",ll:B17,items:["Virtual meeting on Webex; link on the event page"],sum:["Local businesses and commercial strips; agenda to be posted"],kw:["jobs"],tags:["commerce","business","shops"],src:E17+"commerce-committee-meeting-9/2026-12-15/"}),
m({h:"Trash and water: agenda not posted yet",cb:317,d:"2026-12-21",t:"7:30 PM",title:"Sanitation/DEP Committee",cat:"services",place:"Online (Webex)",addr:"CB17 office: 4112 Farragut Rd",ll:B17,items:["Virtual meeting on Webex; link on the event page"],sum:["Trash pickup, street cleaning, sewers and water; agenda to be posted"],kw:["sanitation"],tags:["sanitation","trash","dep","water","sewers"],src:E17+"sanitation-dep-committee-meeting-3/2026-12-21/"}),
m({h:"Police and streets: agenda not posted yet",cb:317,d:"2026-12-23",t:"7:30 PM",title:"Public Safety/Transportation Committee",cat:"safety",place:"Online (Webex)",addr:"CB17 office: 4112 Farragut Rd",ll:B17,items:["Virtual meeting on Webex; link on the event page"],sum:["Police, safety, streets and transit; agenda to be posted"],kw:["police","streets"],tags:["public safety","police","transportation","streets"],src:E17+"public-safety-transportation-committee-meeting-7-2-2/2026-12-23/"}),
m({h:"Health and social services: agenda not posted yet",cb:317,d:"2026-12-28",t:"7:30 PM",title:"Social & Health Services Committee",cat:"human",place:"CB17 office: room not listed",addr:"CB17 office: 4112 Farragut Rd",ll:B17,items:["No location listed; check the event page"],sum:["Health and social services; agenda to be posted"],kw:["social services"],tags:["health","social services"],src:E17+"social-health-services-committee-meeting-3/2026-12-28/"})];
let ms=D.MEETINGS.filter(x=>!(x.cb===102&&x.d==="2026-12-07"&&/Street Activities/.test(x.title)));
const b8=ms.find(x=>x.cb===104&&x.d==="2026-12-08");if(b8){b8.place="CB4 office, Suite 208 (in person or Zoom)";b8.addr="630 9th Ave";b8.ll=C4;b8.src=E4+"2026-12-08/"}
D.MEETINGS=[...ms,...N].sort((a,b)=>a.d.localeCompare(b.d)||a.t.localeCompare(b.t)||a.cb-b.cb);
const miss=N.flatMap(x=>x.kw).filter(k=>!D.KW[k]);if(miss.length)console.log("MISSING",miss);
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
`);console.log(ms.length,D.MEETINGS.length);
