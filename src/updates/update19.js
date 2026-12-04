// Weekly refresh 2026-12-04: drop past meetings; add meetings from board calendars the earlier runs missed
// (Google Calendar feeds for MN9, BK2, BK3, BK8, QN6, QN13; mcb7.org; cb8m.com; CB11 Airtable; BK7 events list; BK9 agenda PDFs).
const fs=require('fs'),vm=require('vm');let txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,JOIN,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
const TODAY="2026-12-04";D.UPDATED=TODAY;
D.MEETINGS=D.MEETINGS.filter(m=>m.d>=TODAY);
const drop=(cb,d)=>{D.MEETINGS=D.MEETINGS.filter(m=>!(m.cb===cb&&m.d===d))};
const NP=": agenda not posted yet";
const mk=(base)=>(o)=>{const m=Object.assign({st:"posted"},base,o);if(!m.items){m.items=["No agenda posted yet"]}if(!m.sum){m.sum=["Agenda to be posted"]}if(!m.tags)m.tags=[...m.kw];D.MEETINGS.push(m)};

// ---- Manhattan CB7 (mcb7.org + committee agenda Google Doc)
const MN7=mk({cb:107,t:"6:30 PM",place:"CB7 office, 250 West 87th St (Zoom by registration)",addr:"250 West 87th St",ll:[40.7893,-73.9775],src:"https://www.mcb7.org/#/meetings"});
MN7({d:"2026-12-07",title:"Public Safety Task Force",cat:"safety",h:"Public safety"+NP,kw:["safety","police"]});
MN7({d:"2026-12-08",title:"Transportation Committee",cat:"transport",h:"Hudson Tunnel trucks in Riverside Park; Central Park West bike lane",
 items:["Presentation by the Gateway Development Commission on Hudson Tunnel Project impacts, specifically truck access to Amtrak's Empire Line in Riverside Park at 72nd St","Discussion and potential resolution: reducing delivery e-bikes and e-mobility devices in Central Park by making the Central Park West bike lane two-way","Discussion: improving bicycle parking on West 63rd St near the Westside YMCA"],
 sum:["Truck access to the rail line in Riverside Park at 72nd St for the Hudson Tunnel project","Possible vote on making the Central Park West bike lane two-way to keep delivery e-bikes out of Central Park","Better bike parking on West 63rd St"],
 kw:["streets","parks","transit"],tags:["transportation","hudson tunnel","gateway","riverside park","bike lane","e-bikes","central park west","bike parking"],
 plain:{head:"Hudson Tunnel trucks in Riverside Park, a two-way Central Park West bike lane, and bike parking",why:"The committee may vote on asking for a two-way bike lane on Central Park West.",stage:"vote"}});
MN7({d:"2026-12-09",title:"Business & Consumer Issues Committee",cat:"econ",h:"Local businesses"+NP,kw:["bars & restaurants","business licenses"]});
MN7({d:"2026-12-10",t:"10:00 AM",title:"Senior Task Force",cat:"human",place:"Online (register on the board's site)",h:"Seniors"+NP,kw:["seniors"]});
MN7({d:"2026-12-10",title:"Preservation Committee",cat:"landuse",h:"Changes to historic buildings on Broadway, W 78th and W 71st",
 items:["2626 Broadway","321 West 78th Street","160 West 71 Street","Discussion of CB7 items at the 12/1 LPC meeting"],
 sum:["Proposed changes to 3 buildings in historic districts: 2626 Broadway, 321 W 78th St and 160 W 71st St","Recap of the city preservation agency's Dec 1 decisions on Upper West Side items"],
 kw:["historic buildings"],tags:["landmarks","historic district","preservation","lpc","upper west side"],subj:["2626 Broadway","321 West 78th St","160 West 71st St"]});
