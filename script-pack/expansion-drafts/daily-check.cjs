// 纯文本校验、按日取稿。资料只交给主持人，工具不会生成对话或写入存档。
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const cal=read('daily-calendar.md'),pov=read('daily-pov.md'),intro=read('daily-spine.md'),rules=read('daily-main.txt');
const byId=new Map(),memo=new Map(),weeks=new Map(),people=new Map();
const refs=t=>[...t.matchAll(/daily-pov\.md#(V\d{3}[bc]?)/g)].map(m=>m[1]);
const num=i=>'D'+String(i).padStart(3,'0');
let week;
for(const line of cal.split('\n')){
 if(line.startsWith('**W'))week=line;
 const m=line.match(/<a id="(D\d{3})"><\/a>(D\d{3})　(\d\d-\d\d)/);
 if(!m)continue;
 const [_,id,label,date]=m,i=byId.size+1,iso=new Date(Date.UTC(2026,1,22+i)).toISOString().slice(0,10);
 assert.equal(id,num(i));assert.equal(label,id);assert.equal(date,iso.slice(5),id);
 assert(week?.startsWith('**W'+String(Math.ceil(i/7)).padStart(2,'0')+'　'),id);
 const fields=line.split('|').slice(1,-1).map(f=>f.trim());
 assert.equal(fields.length,5,id);assert(fields.every(Boolean));assert(fields[2].includes(' · '));
 assert.equal(fields[0].includes('提案'),i>326);
 weeks.set(week.split('　')[0],week);byId.set(id,{id,line,week,iso,fields});
}
assert.equal(byId.size,493);assert.equal(weeks.size,71);
for(const block of pov.split(/(?=<a id="V)/).slice(1)){
 const key=block.match(/^<a id="(V\d{3}[bc]?)"/)[1],name=block.match(/^## (.*?)｜/m)[1];
 assert(!memo.has(key),key);
 const day=byId.get('D'+key.slice(1,4));assert(day&&refs(day.line).includes(key),key);
 const target=block.match(/\*\*下一处核对\*\*　\[(D\d{3})\]/)[1];
 assert(target>day.id&&byId.has(target),key);
 assert(block.includes(day.iso)&&block.includes('**实况与替换**')&&/^> .{30,}/m.test(block));
 memo.set(key,block.split('\n').slice(2).join('\n').trim());
 people.set(name,(people.get(name)||0)+1)
}
assert.equal(memo.size,35);assert.equal(people.size,13);
for(const n of ['张宁欣','白千花','蔡倩云','夏悠米'])assert.equal(people.get(n),['白千花','夏悠米'].includes(n)?7:6);
const storyFiles=['fourth-lane.md','three-choices.md'];
const scenes=new Map();
const sceneRefs=t=>[...t.matchAll(/\]\(\.\/(?:fourth-lane|three-choices)\.md#([NT]\d\d)\)/g)].map(m=>m[1]);
for(const file of storyFiles){
 const group=file===storyFiles[0]?'N':'T';
 const blocks=read(file).split(/(?=<a id="[NT]\d\d">)/).slice(1);
 assert.equal(blocks.length,group==='N'?23:18);
 blocks.forEach((block,index)=>{
  const code=group+String(index+1).padStart(2,'0');
  assert(block.startsWith('<a id="'+code+'"></a>'));
  const d=block.match(/\[D\d{3}\]\(\.\/daily-calendar\.md#(D\d{3})\)/)[1];
  assert(byId.get(d).line.includes('['+code+'](./'+file+'#'+code+')'),code);
  assert(!scenes.has(code));scenes.set(code,block.split('\n').slice(2).join('\n').trim());
 });
}
assert.equal(sceneRefs(cal).length,41);
assert.deepEqual(sceneRefs(byId.get('D385').line),['N17','N18','N19','N20']);
assert(scenes.get('N16').includes('还能分开')&&scenes.get('N18').includes('亲眼看一次'));
assert(scenes.get('N19').includes('亲口')||scenes.get('N19').includes('我愿意做'));
assert(scenes.get('N20').includes('恢复两人'));
const files={'daily-calendar.md':cal,'daily-pov.md':pov,'daily-spine.md':intro,'daily-main.txt':rules,'daily-check.cjs':read('daily-check.cjs')};
files['route-pacing.md']=read('route-pacing.md');
for(const name of storyFiles)files[name]=read(name);
for(const file of ['daily-calendar.md','daily-pov.md','daily-spine.md',...storyFiles]){
 const ids=[...files[file].matchAll(/<a id="([^"]+)"/g)].map(m=>m[1]);assert.equal(ids.length,new Set(ids).size,file);
 for(const m of files[file].matchAll(/\]\(([^)]+)\)/g)){
  const [raw,key]=m[1].split('#');if(raw.startsWith('../')||raw.startsWith('./TMX-')){
   if(fs.existsSync(path.join(__dirname,'..','README.md'))){
    const target=read(raw);
    if(key)assert(target.includes('id="'+key+'"'),m[1]);
   }
   continue;
  }
  const dst=files[raw.replace(/^\.\//,'')||file];assert(dst,m[1]);
  if(key)assert(dst.includes('id="'+key+'"'),m[1])
 }
}
for(const [n,t] of [[49,'20点封票'],[80,'18点收机'],[81,'01:17'],[91,'45'],[114,'骨折'],[122,'H04'],[213,'早到十分钟'],[326,'同行'],[357,'情人节'],[372,'生日'],[379,'90'],[386,'135'],[387,'报告'],[493,'俊南']])assert(byId.get(num(n)).line.includes(t),n+' '+t);
function extract(id,include=false,detail=false){
 const day=byId.get(id);assert(day,'用法 node daily-check.cjs D122 [--voices]');
 const [src,main,side,alt]=day.fields;
 const out=['仅供主持，不直接发给玩家。先核本档，缺条件只用替代结果。',day.iso+' · '+src.split('</a>').at(-1),day.week,'当日主线　'+main,'同步支线　'+side,'缺席与边界　'+alt];
 if(detail)for(const key of sceneRefs(day.line)){
  const scene=scenes.get(key);assert(scene);
  out.push(include?scene:scene.replace(/^\*\*第一视角[^\n]*(?:\n\n|$)/gm,''));
 }
 if(include)for(const k of refs(day.line)){assert(memo.has(k));out.push(memo.get(k))}
 return out.join('\n\n')
}
for(const id of byId.keys()){
 const txt=extract(id),extra=extract(id,true);
 const detailed=extract(id,false,true),both=extract(id,true,true);
 assert(detailed.startsWith(txt)&&both.startsWith(txt));
 assert(!detailed.includes('**第一视角'));
 assert.equal(detailed!==txt,sceneRefs(byId.get(id).line).length>0);
 assert(extra.startsWith(txt)&&!txt.includes('**取镜**'));assert.equal(extra!==txt,refs(byId.get(id).line).length>0)
}
assert.equal((extract('D049',true).match(/\*\*取镜\*\*/g)||[]).length,2);
assert.equal((extract('D001',true).match(/\*\*取镜\*\*/g)||[]).length,3);
assert(extract('D001').includes('D01-NICK-01') && rules.includes('D01-NICK-01'));
assert(extract('D385',true,true).includes('**第一视角 · 宁欣**'));
assert(!extract('D385',false,true).includes('我竟然怕有一个人回不来了'));
assert(!extract('D384',false,true).includes('白砖空了'));
assert(!extract('D385',false,false).includes('白砖空了'));
// 独立原稿没有日号。显式选读才读取文件，原样输出，禁止混入按日提取。
const args=process.argv.slice(2);
const fixed=new Map([
 ['--cqy-lesson','倩云私人课'],['--cqy-lesson2','倩云私人课第二课'],
 ['--cqy-ny','倩云百老汇篇'],['--cqy-lv','倩云拉斯维加斯之夜'],['--cqy-english','倩云学英语']
]);
// 长线只给新档导演提示，不自动带出小说旧镜头。职业、家庭等无冲突行动照常。
function longDay(id,forDay){
 const day=byId.get(id);assert(day,'用法 node daily-check.cjs D355 --long');
 const [,base,parallel,limit]=day.fields;
 const replace={
  D049:'20点封票。依固定原稿计票，千花尚不知原因',
  D114:'《炽夜》演出受伤，倩云入院确诊腰椎横突骨折。救场照原稿，白没到院不发票据',
  D115:'蔡家处理宣传撤换。黑老师获准才交修订音乐，没获准只核音轨',
  D488:'白接手联系印刷铺，悠米撤下本人的代办。公共本保留待复验记录。已交接就由她主动安排下班',
  D168:'蔡母核退件中的外套与毛线。鞋的去向按 §207，已经归还则另走',
  D180:'核实编舞评定交接，取圆子。只答复听伴奏的邀请',
  D184:'倩云结束行程，约白下回听完录音',
  D222:'悠米与白补吃早餐。她可为自己留票，别替她说出旧版告白',
  D223:'倩云给白留一边耳机，自己说明已有安排',
  D245:'三人工作餐，倩云介绍黑老师',
  D261:'蔡家问谁来听公演',
  D298:'倩云在图书馆学英语，白带来两杯冰美式'
 };
 const second={D168:'蔡倩云 · 只核真实收到的衣物',D239:'蔡倩云 · 出行前交票或由持票人自行取票',D240:'蔡倩云 · 听众按事前约定入场，无约不代排'};
 const text=[day.iso+' · 仅供长线主持，不是玩家存档。','当日主线　'+(replace[id]||base),'同步支线　'+(second[id]||parallel)];
 if(!replace[id])text.push('缺席与边界　'+limit);
 text.push(forDay(id));
 return text.join('\n\n')
}
if(args.includes('--long')){
 assert(args.length===2&&args[1]==='--long','长线与旧镜头分开，单独使用 D355 --long');
 const {forDay}=require('./route-check.cjs');
 console.log(longDay(args[0].toUpperCase(),forDay));
}
else if(args.some(x=>fixed.has(x))){
 if(args.length!==1){
  console.error('请单独使用一个原稿参数。');
  process.exitCode=1;
 }else{
  const source=path.join(__dirname,'..','supplement',fixed.get(args[0])+'-原文.md');
  if(fs.existsSync(source))process.stdout.write(fs.readFileSync(source));
  else{
   console.error('缺少 '+path.basename(source)+'，不能用摘要替代。');
   process.exitCode=1;
  }
 }
}
else if(args[0])console.log(extract(args[0].toUpperCase(),args.includes('--voices'),args.includes('--scenes')));
else {
 const {forDay}=require('./route-check.cjs');
 for(const id of byId.keys())assert(longDay(id,forDay).includes('当日主线'));
 assert(longDay('D114',forDay).includes('腰椎横突骨折'));
 assert(!longDay('D114',forDay).includes('左踝'));
 assert(!longDay('D115',forDay).includes('首次探视'));
 assert(longDay('D488',forDay).includes('待复验'));
 assert(longDay('D490',forDay).includes('F87'));
 assert(!longDay('D168',forDay).includes('核鞋盒交还'));
 assert(!longDay('D180',forDay).includes('T13'));
 assert(!longDay('D184',forDay).includes('她真正选择'));
 assert(!longDay('D223',forDay).includes('承认男友'));
 assert(!longDay('D298',forDay).includes('谈到录音哪一秒'));
 assert(longDay('D344',forDay).includes('T13'));
 assert(longDay('D366',forDay).includes('V184'));
 console.log('通过 · 493 天双线与长线取稿、71 周、13 人 35 段第一人称、41 段续场、跨日引用、关键日与提取开关。未测试实际模型。');
}
