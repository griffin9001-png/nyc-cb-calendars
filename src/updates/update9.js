const fs=require('fs');let t=fs.readFileSync('data.js','utf8');
const JOIN={Brooklyn:{open:true,term:"2027",deadline:"2027-02-08",note:"Applications for 2027 are open until February 8, 2027 at 11:59 PM. After you apply, the Borough President's team schedules a short video call.",url:"https://www.brooklynbp.nyc.gov/community-boards/",who:"Brooklyn Borough President"},
Manhattan:{open:false,term:"2027",deadline:null,note:"The 2026 round is closed. The next round is expected to open in late 2026 or early 2027, usually with a deadline in late February. You send an application and a resume, then a screening panel reviews it and the Borough President's staff interviews candidates.",url:"https://www.manhattanbp.nyc.gov/communityboards/",who:"Manhattan Borough President"}};
t=t.replace(/(const UPDATED=[^;]*;\n)/,`$1const JOIN=${JSON.stringify(JOIN)};\n`);
t=t.replace('MEETINGS schema:','JOIN: per-borough board application status {open, term, deadline (YYYY-MM-DD or null), note, url, who}; checked each refresh.\n// MEETINGS schema:'.replace('// //','//'));
fs.writeFileSync('data.js',t);