MN7({d:"2026-12-16",title:"Housing & Land Use Committee",cat:"landuse",h:"Housing and new buildings"+NP,kw:["housing","new buildings"]});
MN7({d:"2026-12-17",title:"Youth, Education & Libraries Committee",cat:"youth",h:"Schools, youth and libraries"+NP,kw:["schools","youth","libraries"]});
MN7({d:"2026-12-21",title:"Parks & Environment Committee",cat:"parks",h:"Trash and recycling planning; volunteer help for parks",
 items:["Manhattan Solid Waste Advisory Board presentation","Partnership for Parks presentation (Lexi Echelman)"],
 sum:["Manhattan's trash and recycling advisory board presents","Partnership for Parks on volunteer and community support for local parks"],
 kw:["sanitation","parks"],tags:["sanitation","recycling","waste","parks","partnership for parks"]});
MN7({d:"2026-12-22",title:"Health & Human Services Committee",cat:"human",h:"Health and social services"+NP,kw:["social services"]});
MN7({d:"2027-01-05",title:"Full Board Meeting",cat:"board",place:"Location not posted yet",h:"Monthly board vote; public can speak",items:["Monthly full board meeting"],sum:["Monthly full board meeting; public can speak"],kw:["full board meeting","public comment"],tags:["full board","public comment"]});

// ---- Manhattan CB8 (cb8m.com)
const MN8=mk({cb:108,t:"6:30 PM",place:"Online (register on cb8m.com)",addr:"CB8 office: 505 Park Ave",ll:[40.7631,-73.9705]});
drop(108,"2026-12-08");drop(108,"2026-12-16");
MN8({d:"2026-12-08",t:"6:00 PM",title:"East Side Veterans Night (Veterans Committee)",cat:"human",place:"The Mezzanine, Northeastern University (hybrid)",addr:"221 East 71st St",ll:[40.7683,-73.9592],src:"https://cb8m.com/meetings/E332",
 h:"Veterans night: health care, housing and city jobs",items:["Service at home: Ralph Brooks III","Panel: VA health care and the PACT Act; city housing and benefits navigation; city jobs through the Jobs NYC Center and 55-a","Open floor for veterans' suggestions","Priority vote results and sign-up for 2027 meetings"],
 sum:["Panel on VA health care, housing and benefits help, and city jobs for veterans","Open floor for veterans' ideas and sign-up for 2027 meetings"],kw:["social services","jobs","housing"],tags:["veterans","va","pact act","benefits","jobs"]});
MN8({d:"2026-12-14",title:"Landmarks Committee",cat:"landuse",src:"https://cb8m.com/meetings/E150",h:"Historic buildings"+NP,kw:["historic buildings"],tags:["landmarks","historic buildings"]});
MN8({d:"2026-12-15",title:"Zoning, Development & Housing Committee",cat:"landuse",src:"https://cb8m.com/meetings/E151",h:"New buildings and housing"+NP,kw:["new buildings","housing"],tags:["zoning","development","housing"]});
MN8({d:"2026-12-16",title:"Full Board Meeting",cat:"board",place:"The Mezzanine, Northeastern University (hybrid)",addr:"221 East 71st St",ll:[40.7683,-73.9592],src:"https://cb8m.com/meetings/E152",
 h:"Monthly board vote; public can speak",items:["Public session (register by 6:45 PM)","Borough President's report; elected officials' reports","Chair's and district manager's reports","Committee reports and action items"],
 sum:["Monthly full board meeting with committee votes","Public can speak if registered by 6:45 PM"],kw:["full board meeting","public comment"],tags:["full board","public comment"]});
MN8({d:"2026-12-17",title:"Sanitation & Environment Committee",cat:"services",src:"https://cb8m.com/meetings/E153",h:"Trash and environment"+NP,kw:["sanitation","pollution"],tags:["sanitation","environment"]});
MN8({d:"2027-01-04",title:"Transportation Committee",cat:"transport",src:"https://cb8m.com/meetings/E158",h:"No-parking zone on East 87th St at Madison Ave",
 items:["Request to change parking regulations at East 87th Street, from the northeast corner of Madison Ave to the hydrant in front of 55 E 87th St, to a No Parking Anytime zone"],
 sum:["Request to make the curb on East 87th St from Madison Ave to 55 E 87th St a no-parking-anytime zone"],kw:["streets"],tags:["transportation","parking","east 87th street","madison avenue"],subj:["East 87th St at Madison Ave"]});
