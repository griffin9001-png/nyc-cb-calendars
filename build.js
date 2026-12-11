// Builds one subscribable calendar feed per community board from data.js.
// Render runs: node build.js  (publish directory: public)
const fs=require('fs'),vm=require('vm'),path=require('path');
const D=vm.runInNewContext(fs.readFileSync(path.join(__dirname,'data.js'),'utf8')+';({UPDATED,BOARDS,MEETINGS})');
const out=path.join(__dirname,'public');fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(path.join(out,'cal'),{recursive:true});
const f2=n=>String(n).padStart(2,'0');
function nyOff(d){const p=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',timeZoneName:'shortOffset',year:'numeric'}).formatToParts(new Date(d+'T17:00:00Z')).find(x=>x.type==='timeZoneName').value;const k=/GMT([+-])(\d+)/.exec(p);return k?(k[1]==='-'?-1:1)*(+k[2]):-5}
const z=i=>new Date(i).toISOString().replace(/[-:]/g,'').replace(/\.\d+/,'');
const esc=t=>String(t).replace(/\\/g,'\\\\').replace(/;/g,'\;').replace(/,/g,'\\,').replace(/\r?\n/g,'\\n');
const fold=l=>{const o=[];let s=l;while(Buffer.byteLength(s)>74){let n=74;while(Buffer.byteLength(s.slice(0,n))>74)n--;o.push(s.slice(0,n));s=' '+s.slice(n)}o.push(s);return o.join('\r\n')};
const city=cb=>{const b=D.BOARDS[cb].boro;return b==='Brooklyn'||b==='Queens'?b:'New York'};
const bname=cb=>`${D.BOARDS[cb].boro} Community Board ${cb%100}`;
const hash=s=>{let h=0;for(const c of s)h=(h*31+c.charCodeAt(0))>>>0;return h.toString(36)};
const now=z(new Date().toISOString());
const today=new Date().toLocaleDateString('en-CA',{timeZone:'America/New_York'});
function vevent(m){const x=/(\d+):(\d+) (AM|PM)/.exec(m.t);const head=(m.h||m.title).replace(/: agenda not posted yet$/,'');
 const loc=(/not posted|tbc|varies/i.test(m.place)?'':m.place+', ')+m.addr.replace(/^CB\d+ office:\s*/,'')+', '+city(m.cb)+', NY';
 const det=`${bname(m.cb)}: ${m.title}\n${m.sum.map(s=>'- '+s).join('\n')}${m.st==='schedule'?"\nBased on the board's regular schedule; confirm before going.":''}${x?'':'\nTime not posted yet; check the notice.'}\nNotice: ${m.src}`;
 const L=['BEGIN:VEVENT',`UID:cb${m.cb}-${m.d}-${hash(m.title)}@nyc-cb-calendars`,`DTSTAMP:${now}`];
 if(x){const h=+x[1]%12+(x[3]==='PM'?12:0),o=nyOff(m.d),os=(o<0?'-':'+')+f2(Math.abs(o))+':00';L.push(`DTSTART:${z(`${m.d}T${f2(h)}:${x[2]}:00${os}`)}`,`DTEND:${z(`${m.d}T${f2(h+2)}:${x[2]}:00${os}`)}`)}
 else{const n=new Date(m.d+'T12:00:00Z');n.setUTCDate(n.getUTCDate()+1);L.push(`DTSTART;VALUE=DATE:${m.d.replace(/-/g,'')}`,`DTEND;VALUE=DATE:${n.toISOString().slice(0,10).replace(/-/g,'')}`)}
 L.push(`SUMMARY:${esc(head+(m.st==='schedule'?' (confirm)':''))}`,`LOCATION:${esc(loc)}`,`DESCRIPTION:${esc(det)}`,`URL:${m.src}`,`STATUS:${m.st==='schedule'?'TENTATIVE':'CONFIRMED'}`,'END:VEVENT');return L}
const idx=[];
for(const cb of Object.keys(D.BOARDS).map(Number)){const ms=D.MEETINGS.filter(m=>m.cb===cb&&m.d>=today);
 const L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//NYC Community Board Meetings//EN','CALSCALE:GREGORIAN','METHOD:PUBLISH',`X-WR-CALNAME:${esc(bname(cb)+' meetings')}`,`X-WR-CALDESC:${esc('Upcoming public meetings of '+bname(cb)+' ('+D.BOARDS[cb].n+'). Updated weekly.')}`,'X-WR-TIMEZONE:America/New_York','REFRESH-INTERVAL;VALUE=DURATION:PT12H','X-PUBLISHED-TTL:PT12H',...ms.flatMap(vevent),'END:VCALENDAR'];
 fs.writeFileSync(path.join(out,'cal',cb+'.ics'),L.map(fold).join('\r\n')+'\r\n');idx.push(`<li><a href="${cb}.ics">${bname(cb)}</a> (${ms.length} upcoming)</li>`)}
fs.writeFileSync(path.join(out,'cal','index.html'),`<!doctype html><meta charset="utf-8"><title>NYC community board calendar feeds</title><h1>NYC community board calendar feeds</h1><p>Data updated ${D.UPDATED}. Subscribe to a feed in your calendar app to get every upcoming meeting for that board.</p><ul>${idx.join('')}</ul>`);
// The meeting finder page itself, served at the site root.
const site=path.join(__dirname,'site.html');
if(fs.existsSync(site)){let h=fs.readFileSync(site,'utf8');const gc=(process.env.GOATCOUNTER_CODE||'').trim();
 if(gc)h=h.replace('const GC=""',`const GC=${JSON.stringify(gc)}`);
 fs.writeFileSync(path.join(out,'index.html'),h);fs.copyFileSync(path.join(__dirname,'data.js'),path.join(out,'data.js'));fs.copyFileSync(path.join(__dirname,'d3.min.js'),path.join(out,'d3.min.js'));fs.copyFileSync(path.join(__dirname,'geo.js'),path.join(out,'geo.js'));if(fs.existsSync(path.join(__dirname,'gov.js')))fs.copyFileSync(path.join(__dirname,'gov.js'),path.join(out,'gov.js'));const tea=path.join(__dirname,'tea.html');if(fs.existsSync(tea)){let t=fs.readFileSync(tea,'utf8');if(gc)t=t.replace('</head>',`<script data-goatcounter="https://${gc}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>\n</head>`);fs.mkdirSync(path.join(out,'tea'),{recursive:true});fs.writeFileSync(path.join(out,'tea','index.html'),t)}if(fs.existsSync(path.join(__dirname,'digest.js')))fs.copyFileSync(path.join(__dirname,'digest.js'),path.join(out,'digest.js'));for(const f of ['hot_items.json']){const src=path.join(__dirname,'data',f);if(fs.existsSync(src))fs.copyFileSync(src,path.join(out,f))}}
console.log('built',idx.length,'feeds');
