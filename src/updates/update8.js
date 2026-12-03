const fs=require('fs'),vm=require('vm');const txt=fs.readFileSync('data.js','utf8');
const NP=": agenda not posted yet",MB="Monthly board meeting",MV="Monthly board vote; public can speak";
const H=["Liquor licenses for local bars","Parks and arts"+NP,MV,"Street fairs and sidewalks"+NP,"Local business"+NP,
"New housing at 667 Kent Ave; North Brooklyn's industrial zone","Parks, trash and environment","Social services and community health","Parks, trees and neighborhood beautification","Streets and street event permits"+NP,
MV,"Streets and transit"+NP,MV,"Police and safety"+NP,"New buildings and housing"+NP,
"Future of the McCarren Park asphalt field","Year-end update from local police precincts","New buildings, historic buildings and housing"+NP,"Street safety and parks"+NP,"Housing and block association issues",
"World Trade Center area issues"+NP,"Liquor licenses for local bars","Mental health programs and school reports","Housing, health and social services"+NP,"Issues for older residents"+NP,
"Housing and social services"+NP,"Health and environment"+NP,"Newtown Creek cleanup, flooding and truck pollution","Schools and youth programs","New buildings, historic buildings and housing"+NP,
"The city's Affordable Housing Fast Track program","Proposals for new buildings","Environment and flood protection"+NP,"Street events and flood protection"+NP,"13 new liquor license requests",
"Streets and transit"+NP,"Traffic and transit"+NP,"Monthly board vote and public hearing","12-story building on 86th St, battery site and Shore Pkwy","District budget priorities",
"Schools and culture"+NP,"Outdoor dining applications","Schools and social services","Williamsburg Bridge safety, carshare and night deliveries","Business and liquor licenses"+NP,
"Veterans benefits and resources","Parks and arts"+NP,"Neighborhood planning","Liquor licenses and permits"+NP,"New buildings and housing"+NP,
"Request to build bigger at 62-64 Third Ave",MV,"Liquor licenses"+NP,"Committee reports and board votes","Resident planning"+NP,
"Schools and youth programs","Historic buildings"+NP,"East Side Greenway link at 14th St",MB,"Schools and youth"+NP,
MB,"Public hearing on industrial use at 1900 Shore Pkwy","City services planning"+NP,"Health talk for older residents","New buildings and local business"+NP,
"Cannabis shop applications","Board leadership business","Police and neighborhood complaints",MB,"Board leadership meeting",
MB,"Monthly board vote and public hearing","New buildings and housing",MB+" (in person only)",MV,
MB,MB,MB,"Monthly board vote and public hearing",MB,
MB+" (date tentative)","Veterans issues"+NP,"Monthly board meeting and public hearing",MB,MV,
MV,MV,MB,"Streets, buses and traffic safety","Streets, buses and parking",
MB,MB,MB,"Schools, libraries and youth programs",MB+" (date unconfirmed)"];
const D=vm.runInNewContext(txt+';({MEETINGS})');if(H.length!==D.MEETINGS.length)throw H.length+" vs "+D.MEETINGS.length;
let out=txt.slice(0,txt.indexOf('const MEETINGS=['))+'const MEETINGS=[\n'+D.MEETINGS.map((m,i)=>JSON.stringify({h:H[i],...m})).join(",\n")+"\n];\n";
out=out.replace('MEETINGS schema: {cb','MEETINGS schema: {h (short plain headline of what is discussed, under ~8 words; add ": agenda not posted yet" when no agenda), cb');
fs.writeFileSync('data.js',out);console.log("ok",H.length);