MN8({d:"2027-01-05",title:"Street Life Committee",cat:"services",src:"https://cb8m.com/meetings/E157",h:"Street fairs and sidewalks"+NP,kw:["public space"],tags:["street life","street fairs","sidewalks"]});
MN8({d:"2027-01-06",title:"Roosevelt Island Committee",cat:"gov",src:"https://cb8m.com/meetings/E156",h:"Roosevelt Island"+NP,kw:["neighborhood plans"],tags:["roosevelt island"]});

// ---- Manhattan CB9 (Google Calendar)
const MN9=mk({cb:109,t:"6:30 PM",place:"CB9 office, 3295 Broadway (Zoom by registration)",addr:"3295 Broadway",ll:[40.818,-73.959],src:"https://www.cb9m.org/cal_events"});
drop(109,"2026-12-17");
[["2026-12-07","Health & Environment Committee","human","Health and environment",["social services","pollution"]],
 ["2026-12-07","Arts & Culture Committee","parks","Arts and culture",["public space"]],
 ["2026-12-08","Housing, Land Use & Zoning Committee","landuse","Housing and new buildings",["housing","new buildings"]],
 ["2026-12-08","Youth, Education & Libraries Committee","youth","Schools, youth and libraries",["schools","youth","libraries"]],
 ["2026-12-10","Executive Committee","board","Board leadership planning",["budget"]],
 ["2026-12-14","Uniformed Services & Transportation Committee","safety","Police, fire and streets",["police","safety","streets"]],
 ["2026-12-22","SGL/LGBTQ+ Task Force","human","LGBTQ+ task force",["social services"]],
 ["2026-12-22","Strategic Planning Committee","board","Board planning",["neighborhood plans"]],
 ["2027-01-04","Health & Environment Committee","human","Health and environment",["social services","pollution"]],
 ["2027-01-04","Arts & Culture Committee","parks","Arts and culture",["public space"]],
 ["2027-01-05","Economic Development / Harlem Piers Committee","econ","Local business and Harlem Piers",["jobs","waterfront"]],
 ["2027-01-06","Landmarks Preservation & Parks Committee","landuse","Historic buildings and parks",["historic buildings","parks"]],
 ["2027-01-07","Uniformed Services & Transportation Committee","safety","Police, fire and streets",["police","safety","streets"]]
].forEach(([d,title,cat,h,kw])=>MN9({d,title,cat,h:h+NP,kw}));
MN9({d:"2027-01-05",t:"11:00 AM",title:"Senior Actions Committee",cat:"human",h:"Seniors"+NP,kw:["seniors"]});
MN9({d:"2026-12-17",title:"General Board Meeting",cat:"board",place:"The Forum at Columbia University",addr:"601 West 125th St",ll:[40.8155,-73.9568],h:"Monthly board vote; public can speak",items:["Monthly general board meeting"],sum:["Monthly full board meeting; public can speak"],kw:["full board meeting","public comment"],tags:["full board","public comment"]});

