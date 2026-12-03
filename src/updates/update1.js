const fs=require('fs'),vm=require('vm');
const txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
const M=D.MEETINGS;const find=(cb,d,re)=>M.find(m=>m.cb===cb&&m.d===d&&re.test(m.title));
// new shapes
Object.assign(D.SHAPES,{"lot3068920016":["-7399299,4059409,-18,-18,-28,17,19,18,27,-17"],"lot3069430163":["-7399346,4058968,10,-21,-187,-87,8,10,24,10,-47,60,-80,-37,-23,-18,-28,-11,-32,-19,-10,13,222,103,41,-51,102,48"],"lot3069430242":["-7399780,4058829,0,6,69,33,10,-13,-79,-43,0,17"],"lot3069430427":["-7400047,4058667,0,43,267,125,0,-23,-3,-2,-234,-110,-3,-6,3,-29,7,-3,-4,-10,-12,-5,-10,2,-10,8,-1,10"]});
const BP="https://www.brooklynbp.nyc.gov/community-boards/";
// CB11 Dec 7 expand
let m=find(11,"2026-12-07",/Planning/);
m.items=["1900 Shore Pkwy rezoning (ULURP C260245 ZMK): extend the M1-1 manufacturing district about 25 feet to the southern property line","Battery energy storage project at 225 Bay 37th St (Orencia)","2601 86th St rezoning: zoning map and text amendments for a 12-story mixed-use building with about 165 homes, 50 affordable"];
m.sum=["New 12-story building at 2601 86th St: about 165 homes, 50 affordable","Battery storage site proposed at 225 Bay 37th St","Rezoning at 1900 Shore Pkwy"];
m.kw=["affordable housing","rezoning","housing"];m.tags.push("battery","energy storage","shore parkway","bay 37th street");
m.plain={head:"Three proposals: a 12-story building on 86th St, a battery storage site and a Shore Pkwy rezoning",why:"Developers present to the committee before the board takes a position. About 50 of the 165 new homes on 86th St would be affordable.",stage:"proposal"};
m.subj=[{label:"2601 86th St, proposed rezoning",shapes:["lot3070920020"]},{label:"225 Bay 37th St, proposed battery storage",shapes:["lot3068920016"]},{label:"1900 Shore Pkwy, proposed rezoning (part of these lots)",shapes:["lot3069430163","lot3069430242","lot3069430427"]}];
// CB11 Dec 10 general
M.push({cb:11,d:"2026-12-10",t:"7:00 PM",title:"General Meeting & Public Hearing",cat:"board",place:"Bensonhurst Center for Rehab and Healthcare",addr:"1740 84th St",ll:[40.6093,-74.0007],st:"posted",items:["Public hearing: 1900 Acquisition LLC zoning map amendment at 1900 Shore Pkwy (Block 6943, part of lots 163, 242, 427), extending the M1-1 district about 26 feet into land now zoned R4 and C3","Livestream on YouTube"],sum:["Public hearing on the 1900 Shore Pkwy rezoning","Full board meeting; public can speak"],kw:["rezoning","full board","public comment"],tags:["full board","public comment","rezoning","shore parkway"],src:"https://www.brooklyncb11.org/",
 plain:{head:"Public hearing on rezoning part of 1900 Shore Pkwy",why:"The full board hears the public, then weighs in on extending a manufacturing zone toward nearby homes.",stage:"vote"},subj:[{label:"1900 Shore Pkwy, proposed rezoning (part of these lots)",shapes:["lot3069430163","lot3069430242","lot3069430427"]}]});
// CB10 Dec 3 ZLU
M.push({cb:10,d:"2026-12-03",t:"7:00 PM",title:"Zoning & Land Use Committee",cat:"landuse",place:"See board calendar for location",addr:"CB10 office: 8119 5th Ave",ll:[40.6257,-74.0226],st:"posted",items:["Committee discussion of the Affordable Housing Fast Track program"],sum:["Discussion of the city's Affordable Housing Fast Track program"],kw:["affordable housing","housing"],tags:["housing","affordable housing","zoning"],src:"https://cbbrooklyn.cityofnewyork.us/cb10/calendar/",
 plain:{head:"How the city's Affordable Housing Fast Track would work in Bay Ridge",why:"The committee discusses a city program meant to speed up approvals for affordable housing.",stage:"update"}});
