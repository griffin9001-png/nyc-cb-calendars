const fs=require('fs'),vm=require('vm');let txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,JOIN,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
const B=(n,off,ph,em,url)=>({n,office:off,phone:ph,email:em,url,boro:"Staten Island"});
Object.assign(D.BOARDS,{
501:B("St. George, Stapleton, Port Richmond, Mariners Harbor, West Brighton","1 Edgewater Plaza, Suite 217","718-981-6900","jcusack@cb.nyc.gov","https://www.nyc.gov/site/statenislandcb1/meetings/meetings.page"),
502:B("New Springville, Todt Hill, New Dorp, Midland Beach, South Beach","900 South Ave, Fl 3, Suite 28","718-568-3581","","https://www.nyc.gov/site/statenislandcb2/meetings/calendar.page"),
503:B("Great Kills, Tottenville, Eltingville, Annadale, Huguenot","1243 Woodrow Rd, 2nd Fl","718-356-7900","sicb3@cb.nyc.gov","https://www.nyc.gov/site/statenislandcb3/meetings/meetings.page")});
D.JOIN["Staten Island"]={open:true,term:"2027",deadline:null,note:"Staten Island takes applications year-round through the Borough President's office. Call 718-816-2000 and ask for the Director of Community Boards.",url:"https://www.statenislandusa.com/bp-office.html",who:"Staten Island Borough President"};
const si=JSON.parse(fs.readFileSync('si_zips.json','utf8'));Object.assign(D.ZIPS,si);D.ZIPS["10281"]=[101];
const OFF1=[40.6212,-74.0683],SM=[40.6351,-74.1085],HG=[40.6148,-74.1766],CYO=[40.512,-74.2184];
const CB1D="https://www.nyc.gov/assets/statenislandcb1/downloads/calendar/December_2026_Calendar_and_Agendas.pdf";
const CB2D="https://www.nyc.gov/assets/statenislandcb2/downloads/pdf/2026/Staten-Island-Community-Board-2-Calendar-December-2026.pdf";
const CB2S="https://www.nyc.gov/assets/statenislandcb2/downloads/pdf/2026/Full-Board-Monthly-Meeting-Schedule.pdf";
const CB3M="https://www.nyc.gov/site/statenislandcb3/meetings/meetings.page";
D.MEETINGS.push(
{st:"posted",h:"Vote on a project in a historic district on St. Paul's Avenue",cb:501,d:"2026-12-08",t:"6:30 PM",title:"Full Board Meeting",cat:"board",place:"St. Mary's Episcopal Church",addr:"347 Davis Ave",ll:SM,items:["Review and vote on items from the December 1 Land Use meeting, including a proposed project at 332 St. Paul's Avenue in a historic district","Public session: call or email the board office in advance to speak"],sum:["Board votes on items from Land Use, including a project at 332 St. Paul's Ave in a historic district","Public session; ask the office in advance to speak"],kw:["full board meeting","historic buildings","public comment"],tags:["full board","vote","historic district","landmarks","st. paul's avenue","st. george","public comment"],src:CB1D},
{st:"posted",h:"New liquor license for a Forest Avenue creperie",cb:501,d:"2026-12-15",t:"7:00 PM",title:"Mariner's Harbor / Port Richmond / Elm Park / Arlington Committee",cat:"econ",place:"Online (Microsoft Teams)",addr:"1 Edgewater Plaza",ll:OFF1,items:["New liquor license: Golden Creperie LLC, 1686 Forest Ave, Staten Island, NY 10302","Join on Microsoft Teams; link and meeting ID are in the board's December calendar"],sum:["New liquor license for Golden Creperie at 1686 Forest Ave","Online meeting on Microsoft Teams"],kw:["bars & restaurants","business licenses"],tags:["liquor license","restaurant","forest avenue","port richmond","mariners harbor","bars & restaurants","virtual"],src:CB1D},
{st:"posted",h:"Silver Lake, Sunnyside and Westerleigh issues: agenda not posted yet",cb:501,d:"2026-12-16",t:"7:00 PM",title:"Silver Lake / Sunnyside / Grymes Hill / Westerleigh / Willowbrook Committee",cat:"services",place:"Online (Zoom)",addr:"1 Edgewater Plaza",ll:OFF1,items:["Neighborhood committee meeting; agenda pending","Join on Zoom; link and meeting ID are in the board's December calendar"],sum:["Neighborhood committee for Silver Lake, Sunnyside, Grymes Hill, Westerleigh and Willowbrook; agenda pending","Online meeting on Zoom"],kw:["streets","public space"],tags:["neighborhood committee","silver lake","sunnyside","westerleigh","willowbrook","grymes hill","virtual"],src:CB1D},
{st:"schedule",h:"Land use and zoning items: agenda not posted yet",cb:501,d:"2027-01-05",t:"6:30 PM",title:"Land Use Committee",cat:"landuse",place:"Online (Microsoft Teams)",addr:"1 Edgewater Plaza",ll:OFF1,items:["Regular first-Tuesday Land Use meeting; the board says committees resume their normal schedule in January 2027"],sum:["Zoning, building and land use items; agenda to be posted","Usually held online on Microsoft Teams"],kw:["new buildings","neighborhood plans"],tags:["land use","zoning","development","new buildings"],src:"https://www.nyc.gov/site/statenislandcb1/meetings/meetings.page"},
{st:"schedule",h:"Monthly board vote: agenda not posted yet",cb:501,d:"2027-01-12",t:"6:30 PM",title:"Full Board Meeting",cat:"board",place:"St. Mary's Episcopal Church",addr:"347 Davis Ave",ll:SM,items:["Regular second-Tuesday full board meeting; confirm date and place with the board"],sum:["Full board votes and public session; agenda to be posted"],kw:["full board meeting","public comment"],tags:["full board","vote","public comment"],src:"https://www.nyc.gov/site/statenislandcb1/meetings/meetings.page"},
{st:"posted",h:"Monthly board vote: agenda not posted yet",cb:502,d:"2026-12-15",t:"7:00 PM",title:"Full Board Meeting",cat:"board",place:"Hilton Garden Inn, Fountain Room",addr:"1100 South Ave",ll:HG,items:["Monthly full board meeting; agenda usually posted about a week ahead","The public can also join on Zoom; meetings stream on YouTube and Community Media Television"],sum:["Full board votes and public session; agenda to be posted","Public can join in person or on Zoom"],kw:["full board meeting","public comment"],tags:["full board","vote","public comment","zoom"],src:CB2D},
{st:"posted",h:"Monthly board vote: agenda not posted yet",cb:502,d:"2027-01-19",t:"7:00 PM",title:"Full Board Meeting",cat:"board",place:"Hilton Garden Inn, Fountain Room",addr:"1100 South Ave",ll:HG,items:["On the board's September 2026 to June 2027 full board schedule","The public can also join on Zoom"],sum:["Full board votes and public session; agenda to be posted"],kw:["full board meeting","public comment"],tags:["full board","vote","public comment"],src:CB2S},
{st:"schedule",h:"Monthly board vote: agenda not posted yet",cb:503,d:"2026-12-08",t:"7:00 PM",title:"General Board Meeting",cat:"board",place:"CYO-MIV Community Center",addr:"6541 Hylan Blvd",ll:CYO,items:["CB3 met on the second Tuesday of December last year (December 9, 2025); its December 2026 calendar is not posted yet, so confirm with the board office"],sum:["Full board votes and public session; date based on last year's December meeting, confirm first"],kw:["full board meeting","public comment"],tags:["full board","general board","vote","public comment"],src:CB3M},
{st:"schedule",h:"Monthly board vote: agenda not posted yet",cb:503,d:"2027-01-26",t:"7:00 PM",title:"General Board Meeting",cat:"board",place:"CYO-MIV Community Center",addr:"6541 Hylan Blvd",ll:CYO,items:["Regular fourth-Tuesday general board meeting; confirm with the board office"],sum:["Full board votes and public session; agenda to be posted"],kw:["full board meeting","public comment"],tags:["full board","general board","vote","public comment"],src:CB3M});
D.MEETINGS.sort((a,b)=>a.d.localeCompare(b.d)||a.t.localeCompare(b.t)||a.cb-b.cb);
const missKw=D.MEETINGS.flatMap(m=>m.kw).filter(k=>!D.KW[k]);if(missKw.length)console.log('MISSING KW',[...new Set(missKw)]);
const j=x=>JSON.stringify(x);const head=txt.slice(0,txt.indexOf('const UPDATED'));
fs.writeFileSync('data.js',head.replace('201-212 Bronx, 301-318 Brooklyn, 401-414 Queens','201-212 Bronx, 301-318 Brooklyn, 401-414 Queens, 501-503 Staten Island')+`const UPDATED=${j(D.UPDATED)};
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
`);console.log(D.MEETINGS.length,Object.keys(D.BOARDS).length);
