// Point "View full details" (src) at the most specific page: the meeting's agenda file or event page where one exists,
// otherwise the board calendar that shows the event with its description.
const fs=require('fs'),vm=require('vm');let txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,JOIN,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
let n=0;const set=(cb,d,re,src)=>{const ms=D.MEETINGS.filter(m=>m.cb===cb&&(d===null||m.d===d)&&re.test(m.title));if(!ms.length){console.log("MISS",cb,d,re);process.exitCode=1}ms.forEach(m=>{if(m.src!==src){m.src=src;n++}})};
const MN7DOC="https://docs.google.com/document/d/1etoS315bK_W3UKgGoW5-aS3GSkbC34ywK6NFDNld6-U/edit";
// agenda files and event pages
set(302,"2026-12-09",/Executive/,"https://drive.google.com/file/d/1NX2XZP23_10mXa9PJsZtFgR5zBml4i8n/view");
set(302,"2026-12-10",/Parks/,"https://drive.google.com/file/d/1KF6-SMFHIrLUHnH1MBAaxCTcYEv6Nlit/view");
set(107,"2026-12-08",/Transportation/,MN7DOC);set(107,"2026-12-10",/Preservation/,MN7DOC);set(107,"2026-12-21",/Parks/,MN7DOC);
set(311,"2026-12-07",/Planning/,"https://www.brooklyncb11.org/event/planning-and-zoning-committee-7/");
set(311,"2026-12-10",/General Meeting/,"https://www.brooklyncb11.org/event/general-meeting-and-public-hearing-2/");
set(102,"2026-12-08",/Education/,"https://cbmanhattan.cityofnewyork.us/cb2/event/education-human-services-antony-wong-chair-2/");
set(102,"2026-12-08",/Outdoor Dining/,"https://cbmanhattan.cityofnewyork.us/cb2/event/outdoor-dining-working-group-valerie-de-la-rosa-chair-stella-fitzgerald-vice-chair-32/");
set(102,"2026-12-17",/Full Board/,"https://cbmanhattan.cityofnewyork.us/cb2/event/full-board-valerie-de-la-rosa-chair-14/");
set(401,"2026-12-15",/Full Board/,"https://www.nyc.gov/assets/queenscb1/downloads/pdf/2026/2026-Full-Board-Memo-12-15F.pdf");
set(405,"2026-12-09",/Board/,"https://www1.nyc.gov/assets/queenscb5/downloads/pdf/agendas/BoardMeetingNoticeDec9-2026REV.pdf");
// boards whose agendas sit in Google Calendar event descriptions: link the page that embeds that calendar, not the homepage
const cal={308:"https://www.brooklyncb8.org/meetings/",406:"https://www.nyc.gov/site/queenscb6/calendar/calendar.page",303:"https://www.nyc.gov/site/brooklyncb3/calendar/calendar.page",413:"https://www.nyc.gov/site/queenscb13/calendar/calendar.page"};
const generic=/(index\.page|\.org\/?$|meetings\/meetings\.page)$/;
D.MEETINGS.forEach(m=>{if(cal[m.cb]&&generic.test(m.src)&&m.src!==cal[m.cb]){m.src=cal[m.cb];n++}});
console.log("src updated",n);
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
`);