// ---- Manhattan CB11 (Airtable calendar; agenda PDFs listed there)
const MN11=mk({cb:111,t:"Time TBC",place:"Online, plus CB11 office, 1664 Park Ave",addr:"1664 Park Ave",ll:[40.802,-73.943],src:"https://www.cb11m.org/calendar/"});
drop(111,"2026-12-15");
const at116={place:"Online, plus 7 East 116th St",addr:"7 East 116th St",ll:[40.8007,-73.9455]};
MN11({d:"2026-12-08",...at116,title:"Second Avenue Subway Task Force",cat:"transport",h:"Second Avenue Subway extension update",items:["Agenda PDF posted on the board's calendar"],sum:["Update on the Second Avenue Subway extension into East Harlem; agenda PDF on the board's calendar"],kw:["transit"],tags:["second avenue subway","subway","mta","east harlem"]});
MN11({d:"2026-12-08",title:"Youth & Education Committee",cat:"youth",h:"Schools and youth programs",items:["Agenda PDF posted on the board's calendar"],sum:["Schools and youth programs; agenda PDF on the board's calendar"],kw:["schools","youth"],tags:["youth","education","schools"]});
MN11({d:"2026-12-09",...at116,title:"Housing & Land Use Committee",cat:"landuse",h:"Housing and new buildings",items:["Agenda PDF posted on the board's calendar"],sum:["Housing and new buildings; agenda PDF on the board's calendar"],kw:["housing","new buildings"],tags:["housing","land use"]});
MN11({d:"2026-12-10",title:"Economic Development & Culture Committee",cat:"econ",h:"Local business and culture"+NP,kw:["jobs"]});
MN11({d:"2026-12-14",title:"Human Services Committee",cat:"human",h:"Social services"+NP,kw:["social services"]});
MN11({d:"2026-12-15",t:"6:30 PM",title:"Full Board Meeting",cat:"board",place:"2017 First Ave, plus online",addr:"2017 First Ave",ll:[40.7905,-73.9415],h:"Monthly board vote; public can speak",items:["Monthly full board meeting"],sum:["Monthly full board meeting; public can speak"],kw:["full board meeting","public comment"],tags:["full board","public comment"]});
MN11({d:"2026-12-16",title:"Board Oversight Committee",cat:"board",h:"Board rules and operations"+NP,kw:["budget"]});
MN11({d:"2026-12-22",title:"Executive Committee",cat:"board",h:"Board leadership planning"+NP,kw:["budget"]});
MN11({d:"2027-01-05",...at116,title:"Second Avenue Subway Task Force",cat:"transport",h:"Second Avenue Subway"+NP,kw:["transit"]});
MN11({d:"2027-01-05",title:"District Needs & Budget Committee",cat:"board",h:"Budget requests"+NP,kw:["budget"]});
MN11({d:"2027-01-06",title:"Licenses & Permits Committee",cat:"econ",h:"Bar and restaurant licenses"+NP,kw:["bars & restaurants","business licenses"]});
MN11({d:"2027-01-06",...at116,title:"Public Safety & Transportation Committee",cat:"safety",h:"Safety and streets"+NP,kw:["safety","streets"]});
MN11({d:"2027-01-07",title:"Environment, Open Space & Parks Committee",cat:"parks",h:"Parks and environment"+NP,kw:["parks","pollution"]});

// ---- Brooklyn CB2 (Google Calendar)
const BK2=mk({cb:302,t:"6:00 PM",place:"CB2 office, 350 Jay St, 8th Fl",addr:"350 Jay St",ll:[40.6925,-73.9874],src:"https://cbbrooklyn.cityofnewyork.us/cb2/calendar/"});
drop(302,"2026-12-16");
BK2({d:"2026-12-08",title:"Economic Development & Employment Committee",cat:"econ",h:"Local business and jobs"+NP,kw:["jobs"]});
BK2({d:"2026-12-09",title:"Executive Committee",cat:"board",h:"Board leadership updates",items:["Chair's report","District office report","Committee updates"],sum:["Reports from the chair, district office and committees"],kw:["budget"],tags:["executive committee"]});
BK2({d:"2026-12-10",title:"Parks & Recreation Committee",cat:"parks",place:"Fort Greene Park Conservancy, 80 Hanson Pl, Suite 305",addr:"80 Hanson Pl",ll:[40.6855,-73.9767],h:"Fort Greene Park's long-term plans",
 items:["Fort Greene Park Conservancy presentation (Rosamond Fletcher): long-term plans to sustain Fort Greene Park and support other open space planning, for the Conservancy's 25th anniversary (informational, no board action)"],
 sum:["The Fort Greene Park Conservancy presents its long-term plans for the park and nearby open space","Informational; no vote"],kw:["parks","public space"],tags:["parks","fort greene park","conservancy","open space"],
 plain:{head:"Long-term plans for Fort Greene Park",why:"The park's nonprofit partner presents its plans; no vote.",stage:"update"}});
