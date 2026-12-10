// Plain-language lines describe what is on the agenda, never what is not ("no vote", "nothing is up for a vote").
// The stage field already says whether the board votes.
const fs=require('fs'),vm=require('vm');let txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({UPDATED,JOIN,BOARDS,CATS,GRP,STAGES,INTERESTS,KW,SYN,ZIPS,SHAPES,MEETINGS})');
const W=[
[106,"2026-12-07","The transportation department reports, and the committee talks through Citi Bike age limits, more traffic cameras near the Queens Midtown Tunnel and closing a service road link at East 20th St."],
[302,"2026-12-10","Fort Greene Park's conservancy shares how it plans to care for the park and nearby open space over the long term."],
[103,"2026-12-10","Hear where the East Side Greenway connector, the flood protection work along the East River and Two Bridges, and the Children's Magical Garden stand, plus park upkeep news."],
[106,"2026-12-10","A treatment center plans to open at 32 E 39th St, and the committee keeps talking about the AMC Kips Bay theater closing."],
[101,"2026-12-15","Pier 17's operator and the city's development agency update the committee on waterfront public space, and the Downtown Alliance shows a winter art installation."],
[106,"2026-12-15","The committee looks at a City Council bill on storefront leases and state bills to let grocery stores sell wine and liquor."],
[314,"2026-12-17","A regional planner presents the long-range transportation plan for the New York area, and the committee continues work on the South of Prospect neighborhood plan."],
[314,"2026-12-22","Class Size Matters presents a report on class sizes, and the committee plans its youth resource fair and continues the South of Prospect neighborhood plan."]];
let n=0;
for(const [cb,d,why] of W){const ms=D.MEETINGS.filter(m=>m.cb===cb&&m.d===d&&m.plain&&/no vote|nothing is up for a vote/i.test(m.plain.why));
 if(ms.length!==1){console.log("MISS",cb,d,ms.length);process.exitCode=1;continue}ms[0].plain.why=why;n++}
D.MEETINGS.forEach(m=>{const i=m.sum.indexOf("Informational; no vote");if(i>=0){m.sum.splice(i,1);n++}});
const bad=D.MEETINGS.filter(m=>/no vote|nothing is up for|not up for a vote/i.test(JSON.stringify([m.h,m.sum,m.plain])));
if(bad.length){console.log("still negative",bad.map(m=>m.cb+" "+m.d));process.exitCode=1}
console.log("rewritten",n);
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
