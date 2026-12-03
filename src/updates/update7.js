const fs=require('fs'),vm=require('vm');let txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({INTERESTS})');const I=D.INTERESTS;const g=id=>I.find(i=>i.id==id);
g("safety").k=["police","precinct","nypd","crime","public safety","corrections","fire","emergency"];g("safety").c=["public safety"];
g("bars").c=["sla","liquor","outdoor dining"];g("bars").k.push("bars & restaurants");
txt=txt.replace(/const INTERESTS=.*;\n/,'const INTERESTS='+JSON.stringify(I)+';\n');fs.writeFileSync('data.js',txt);
const M=vm.runInNewContext(txt+';({MEETINGS})').MEETINGS;
for(const i of I){const n=M.filter(m=>{const h=(m.tags.join(" ")+" "+m.sum.join(" ")+" "+m.items.join(" ")).toLowerCase();return i.k.some(w=>h.includes(w))||i.c.some(w=>m.title.toLowerCase().includes(w))});console.log(i.l,n.length,["safety","bars","biz","arts"].includes(i.id)?n.map(m=>m.cb+" "+m.title).join("; "):"")}