BK2({d:"2026-12-15",title:"Youth, Education & Cultural Affairs Committee",cat:"youth",h:"Schools, youth and culture"+NP,kw:["schools","youth"]});
BK2({d:"2026-12-16",title:"Full Board Meeting",cat:"board",place:"150 South Portland Ave",addr:"150 South Portland Ave",ll:[40.6869,-73.9741],h:"Monthly board vote; public can speak",items:["Monthly full board meeting"],sum:["Monthly full board meeting; public can speak"],kw:["full board meeting","public comment"],tags:["full board","public comment"]});
BK2({d:"2026-12-22",title:"Finance & Personnel Committee",cat:"board",h:"Board budget"+NP,kw:["budget"]});
BK2({d:"2027-01-05",title:"Health, Environment & Social Services Committee",cat:"human",h:"Health, environment and social services"+NP,kw:["social services","pollution"]});
BK2({d:"2027-01-06",title:"Land Use Committee",cat:"landuse",h:"New buildings"+NP,kw:["new buildings"]});
BK2({d:"2027-01-07",title:"Transportation & Public Safety Committee",cat:"transport",h:"Streets and safety"+NP,kw:["streets","safety"]});

// ---- Brooklyn CB3 (Google Calendar)
const BK3=mk({cb:303,t:"6:30 PM",place:"CB3 office, 1360 Fulton St",addr:"1360 Fulton St",ll:[40.6801,-73.947],src:"https://www.nyc.gov/site/brooklyncb3/index.page"});
drop(303,"2026-12-07");
const full3={t:"7:00 PM",title:"Regular Monthly Meeting & Public Hearing",cat:"board",place:"Community Room, 1368 Fulton St",addr:"1368 Fulton St",h:"Monthly board vote; public can speak",items:["Regular monthly board meeting and public hearing"],sum:["Monthly full board meeting and public hearing; public can speak"],kw:["full board meeting","public comment"],tags:["full board","public hearing","public comment"]};
BK3({d:"2026-12-07",...full3});BK3({d:"2027-01-04",...full3});
[["2026-12-08","Transportation, Sanitation & Environment Committee","transport","Streets, trash and environment",["streets","sanitation"]],
 ["2026-12-09","Housing & Land Use Committee","landuse","Housing and new buildings",["housing","new buildings"]],
 ["2026-12-10","Education & Youth Services Committee","youth","Schools and youth",["schools","youth"]],
 ["2026-12-14","Landmarks & Preservation Committee","landuse","Historic buildings",["historic buildings"]],
 ["2026-12-15","Health & Social Services Committee","human","Health and social services",["social services"]],
 ["2026-12-17","Executive Committee","board","Board leadership planning",["budget"]]
].forEach(([d,title,cat,h,kw])=>BK3({d,title,cat,h:h+NP,kw}));
// Tentative ("hold") dates on the calendar
const hold={items:["Tentative date on the board's calendar; confirm with the board"],sum:["Tentative date; confirm with the board before going"]};
BK3({d:"2026-12-16",t:"2:00 PM",title:"Senior Services Committee (tentative)",cat:"human",h:"Seniors"+NP,kw:["seniors"],...hold});
BK3({d:"2027-01-05",title:"Civic & Public Safety Committee (tentative)",cat:"safety",h:"Public safety"+NP,kw:["safety","police"],...hold});
BK3({d:"2027-01-06",title:"Parks, Arts & Culture Committee (tentative)",cat:"parks",h:"Parks and arts"+NP,kw:["parks"],...hold});
BK3({d:"2027-01-07",title:"Economic Development Committee (tentative)",cat:"econ",h:"Local business"+NP,kw:["jobs"],...hold});

// ---- Brooklyn CB7 (board events list)
const BK7=mk({cb:307,t:"6:30 PM",place:"CB7 office (enter on 43rd St)",addr:"4201 4th Ave",ll:[40.6507,-74.0089]});
const E7="https://cbbrooklyn.cityofnewyork.us/cb7/event/";
drop(307,"2026-12-16");
BK7({d:"2026-12-08",title:"Ad Hoc Member Handbook Committee",cat:"board",src:E7+"cb7-ad-hoc-member-handbook-committee-meeting-december-8/",h:"Updating the board's member handbook",items:["Discussion of updates"],sum:["Discussion of updates to the board's member handbook"],kw:["budget"],tags:["board rules","handbook"]});
BK7({d:"2026-12-10",title:"Education & Youth Committee",cat:"youth",src:E7+"cb7-education-and-youth-committee-meeting-december-10/",h:"Schools and youth"+NP,kw:["schools","youth"]});
BK7({d:"2026-12-14",title:"Public Safety Committee",cat:"safety",src:E7+"cb7-public-safety-committee-meeting-december-14/",h:"Public safety"+NP,kw:["safety","police"]});
BK7({d:"2026-12-16",title:"Monthly Board Meeting",cat:"board",place:"CB7 office (enter on 43rd St) + Zoom",src:E7+"cb7-monthly-board-meeting-december-16/",h:"Monthly board meeting"+NP,items:["Monthly full board meeting"],sum:["Monthly full board meeting; agenda to be posted"],kw:["full board meeting","public comment"],tags:["full board","public comment"]});
BK7({d:"2026-12-22",title:"Economic Development & Small Businesses Committee",cat:"econ",src:E7+"cb7-economic-development-small-businesses-committee-meeting-december-22/",h:"Small businesses"+NP,kw:["jobs"]});