// CB14 board location
m=find(14,"2026-12-14",/Board/);m.place="East Midwood Jewish Center";m.addr="1625 Ocean Ave";m.ll=[40.626,-73.9595];
// CB16 updates
m=find(16,"2026-12-09",/Senior/);Object.assign(m,{d:"2026-12-11",t:"11:00 AM",place:"Tilden Older Adult Center",addr:"630 Mother Gaston Blvd",ll:[40.6612,-73.9087],items:["Topic: sexually transmitted diseases"],sum:["Health talk for older residents"]});
const cb16=(d,t,title,cat,place,addr,ll,sum,kw,tags)=>M.push({cb:16,d,t,title,cat,place,addr,ll,st:"posted",items:sum,sum,kw,tags,src:"https://www.nyc.gov/site/brooklyncb16/about/calendar.page"});
const off=[40.6633,-73.9104];
cb16("2026-12-09","6:30 PM","Community Resident Planning Work Group","landuse","Virtual (Webex)","CB16 office: 444 Thomas S. Boyland St",off,["Online via Webex"],["planning"],["planning","virtual"]);
cb16("2026-12-10","6:30 PM","City Services Planning Work Group","board","Virtual (Webex)","CB16 office: 444 Thomas S. Boyland St",off,["Online via Webex"],["planning"],["planning","city services","virtual"]);
cb16("2026-12-14","6:30 PM","Executive Board","board","Virtual (Webex)","CB16 office: 444 Thomas S. Boyland St",off,["Online via Webex"],["full board"],["executive","virtual"]);
cb16("2026-12-15","7:00 PM","CB16 Public Meeting","board","Brownsville Heritage House, 2nd Fl (enter on Dumont Ave) + Webex","581 Mother Gaston Blvd",[40.6655,-73.9089],["Monthly full board meeting; public can speak"],["full board","public comment"],["full board","public comment"]);
cb16("2026-12-16","6:30 PM","Veterans Affairs Committee","services","Virtual (Zoom)","CB16 office: 444 Thomas S. Boyland St",off,["Online via Zoom"],["social services"],["veterans","virtual"]);
// schedule-based board meetings from the Borough President's directory
const sch=(cb,d,t,place,addr,ll,note,src)=>M.push({cb,d,t,title:"Monthly Board Meeting",cat:"board",place,addr,ll,st:"schedule",items:[note],sum:["Monthly full board meeting",note],kw:["full board"],tags:["full board","public comment"],src:src||BP});
sch(2,"2026-12-16","6:00 PM","Location not posted yet","CB2 office: 350 Jay St",[40.6925,-73.9874],"Third-Wednesday slot per the borough directory");
sch(9,"2026-12-22","7:00 PM","Location not posted yet","CB9 office: 890 Nostrand Ave",[40.6688,-73.9506],"Fourth-Tuesday slot per the board's calendar page","https://www.nyc.gov/site/brooklyncb9/calendar/calendar.page");
sch(12,"2026-12-22","7:00 PM","Amico Senior Center (usual location)","5901 13th Ave",[40.6313,-73.9999],"Fourth-Tuesday slot per the board's site","https://www.nyc.gov/site/brooklyncb12/index.page");
// source / notes for existing schedule entries
m=find(3,"2026-12-07",/Board/);m.items=["First-Monday slot per the borough directory; last held Nov 2 at this location"];m.sum=["Monthly full board meeting","First-Monday slot per the borough directory"];m.src=BP;
m=find(5,"2026-12-23",/General/);m.items=["The board's site lists the 4th Wednesday; the borough directory lists the 3rd Thursday (Dec 17). Confirm with the board."];m.sum=["Monthly full board meeting","Date differs between sources; confirm"];
m=find(7,"2026-12-16",/Board/);m.src=BP;m.items=["Third-Wednesday slot per the borough directory"];m.sum=["Monthly full board meeting","Third-Wednesday slot per the borough directory"];
m=find(18,"2026-12-16",/Board/);m.t="7:00 PM";m.items=["Listed on CB18's 2026-27 calendar. The city directory lists 7 PM; the borough directory lists 8 PM. Confirm."];m.sum=["Monthly full board meeting","Start time differs between sources; confirm"];
M.sort((a,b)=>a.d.localeCompare(b.d)||a.cb-b.cb);
const j=x=>JSON.stringify(x);
const head=txt.slice(0,txt.indexOf('const UPDATED'));
const out=head+`const UPDATED="2026-12-01";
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
${M.map(j).join(",\n")}
];
`;
fs.writeFileSync('data.js',out);
const per={};M.forEach(m=>per[m.cb]=(per[m.cb]||0)+1);console.log(M.length,JSON.stringify(per));
const req=["cb","d","t","title","cat","place","addr","ll","st","items","sum","kw","tags","src"];M.forEach(m=>req.forEach(k=>{if(m[k]===undefined)console.log("missing",k,m.title)}));
M.forEach(m=>m.kw.forEach(k=>{if(!D.KW[k])console.log("kw?",k)}));
