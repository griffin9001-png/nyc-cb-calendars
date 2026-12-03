const fs=require('fs'),vm=require('vm');const txt=fs.readFileSync('data.js','utf8');
const D=vm.runInNewContext(txt+';({INTERESTS})');const I=D.INTERESTS;
const env=I.find(i=>i.id=="env");env.c=env.c.filter(x=>x!="sanitation");
I.splice(I.indexOf(env)+1,0,{id:"clean",e:"🗑️",l:"Trash & clean streets",s:"garbage pickup, litter, rats, recycling",k:["sanitation","trash","garbage","litter","rats","compost","recycling","street cleaning"],c:["sanitation"],g:"parks"});
fs.writeFileSync('data.js',txt.replace(/const INTERESTS=.*;\n/,'const INTERESTS='+JSON.stringify(I)+';\n'));console.log(I.length);