// ---- Brooklyn CB8 (Google Calendar)
const BK8=mk({cb:308,t:"6:30 PM",place:"CB8 office, 1291 St. Marks Ave",addr:"1291 St. Marks Ave",ll:[40.6716,-73.9331],src:"https://www.brooklyncb8.org/"});
drop(308,"2026-12-10");
const P77={place:"77 New York Ave",addr:"77 New York Ave",ll:[40.6773,-73.9478]};
const BPL={place:"Brower Park Library, Brooklyn Children's Museum",addr:"155 Brooklyn Ave",ll:[40.6745,-73.9437]};
BK8({d:"2026-12-07",...P77,title:"SLA & Sidewalk Cafe Review Committee",cat:"econ",h:"Liquor licenses on Franklin and Vanderbilt Aves; later hours at Wallace",
 items:["Full license: 32 North 11 Corporation, 781 Franklin Ave","Transfer (full license, sidewalk café): 554 WB LLC, 554 Vanderbilt Ave","Corporate change: Regine Restaurants LLC, 798A Franklin Ave","Method of operation change: SecondDate Hospitality d/b/a Wallace, 663 Vanderbilt Ave, to close at 2 AM and open at noon (tabled from November over noise complaints)"],
 sum:["New liquor license at 781 Franklin Ave and a transfer with sidewalk café at 554 Vanderbilt Ave","Wallace at 663 Vanderbilt Ave asks to stay open to 2 AM; held over from November after noise complaints"],
 kw:["bars & restaurants","business licenses"],tags:["liquor license","sla","sidewalk cafe","bars","franklin avenue","vanderbilt avenue","noise"],
 plain:{head:"Liquor licenses on Franklin and Vanderbilt Aves, and a bar asking to stay open until 2 AM",why:"The committee recommends to the full board whether the state should approve each license.",stage:"vote"}});
BK8({d:"2026-12-08",t:"6:00 PM",...BPL,title:"Economic Development + Environment, Sanitation & Transportation (joint)",cat:"econ",h:"Business trash pickup changes and a merchant survey",
 items:["Department of Sanitation update on commercial carting changes and commercial waste disposal","Update on commercial corridor walkabouts and the merchant needs survey"],
 sum:["Sanitation Department on changes to how businesses' trash is collected","Update on walks along shopping streets and a survey of merchants' needs"],kw:["sanitation","jobs"],tags:["sanitation","commercial waste","small business","merchants"]});
