const fs=require('fs'),vm=require('vm');
const txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
// re-key Brooklyn to BoroCD
const B={};for(const[k,v] of Object.entries(D.BOARDS))B[300+ +k]={...v,boro:"Brooklyn"};
const Z={};for(const[z,a] of Object.entries(D.ZIPS))Z[z]=a.map(n=>300+n);
const M=D.MEETINGS.map(m=>({...m,cb:300+m.cb,addr:m.addr.replace(/^CB(\d+) office:/,"CB$1 office:")}));
// Manhattan boards
const MB={
101:{n:"Financial District, Tribeca, Battery Park City, Seaport",office:"1 Centre St, Rm 2202-N",phone:"212-669-7970",email:"man01@cb.nyc.gov",url:"https://manhattancb1.cityofnewyork.us/",ll:[40.7127,-74.0041]},
102:{n:"Greenwich Village, SoHo, West Village, NoHo, Little Italy",office:"3 Washington Square Village, #1A",phone:"212-979-2272",email:"info@manhattancb2.org",url:"https://cbmanhattan.cityofnewyork.us/cb2/events/list/",ll:[40.7286,-73.9978]},
103:{n:"East Village, Lower East Side, Chinatown, Two Bridges",office:"59 East 4th St",phone:"212-533-5300",email:"mn03@cb.nyc.gov",url:"https://www.nyc.gov/site/manhattancb3/calendar/calendar.page",ll:[40.7262,-73.9902]},
104:{n:"Chelsea, Hell's Kitchen",office:"424 West 33rd St, Suite 580",phone:"212-736-4536",email:"stacjohnson@cb.nyc.gov",url:"https://cbmanhattan.cityofnewyork.us/cb4/events/",ll:[40.7528,-73.9978]},
105:{n:"Midtown, Times Square, Flatiron",office:"450 7th Ave, Rm 2109",phone:"212-465-0907",email:"office@cb5.org",url:"https://www.cb5.org",ll:[40.7516,-73.99]},
106:{n:"Murray Hill, Gramercy, Kips Bay, Turtle Bay, Stuyvesant Town",office:"211 East 43rd St, Suite 1404",phone:"212-319-3750",email:"info@cbsix.org",url:"https://cbsix.org/meetings-calendar/",ll:[40.7512,-73.9737]},
107:{n:"Upper West Side, Lincoln Square, Manhattan Valley",office:"250 West 87th St",phone:"212-362-4008",email:"mn07@cb.nyc.gov",url:"https://www.mcb7.org/",ll:[40.7894,-73.9767]},
108:{n:"Upper East Side, Yorkville, Lenox Hill, Roosevelt Island",office:"505 Park Ave, Suite 620",phone:"212-758-4340",email:"info@cb8m.com",url:"https://cb8m.com/",ll:[40.7631,-73.9705]},
109:{n:"West Harlem, Morningside Heights, Hamilton Heights, Manhattanville",office:"3295 Broadway",phone:"212-864-6200",email:"info@cb9m.org",url:"https://www.cb9m.org/cal_events",ll:[40.818,-73.959]},
110:{n:"Central Harlem",office:"215 West 125th St, 4th Fl",phone:"212-749-3105",email:"mn10@cb.nyc.gov",url:"https://cbmanhattan.cityofnewyork.us/cb10/events",ll:[40.8095,-73.9478]},
111:{n:"East Harlem",office:"1664 Park Ave, Ground Fl",phone:"212-831-8929",email:"mn11@cb.nyc.gov",url:"https://www.cb11m.org/calendar/",ll:[40.802,-73.943]},
112:{n:"Washington Heights, Inwood",office:"530 West 166th St, 6th Fl",phone:"212-568-8500",email:"cb12m@cb.nyc.gov",url:"https://cb12m.org/en",ll:[40.8389,-73.9405]}};
for(const[k,v] of Object.entries(MB)){const{ll,...r}=v;B[k]={...r,boro:"Manhattan"}}
Object.assign(Z,{"10001":[104,105],"10002":[103],"10003":[103,102,106],"10004":[101],"10005":[101],"10006":[101],"10007":[101],"10009":[103],"10010":[106,105],"10011":[104,102],"10012":[102],"10013":[102,101],"10014":[102],"10016":[106,105],"10017":[106,105],"10018":[105,104],"10019":[104,105],"10020":[105],"10021":[108],"10022":[106,105,108],"10023":[107],"10024":[107],"10025":[107,109],"10026":[110],"10027":[109,110],"10028":[108],"10029":[111],"10030":[110],"10031":[109],"10032":[112,109],"10033":[112],"10034":[112],"10035":[111],"10036":[104,105],"10037":[110,111],"10038":[101,103],"10039":[110],"10040":[112],"10044":[108],"10065":[108],"10069":[107],"10075":[108],"10128":[108,111],"10280":[101],"10282":[101]});
Object.assign(D.SHAPES,{"lot1005560020":["-7398886,4073127,-24,10,0,0,-1,0,-5,-5,-4,-6,-4,-6,-7,3,17,23,32,-13,-4,-6"],"lot1005560021":["-7398910,4073137,24,-10,-4,-6,-26,11,5,5,1,0,0,0"]});
const off=cb=>`CB${cb%100} office: ${MB[cb].office.split(",")[0]}`;
const add=(cb,d,t,title,cat,place,addr,ll,items,sum,kw,tags,src,extra={})=>M.push({cb,d,t,title,cat,place,addr,ll,st:extra.st||"posted",items,sum,kw,tags,src,...extra});
const GEN=(cb,d,t,title,cat,kw,tags,src,place,addr,ll,extra)=>add(cb,d,t,title,cat,place||"Location not posted yet",addr||off(cb),ll||MB[cb].ll,["Agenda on the board's calendar"],["Agenda to be posted"],kw,tags,src,extra);
// CB1
const s1=MB[101].url,h1="Hybrid; board office";
GEN(101,"2026-12-02","6:00 PM","Transportation & Street Activity Permits Committee","transport",["streets","transit"],["streets","street fairs","transportation"],s1,h1);
GEN(101,"2026-12-03","6:00 PM","World Trade Center & Battery Park City Committee","parks",["parks","waterfront"],["battery park city","world trade center","waterfront"],s1,h1);
GEN(101,"2026-12-07","6:00 PM","Environmental Protection & Climate Resiliency Committee","env",["flooding","waterfront"],["climate","resiliency","flooding","environment"],s1,h1);
GEN(101,"2026-12-08","6:00 PM","Education & Culture Committee","youth",["schools","youth"],["schools","culture"],s1,h1);
GEN(101,"2026-12-09","6:00 PM","Licensing & Permits Committee","safety",["quality of life"],["liquor license","permits","quality of life"],s1,h1);
GEN(101,"2026-12-10","6:00 PM","Landmarks & Preservation Committee","landuse",["landmarks"],["landmarks","preservation"],s1,h1);
GEN(101,"2026-12-14","6:00 PM","Land Use, Zoning & Economic Development Committee","landuse",["rezoning","jobs"],["zoning","development","business"],s1,h1);
add(101,"2026-12-17","6:00 PM","Monthly Board Meeting","board","Board office conference room (hybrid)","1 Centre St",MB[101].ll,["Monthly full board meeting"],["Monthly full board meeting; public can speak"],["full board","public comment"],["full board","public comment"],"https://manhattancb1.cityofnewyork.us/series/cb-1-monthly-meeting/");
// CB2
const s2=MB[102].url,nw=["Northwell Greenwich Village Hospital, 6th Fl (in person only)","200 West 13th St",[40.7379,-74.0008]],c2=["CB2 conference room + video","3 Washington Square Village",MB[102].ll];
add(102,"2026-12-01","6:30 PM","SLA Licensing Committee 1","safety",...nw,["Liquor license applications; final agenda posted about a week before"],["Liquor license applications for local bars and restaurants"],["quality of life"],["liquor license","bars","restaurants","noise"],s2);
add(102,"2026-12-03","6:30 PM","SLA Licensing Committee 2","safety",...nw,["Liquor license applications; final agenda posted about a week before"],["Liquor license applications for local bars and restaurants"],["quality of life"],["liquor license","bars","restaurants","noise"],s2);
add(102,"2026-12-07","6:30 PM","Street Activities & Resiliency Committee","transport",...c2,["Agenda on the board's calendar"],["Street events and resiliency; agenda to be posted"],["streets","flooding"],["street fairs","resiliency","streets"],s2);
add(102,"2026-12-08","5:30 PM","Outdoor Dining Working Group","transport",...c2,["Agenda on the board's calendar"],["Outdoor dining applications; agenda to be posted"],["streets"],["outdoor dining","restaurants","sidewalks"],s2);
add(102,"2026-12-08","6:30 PM","Education & Human Services Working Group","services","Location to be determined",off(102),MB[102].ll,["Location to be determined"],["Schools and human services"],["schools","social services"],["schools","social services"],s2);
add(102,"2026-12-09","6:30 PM","Land Use & Housing Committee","landuse",...c2,["Agenda on the board's calendar"],["Zoning and housing applications; agenda to be posted"],["housing","rezoning"],["housing","zoning","landmarks"],s2);
add(102,"2026-12-14","6:30 PM","Cannabis Licensing Committee","safety","CB2 conference room (in person only)","3 Washington Square Village",MB[102].ll,["Cannabis dispensary applications"],["Cannabis dispensary applications"],["quality of life"],["cannabis","dispensary"],s2);
add(102,"2026-12-17","6:30 PM","Full Board Meeting","board","NYU Gould Welcome Center + Zoom","50 West 4th St",[40.7295,-73.9965],["Monthly full board meeting"],["Monthly full board meeting; public can speak"],["full board","public comment"],["full board","public comment"],s2);
// CB3
const s3=MB[103].url,o3=["CB3 office (hybrid)","59 East 4th St",MB[103].ll];
add(103,"2026-12-03","6:30 PM","Health, Seniors & Human Services + Youth, Education & Human Rights Committee","services",...o3,["Elements House presentation on mental health programming","CAB/CEC reports"],["Mental health programs presentation (Elements House)","School council reports"],["social services","youth"],["mental health","schools","seniors"],s3);
add(103,"2026-12-07","6:30 PM","SLA Licensing & Outdoor Dining Committee","safety",...o3,["Alteration requests: B Side, Two Doors Down","13 new liquor license applications"],["13 new liquor license applications","Changes for two existing bars"],["quality of life"],["liquor license","bars","outdoor dining","noise"],s3,{plain:{head:"13 new liquor licenses up for review in the East Village and Lower East Side",why:"The committee recommends whether new bars and restaurants get licenses and under what conditions, such as hours and noise.",stage:"vote"}});
add(103,"2026-12-08","6:30 PM","Transportation, Public Safety, Sanitation & Environment Committee","transport","Dale Jones Burch Neighborhood Center (hybrid)","269 Henry St",[40.7135,-73.9832],["DOT carshare presentation","Support for DOT Off-Hour Deliveries program","Williamsburg Bridge pedestrian safety study work plan"],["Williamsburg Bridge pedestrian safety study","Carshare spots and off-hour truck deliveries (DOT)"],["streets","safety"],["williamsburg bridge","pedestrian","carshare","deliveries","traffic safety","bike"],s3,{plain:{head:"Making the Williamsburg Bridge safer for people on foot, plus carshare and night deliveries",why:"DOT presents its plans; the committee decides whether to support them before they move ahead.",stage:"proposal"}});
add(103,"2026-12-09","6:30 PM","Land Use, Zoning, Public & Private Housing Committee","landuse",...o3,["62-64 Third Ave development rights transfer and bulk modification"],["Transfer of development rights at 62-64 Third Ave"],["rezoning","housing"],["zoning","development","third avenue"],s3,{plain:{head:"A bigger building at 62-64 Third Ave using transferred development rights",why:"The committee reviews a request to move unused building rights onto this East Village site and change its size limits.",stage:"proposal"},subj:[{label:"62-64 Third Ave, proposed development",shapes:["lot1005560020","lot1005560021"]}]});
add(103,"2026-12-10","6:30 PM","Parks, Recreation, Waterfront & Resiliency Committee","parks","BRC Senior Services Center (hybrid)","30 Delancey St",[40.7192,-73.9934],["East Side Greenway 14th Street Connector update","Green infrastructure updates","Parks manager update"],["East Side Greenway 14th St connector update","Green infrastructure and parks updates"],["parks","waterfront"],["greenway","bike","park","waterfront","east river"],s3,{plain:{head:"Update on the East Side Greenway connector at 14th St",why:"The city reports on linking the East River waterfront path at 14th St, a key gap for people biking and walking.",stage:"update"}});
add(103,"2026-12-14","6:30 PM","Executive Committee","gov","CB3 office","59 East 4th St",MB[103].ll,["No items listed"],["Board business"],["budget"],["executive"],s3);
add(103,"2026-12-17","6:30 PM","Full Board Meeting","board","PS 20 (hybrid)","166 Essex St",[40.7215,-73.9868],["Monthly full board meeting"],["Monthly full board meeting; public can speak"],["full board","public comment"],["full board","public comment"],s3);
// CB4
const s4=MB[104].url;
add(104,"2026-12-02","6:30 PM","Full Board Meeting","board","Hotel Trades Council (hybrid)","305 West 44th St",[40.759,-73.989],["Monthly full board meeting; sign up to speak in the public session"],["Monthly full board meeting; public can speak"],["full board","public comment"],["full board","public comment"],s4);
add(104,"2026-12-03","6:30 PM","Housing, Health & Human Services Committee","landuse","CB4 office, Suite 208 (hybrid)","630 9th Ave",[40.7598,-73.9917],["Agenda in the board's agendas folder"],["Housing, health and social services; agenda to be posted"],["housing","social services"],["housing","health","tenants"],s4);
GEN(104,"2026-12-08","6:30 PM","Business License & Permits Committee","safety",["quality of life"],["liquor license","permits"],s4);
// CB5 schedule
add(105,"2026-12-10","6:00 PM","Monthly Board Meeting","board","Location not posted yet",off(105),MB[105].ll,["Second-Thursday slot per the city's community board directory"],["Monthly full board meeting","Second-Thursday slot per the city directory"],["full board"],["full board","public comment"],"https://www.nyc.gov/site/communityboards/about/manhattan-boards.page",{st:"schedule"});
// CB6
const s6=MB[106].url;
GEN(106,"2026-12-01","6:30 PM","Parks & Cultural Affairs Committee","parks",["parks"],["parks","culture"],s6);
GEN(106,"2026-12-07","7:00 PM","Transportation Committee","transport",["streets","transit"],["streets","bike lanes","transit"],s6);
add(106,"2026-12-09","7:00 PM","Full Board Meeting","board","Location not posted yet",off(106),MB[106].ll,["Monthly full board meeting"],["Monthly full board meeting; public can speak"],["full board","public comment"],["full board","public comment"],s6);
// CB7
add(107,"2026-12-01","6:30 PM","Full Board Meeting","board","HI New York City Hostel","891 Amsterdam Ave",[40.7988,-73.9672],["Monthly full board meeting"],["Monthly full board meeting; public can speak"],["full board","public comment"],["full board","public comment"],MB[107].url);
// CB8
const s8=MB[108].url;
GEN(108,"2026-12-01","6:30 PM","Street Life Committee","transport",["streets","quality of life"],["street fairs","sidewalks","outdoor dining"],s8);
GEN(108,"2026-12-02","6:30 PM","Transportation Committee","transport",["streets","transit"],["streets","bike lanes","bus","traffic safety"],s8);
GEN(108,"2026-12-08","6:00 PM","East Side Veterans Night (Veterans Committee)","services",["social services"],["veterans","jobs","benefits"],s8,null,null,null,{items:["Veterans benefits, jobs and community resources"],sum:["Veterans benefits, jobs and community resources"]});
add(108,"2026-12-16","6:30 PM","Monthly Board Meeting","board","Location not posted yet",off(108),MB[108].ll,["Third-Wednesday slot per the city's community board directory"],["Monthly full board meeting","Third-Wednesday slot per the city directory"],["full board"],["full board","public comment"],"https://www.nyc.gov/site/communityboards/about/manhattan-boards.page",{st:"schedule"});
// CB9, CB11 schedule
add(109,"2026-12-17","6:30 PM","Monthly Board Meeting","board","Location not posted yet",off(109),MB[109].ll,["Third-Thursday slot per the city's community board directory"],["Monthly full board meeting","Third-Thursday slot per the city directory"],["full board"],["full board","public comment"],"https://www.nyc.gov/site/communityboards/about/manhattan-boards.page",{st:"schedule"});
add(111,"2026-12-15","6:30 PM","Monthly Board Meeting","board","Location not posted yet",off(111),MB[111].ll,["Third-Tuesday slot per the city's community board directory"],["Monthly full board meeting","Third-Tuesday slot per the city directory"],["full board"],["full board","public comment"],"https://www.nyc.gov/site/communityboards/about/manhattan-boards.page",{st:"schedule"});
// CB10
add(110,"2026-12-02","6:00 PM","General Board Meeting","board","Adam Clayton Powell Jr. State Office Building, 2nd Fl","163 West 125th St",[40.8091,-73.948],["Monthly full board meeting"],["Monthly full board meeting; public can speak"],["full board","public comment"],["full board","public comment"],MB[110].url);
// CB12 (times not posted)
const s12=MB[112].url;
[["2026-12-01","Business Development Committee","econ",["jobs"]],["2026-12-02","Public Safety Committee","safety",["safety","policing"]],["2026-12-02","Land Use Committee","landuse",["rezoning","housing"]],["2026-12-03","Concerns of the Aging Committee","human",["seniors"]],["2026-12-03","Housing & Human Services Committee","landuse",["housing","social services"]],["2026-12-03","Health & Environment Committee","env",["pollution","social services"]],["2026-12-07","Traffic & Transportation Committee","transport",["streets","transit"]],["2026-12-08","Parks & Cultural Affairs Committee","parks",["parks"]],["2026-12-09","Licensing Committee","safety",["quality of life"]],["2026-12-10","Youth & Education Committee","youth",["schools","youth"]]].forEach(([d,t,c,k])=>GEN(112,d,"Time TBC",t,c,k,k.slice(),s12,"Time and place not posted yet"));
add(112,"2026-12-16","Time TBC","General Board Meeting","board","Time and place not posted yet",off(112),MB[112].ll,["Listed for Dec 16 on the board's site; the city directory's usual slot is the fourth Tuesday"],["Monthly full board meeting","Time not posted yet"],["full board","public comment"],["full board","public comment"],s12);
// KW additions
Object.assign(D.KW,{"policing":"#5a3cc4"});
// validate kw
M.forEach(m=>m.kw.forEach(k=>{if(!D.KW[k])console.log("kw?",k,m.title)}));
M.sort((a,b)=>a.d.localeCompare(b.d)||a.cb-b.cb);
const j=x=>JSON.stringify(x);
let head=txt.slice(0,txt.indexOf('const UPDATED')).replace('MEETINGS schema: {cb,','MEETINGS schema: {cb (BoroCD: 101-112 Manhattan, 301-318 Brooklyn; BOARDS is keyed the same way),');
fs.writeFileSync('data.js',head+`const UPDATED="2026-12-01";
const BOARDS=${j(B)};
const CATS=${j(D.CATS)};
const GRP=${j(D.GRP)};
const STAGES=${j(D.STAGES)};
const INTERESTS=${j(D.INTERESTS)};
const KW=${j(D.KW)};
const SYN=${j(D.SYN)};
const ZIPS=${j(Z)};
const SHAPES=${j(D.SHAPES)};
const MEETINGS=[
${M.map(j).join(",\n")}
];
`);
const per={};M.forEach(m=>per[m.cb]=(per[m.cb]||0)+1);console.log(M.length,JSON.stringify(per));
const req=["cb","d","t","title","cat","place","addr","ll","st","items","sum","kw","tags","src"];M.forEach(m=>req.forEach(k=>{if(m[k]===undefined)console.log("missing",k,m.title)}));
