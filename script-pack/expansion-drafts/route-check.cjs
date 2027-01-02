// node route-check.cjs [D418 | B13 | Y | --audit]，导演稿，只读。
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const chapters=[
 "江城大学-18-给你留了第一排.md",
 "江城大学-19-你替谁留了那一票.md",
 "江城大学-20-他这次提前到了.md",
 "江城大学-21-那把椅子一直空着.md",
 "江城大学-22-那半句话，你问我呀.md",
 "江城大学-23-两班船，只赶得上一班.md",
 "江城大学-24-窗里那句话.md",
 "江城大学-25-门留一条缝.md",
 "江城大学-26-先问我几点下班.md",
 "江城大学-27-借来的十分钟-第一周.md",
 "江城大学-27-她主动空出来的两个晚上-第二周.md",
 "江城大学-27-多出来的那把椅子-十二月下半月.md",
 "江城大学-28-请明年的我来听-一月第一周.md",
 "江城大学-28-先听我讲完-一月第二周.md"
];
const han=s=>(s.match(/\p{Script=Han}/gu)||[]).length;
const fmt=n=>'D'+String(n).padStart(3,'0');
const raw=chapters.flatMap(f=>read('../'+f).split(/^## /m).slice(1));
const days=new Map();
for(const section of raw){
 const m=section.split('\n',1)[0].match(/(\d+)月(\d+)日/);
 assert(m,section.slice(0,50));
 const month=+m[1],day=+m[2];
 const i=(Date.UTC(month===1?2027:2026,month-1,day)-Date.UTC(2026,1,23))/86400000+1;
 if(days.has(i))assert.equal(i,281);
 days.set(i,(days.get(i)||'')+'\n'+section);
}
assert.equal(days.size,326);
const body=Array.from({length:326},(_,i)=>days.get(i+1).replace(/^\s*\[.*$/gm,'').replace(/<a [^>]+><\/a>/g,'').replace(/\[([^\]]+)\]\([^)]+\)/g,'$1'));
const people=['千花','倩云','宁欣','悠米','沫兮','程潇','苏玫','倩倩','雅琳','梦莹','婉瑜','娇薰|小薰','萧雪'];
const counterpart=/尼克|黑老师|黑先生|黑爹/;
const gap=hits=>[...hits,327].map((n,i)=>[(hits[i-1]||0)+1,n-1]).sort((x,y)=>y[1]-y[0]-x[1]+x[0])[0];
const label=hits=>{let [a,b]=gap(hits);return fmt(a)+'–'+fmt(b)+' ('+(b-a+1)+')'};
function audit(){
 console.log(chapters.length,'册',raw.length,'日标题',days.size,'天，单日汉字上界含标题',Math.max(...body.map(han)));
 for(const name of people){
  const re=new RegExp(name),on=[],part=[],line=[];
  body.forEach((s,i)=>{
   if(!re.test(s))return;
   on.push(i+1);
   const both=t=>re.test(t)&&counterpart.test(t);
   if(s.split(/^### /m).some(both))part.push(i+1);
   if(s.split('\n').some(both))line.push(i+1);
  });
  console.log(name,on.length,label(on),'同节',part.length,label(part),'同行',line.length);
 }
 for(const f of fs.readdirSync(path.join(__dirname,'../supplement')).filter(f=>/^(倩云(私人课(第二课)?|学英语|百老汇篇|拉斯维加斯之夜)|悠米四阶段|程潇关键一票|婚礼以后)-原文\.md$/.test(f))){
  const s=read('../supplement/'+f);
  console.log(f,han(s),f.startsWith('悠米')?s.split(/阶段[1-4]\s*\n/).slice(1).map(han):'');
 }
}
const arg=process.argv[2];
if(require.main===module&&arg==='--audit'){audit();process.exit(0)}
const source=read('route-pacing.md'),calendar=read('daily-calendar.md');
const table=source.split('\n').filter(s=>s.startsWith('| ')).map(s=>s.split('|').slice(1,-1).map(x=>x.trim()));
const lines=table.filter(t=>/^[BQZY]\d+$/.test(t[0]));
const keyOf=row=>row[1].slice(1,5);
const dayOf=id=>keyOf(lines.find(t=>t[0]===id));
const side=table.filter(t=>/（\d+／\d+）/.test(t[0]));
const overrides=new Map(table.filter(t=>/^D\d{3}$/.test(t[0])&&t.length===2));
const group=t=>t[0].slice(0,2);
assert.equal(new Set(lines.map(t=>t[0])).size,lines.length);
assert.equal(lines.length,124);
assert.equal(side.length,29);
assert.equal(new Set(side.map(t=>t[0])).size,9);
const usable=r=>'日续固移长'.includes(r[2]);
const expected={B:[1,49,54,60,286],Q:[14,83,135,344,366],Z:[7,78,105,382,385],Y:[1,228,299,399,449]};
let remaining=0,stats=[];
for(const [name,first] of Object.entries(expected)){
 const person=lines.filter(t=>t[0][0]===name);
 assert.deepEqual(person.map(keyOf),person.map(keyOf).sort());
 let counts=[];
 for(let i=0;i<=4;i++){
  const g=person.filter(t=>group(t)===name+i);
  assert(g.length>=5,name+i);
  assert.equal(keyOf(g[0]),fmt(first[i]));
  g.forEach((r,j)=>{
   assert.equal(r[0],name+i+(j+1));
   assert.equal(r.length,5);
   assert(r[2].length===1&&'日续固移长纲新'.includes(r[2]));
   if(usable(r))assert(r[3].includes(']('),r[0]);
  });
  let have=g.filter(usable).length;
  remaining+=Math.max(0,5-have);
  counts.push(have+'/'+g.length);
 }
 assert(source.includes('|'+counts.join('|')+'|'));
 stats.push(name+' '+counts.join(' '));
}
assert.equal(lines.filter(usable).length,104);
assert.equal(lines.filter(r=>r[2]==='纲').length,11);
assert.equal(lines.filter(r=>r[2]==='新').length,9);
assert.equal(remaining,12);
const anchors=new Map();
for(const m of source.matchAll(/\]\(([^)]+)\)/g)){
 const [file,key]=m[1].split('#');
 if(!anchors.has(file))anchors.set(file,file?read(file):source);
 if(key)assert(anchors.get(file).includes('id="'+key+'"'),m[1]);
}
const sequence=ids=>ids.slice(1).forEach((id,i)=>assert(dayOf(id)>dayOf(ids[i]),id));
sequence(['B31','Q31','Z31','Y31']);
sequence(['B41','Q41','Z41','Y41']);
sequence(['Q13','Q15','Q25','Q27','Q28','Q29','Q31','Q32','Q33','Q34','Q35','Q41','Q42','Q43','Q44','Q45']);
sequence(['Y09','Y11','Y21','Y31','Y33','Y41','Y42','Y43','Y44','Y45']);
sequence(['Z211','Z212','Z31','Z32','Z34','Z41']);
assert.equal(lines.filter(t=>t[0][0]==='Z'&&t[3].includes('N17')).length,1);
assert.equal(lines.filter(t=>t[2]==='固').length,10);
const novels=lines.filter(t=>t[2]==='长').map(r=>{
 const f=read(r[0]+'.md'),body=f.split('## 正文\n')[1].split('## 接档')[0];
 assert(f.includes(keyOf(r))&&f.includes('## 接档'));
 assert(han(body)>5000,r[0]);
 assert(source.includes(han(body).toLocaleString('en-US')));
 return r[0]+' '+han(body);
});
function forDay(id){
 const i=Number(id.slice(1));assert(id===fmt(i)&&i>=1&&i<=493,'D001–D493');
 const block=[id+' 长线导演提示。先核角色实际选择，未成就留原档，不直接转阶段。'];
 if(overrides.has(id))block.push(overrides.get(id));
 if(i>=180&&i<344)block.push('倩云尚未确认交往。旧日对应的男友称呼、首联、家人公开、私密视频及后续推定停用。');
 if((i>=234&&i<=240)||(i>=281&&i<=288))block.push('倩云若在美国，撤本地同场。请假、往返、时差单独计。');
 if(i>298&&i<366)block.push('不使用旧 D298 的厨房影像和观后反应。');
 if(i>=162&&i<379)block.push('宁欣按新档未确定最终关系。正典与小说的初次时点不能合并。90 前禁止黑先生正式出面收束。');
 if(i>=143&&i<228)block.push('悠米持有证据不等于尼克也有。只按实际告知的部分演。');
 if(i>=222&&i<449)block.push('停用小说 D222 的私情告知及其下游默认知情。仅按实际触发的原稿和白亲耳听到的内容续写。');
 const rows=[...lines,...side].filter(r=>keyOf(r)===id);
 block.push(...rows.map(t=>t.join(' · ')));
 if(rows.length===0)block.push('无加场。');
 block.push('其他强制主线与并行行动查 daily-calendar.md#'+id+'。勿直接拼接冲突旧文。');
 return block.join('\n');
}
for(let i=1;i<=493;i++){
 const d=fmt(i);assert(calendar.includes('id="'+d+'"'));assert(forDay(d).startsWith(d));
}
assert(!forDay('D180').includes('愿意跟我交往'));
assert(forDay('D168').includes('外套与毛线'));
assert(forDay('D226').includes('Y09'));
assert(forDay('D223').includes('停用'));
assert(forDay('D235').includes('撤本地同场'));
assert(forDay('D298').includes('图书馆'));
assert(forDay('D385').includes('N17'));
assert(!forDay('D384').includes('N17'));
assert(!forDay('D418').includes('电影里的丈夫'));
assert(forDay('D355').includes('Q34'));
for(const [id,day] of Object.entries({Q32:'D346',Q33:'D351',Q35:'D362',Q42:'D394',Q43:'D417',Q44:'D445',Q45:'D479'})){
 assert.equal(dayOf(id),day);
 assert(forDay(day).includes(id));
}
for(const [day,id] of [['D399','Q42'],['D418','Q43'],['D448','Q44']])assert(forDay(day).includes(id));
assert(forDay('D418').includes('Y33'));
for(const [id,day] of Object.entries({Y42:'D460',Y43:'D469',Y44:'D481',Y45:'D488'})){
 assert.equal(dayOf(id),day);
 assert(forDay(day).includes(id));
}
assert(forDay('D489').includes('复验'));
assert(forDay('D490').includes('F87'));
module.exports={forDay};
if(require.main===module){
if(!arg)console.log([...stats,'124 个排位，104 个有底本，每格五场还差 '+remaining+' 场底本。',novels.join('，')+' 正文汉字。493 天提示与引用通过。'].join('\n'));
else if(/^D\d{3}$/.test(arg))console.log(forDay(arg));
else if(/^[BQZY]$/.test(arg))console.log(lines.filter(t=>t[0][0]===arg).map(t=>t.join(' · ')).join('\n'));
else{
 const row=lines.find(t=>t[0]===arg);assert(row,'用法 node route-check.cjs [D418 | B13 | Y | --audit]');
 if(row[2]==='长')process.stdout.write(read(arg+'.md'));
 else console.log(row.join(' · '));
}

}