BK8({d:"2026-12-09",title:"Cannabis Committee",cat:"econ",h:"License renewal for a Franklin Ave dispensary",items:["Renewal application: OC Dispensary, 769 Franklin Ave"],sum:["License renewal for OC Dispensary at 769 Franklin Ave"],kw:["business licenses"],tags:["cannabis","dispensary","franklin avenue"]});
BK8({d:"2026-12-10",t:"6:00 PM",title:"General Board Meeting",cat:"board",place:"Concern for Independent Living",addr:"151 Rochester Ave",ll:[40.6740,-73.9283],h:"Monthly board vote; public can speak",items:["Monthly general board meeting"],sum:["Monthly full board meeting; public can speak"],kw:["full board meeting","public comment"],tags:["full board","public comment"]});
BK8({d:"2026-12-16",title:"Veterans Committee (joint with CB3 and CB16)",cat:"human",place:"Online (Zoom)",h:"Veterans"+NP,kw:["social services"],tags:["veterans"],online:{svc:"Zoom",url:"https://us02web.zoom.us/j/81442779841?pwd=oBTs9mm9KqWRnfOkTcrl4cGlzFybjY.1",id:"814 4277 9841",pass:"641179"}});
BK8({d:"2026-12-17",t:"6:00 PM",title:"Health & Human Services Committee",cat:"human",h:"Health and social services"+NP,kw:["social services"]});
BK8({d:"2026-12-28",title:"Public Safety Committee",cat:"safety",place:"77th Precinct",addr:"127 Utica Ave",ll:[40.6765,-73.9307],h:"Public safety"+NP,kw:["safety","police"]});
BK8({d:"2027-01-04",...P77,title:"SLA Committee",cat:"econ",h:"Liquor licenses"+NP,kw:["bars & restaurants","business licenses"]});
BK8({d:"2027-01-05",t:"6:00 PM",...BPL,title:"Parks, Youth & Education Committee",cat:"parks",h:"Parks, youth and schools"+NP,kw:["parks","youth","schools"]});
BK8({d:"2027-01-07",...P77,title:"Housing & Land Use Committee",cat:"landuse",h:"Housing and new buildings"+NP,kw:["housing","new buildings"]});

// ---- Brooklyn CB9 (agenda PDF)
mk({cb:309})({d:"2026-12-14",t:"7:00 PM",title:"Economic Development Committee",cat:"econ",place:"CB9 office, 890 Nostrand Ave (livestreamed on YouTube)",addr:"890 Nostrand Ave",ll:[40.6688,-73.9506],
 src:"https://www.nyc.gov/assets/brooklyncb9/downloads/pdf/2026/Economic-Development-Committee-Agenda-December2026.pdf",h:"Follow-up on the business owner breakfast",
 items:["Review of the Business Owner Breakfast: strengths and weaknesses, what we learned, follow-up email","New business: bar crawl?"],sum:["Lessons from the board's breakfast for local business owners","Idea for a neighborhood bar crawl"],kw:["jobs","bars & restaurants"],tags:["small business","economic development"]});

// ---- Queens CB6 (Google Calendar)
const QN6=mk({cb:406,place:"Online (Webex; register on the board's calendar)",addr:"CB6 office: 104-01 Metropolitan Ave",ll:[40.7104,-73.8488],src:"https://www.nyc.gov/site/queenscb6/index.page"});
QN6({d:"2026-12-07",t:"7:00 PM",title:"Aging, Health & Recovery Services Committee Briefing",cat:"human",h:"Follow-up on the affordability resource fair",items:["Debrief on the affordability resource fair","Future planning","Scheduling the next meeting"],sum:["Review of the board's affordability resource fair and plans for next steps"],kw:["seniors","social services"],tags:["seniors","health","resource fair"]});
QN6({d:"2026-12-21",t:"8:00 PM",title:"Environmental Protection & Sanitation Committee Briefing",cat:"services",h:"Environment and trash"+NP,kw:["sanitation","pollution"]});

// ---- Queens CB13 (Google Calendar)
mk({cb:413})({d:"2026-12-07",t:"7:00 PM",title:"Land Use Committee",cat:"landuse",place:"Online (Zoom)",addr:"CB13 office: 219-41 Jamaica Ave",ll:[40.719,-73.7348],src:"https://www.nyc.gov/site/queenscb13/meetings/meetings.page",
 h:"New buildings"+NP,kw:["new buildings"],online:{svc:"Zoom",url:"https://us06web.zoom.us/j/86049666444?pwd=W9OyXt4zyxwgwnlXZmuebbcQ0Yb01m.1",id:"860 4966 6444",pass:"660867"}});


// ---- boards with nothing left in the window: directory-schedule entries
const sch=(o)=>mk({st:"schedule",place:"Location not posted yet",kw:["full board meeting"],tags:["full board"],title:"Monthly Board Meeting",cat:"board",h:"Monthly board meeting"})(o);
sch({cb:201,d:"2026-12-17",t:"6:00 PM",addr:"CB1 office: 3024 3rd Ave",ll:[40.8205,-73.9118],src:"https://www.nyc.gov/site/bronxcb1/calendar/calendar.page",items:["Estimated date: the directory lists the last Thursday (Dec 31); in November the board met the Thursday before the holiday. Confirm with the board"],sum:["Monthly full board meeting; date estimated, confirm with the board"]});
sch({cb:212,d:"2027-01-28",t:"7:00 PM",addr:"CB12 office: 4101 White Plains Rd",ll:[40.8885,-73.8607],src:"https://www.nyc.gov/site/bronxcb12/index.page",items:["Fourth-Thursday slot per the city's community board directory; no December meeting posted (Dec 24 is Christmas Eve)"],sum:["Monthly full board meeting","Fourth-Thursday slot per the city directory"]});
sch({cb:402,d:"2027-01-07",t:"6:30 PM",addr:"CB2 office: 43-22 50th St",ll:[40.7425,-73.9177],src:"https://www.nyc.gov/site/queenscb2/meetings/meeting-agendas-minutes.page",items:["First-Thursday slot per the city's community board directory"],sum:["Monthly full board meeting","First-Thursday slot per the city directory"]});
sch({cb:410,d:"2027-01-07",t:"7:00 PM",addr:"CB10 office: 115-01 Lefferts Blvd",ll:[40.6862,-73.8236],src:"https://www.nyc.gov/site/queenscb10/meetings/agendas-minutes.page",items:["First-Thursday slot per the city's community board directory; December met at Old Mill Yacht Club, 163-15 Cross Bay Blvd"],sum:["Monthly full board meeting and public hearing","First-Thursday slot per the city directory"]});
// ---- plain-language fixes on existing entries
const fx=(cb,d,fn)=>D.MEETINGS.filter(m=>m.cb===cb&&m.d===d).forEach(fn);
const rep=(a,b)=>m=>{m.sum=m.sum.map(x=>x.replace(a,b));if(m.plain){m.plain.why=m.plain.why.replace(a,b);m.plain.head=m.plain.head.replace(a,b)}};
fx(501,"2026-12-08",rep("items from Land Use","items from its building and development committee"));
fx(103,"2026-12-09",rep("St. Mark's Church, a landmark","St. Mark's Church, a protected historic church"));
fx(101,"2026-12-10",rep("the city's landmarks agency","the city's historic preservation agency"));
fx(501,"2027-01-05",rep("Zoning, building and land use items","New buildings and development items"));

// ---- validate
D.MEETINGS.sort((a,b)=>a.d.localeCompare(b.d)||a.t.localeCompare(b.t)||a.cb-b.cb);
const req=["h","cb","d","t","title","cat","place","addr","ll","st","items","sum","kw","tags","src"];
const JAR=/\b(rezon|zoning|land use|ulurp|sla\b|dot\b|landmark|quality of life)/i;let bad=0;
for(const m of D.MEETINGS){const miss=req.filter(k=>m[k]==null);if(miss.length){console.log("MISSING",miss,m.cb,m.d,m.title);bad++}
 if(!D.BOARDS[m.cb]){console.log("BAD CB",m.cb);bad++}
 m.kw.forEach(k=>{if(!D.KW[k]){console.log("BAD KW",k,m.cb,m.d);bad++}});
 if(m.online&&!/^https:\/\/([a-z0-9-]+\.)*(zoom\.us|webex\.com|teams\.microsoft\.com)\//.test(m.online.url)){console.log("BAD ONLINE",m.cb,m.d);bad++}
 const plainTxt=[m.h,...m.sum,...(m.plain?[m.plain.head,m.plain.why]:[])].join(" ");if(JAR.test(plainTxt)){console.log("JARGON",m.cb,m.d,plainTxt.match(JAR)[0]);bad++}
 if(!/^\d{4}-\d\d-\d\d$/.test(m.d)||!/^(\d{1,2}:\d\d [AP]M|Time TBC)$/.test(m.t)){console.log("BAD DT",m.cb,m.d,m.t);bad++}}
const noM=Object.keys(D.BOARDS).filter(cb=>!D.MEETINGS.some(m=>m.cb==cb));if(noM.length)console.log("NO MEETINGS",noM.join(","));
if(bad)process.exit(1);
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
