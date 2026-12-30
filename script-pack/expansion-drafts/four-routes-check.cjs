// 运行 node four-routes-check.cjs。仅执行同目录下本项目的受信脚本，不需网络或第三方模块。
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const page=read('four-routes.html');
const src=page.match(/<script>([\s\S]+?)<\/script>/)[1];
// 轻量接口替身只校验文本、分支与本地存储，不验证浏览器排版。
class Elem{
 constructor(tag){this.tag=tag;this.children=[];this.textContent='';this.value='';this.dataset={};this.attrs={}}
 setAttribute(k,v){this.attrs[k]=v}
 append(...a){this.children.push(...a)}
 replaceChildren(...a){this.children=a}
 add(o){this.append(o)}
 click(){return this.onclick()}
 get all(){return [this,...this.children.flatMap(c=>c.all)]}
 get txt(){return this.all.map(x=>x.textContent).join(' ')}
}
const nodes=Object.fromEntries([...page.split('<script>')[0].matchAll(/ id="([a-z]+)"/gi)].map(m=>[m[1],new Elem(m[1])]));
const box={document:{createElement:t=>new Elem(t),createTextNode:t=>Object.assign(new Elem('text'),{textContent:t}),getElementById:id=>nodes[id],body:new Elem('body')},
 window:{scrollTo(){}},history:{replaceState(){}},location:{hash:''},Option:class extends Elem{constructor(t,v){super('option');this.textContent=t;this.value=v}},
 localStorage:{setItem(k,v){this[k]=v},getItem(k){return this[k]}},navigator:{clipboard:{writeText(s){box.copy=s}}},setTimeout(){},clearTimeout(){},confirm:()=>true};
function start(){const ctx=vm.createContext({...box});vm.runInContext(src,ctx);return s=>vm.runInContext(s,ctx)}
const run=start(),cards=run('cards'),ids=new Set(),keys=new Set(),v=nodes.view,find=id=>v.all.find(e=>e.id===id);
assert.equal(cards.length,44);
const files={};
for(let k of ['ZNX','CQY','BQH','XYM']){
 let f=files[k]=read(k+'-events.md');
 assert.equal(cards.filter(c=>c.k===k).length,11);
 assert.equal((f.match(/^## [A-Z]{3}-D\d\d　/gm)||[]).length,11);
 assert.equal((f.match(/^- [A-Z]{3}-D\d\d-E\d\d　/gm)||[]).length,220);
}
for(let c of cards){
 let {id,k,t}=c;assert(!ids.has(id));ids.add(id);
 assert(files[k].includes('## '+id+'　'+t));assert.equal(c.ee.length,20);
 for(let field of ['sc','a','b','short','away','warm','hurt','mend','cool','memory','note','g','i']){
 assert(c[field].length>=4&&files[k].includes(c[field]),id+' '+field)}
 if(c.source){let legacy=read(c.source);assert(legacy.split('\n')[0].includes(t));assert.equal(legacy.match(/^E\d\d /gm).length,20)}
 run('host=false;go(find("'+id+'"))');
 assert.equal(nodes.nav.children.length,4);assert.equal(nodes.list.children.length,11);
 assert(!v.txt.includes(c.away)&&!v.txt.includes(c.note)&&!find('memo-hidden'),id+' scope');
 assert(find('stage').hidden);v.children.find(e=>e.tag==='button'&&e.className==='solid').click();assert(!find('stage').hidden);
 const ch=find('stage').all.filter(e=>e.tag==='button');assert.equal(ch.length,3);
 ch.forEach((b,j)=>{b.click();assert(find('answer').txt.includes([c.a,c.b,c.short][j].split('→')[1]))});
 assert.equal(run('Object.keys(log).length'),0);
 nodes.mode.click();assert(v.txt.includes(c.note)&&v.txt.includes(c.away));
 const choices=find('deriv').all.filter(e=>e.tag==='button');assert.equal(choices.length,20);
 const cp=v.children.flatMap(e=>e.all).find(e=>e.tag==='button'&&e.className==='solid');
 for(let j=0;j<20;j++){
 let tag='E'+String(j+1).padStart(2,'0'),key=id+'-'+tag;assert(!keys.has(key));keys.add(key);
 assert(files[k].includes(key+'　'+c.ee[j]));choices[j].click();cp.click();
 assert(box.copy.includes(key+' ')&&box.copy.includes(c.ee[j])&&box.copy.includes(c.g));
 }
 choices[19].click();cp.click();assert(box.copy.includes('按当前进度')&&!box.copy.includes('本次只试演衍生'));
}
assert.equal(keys.size,880);
for(let k in files){let b=nodes.nav.children.find(e=>e.dataset.k===k);b.click();assert.equal(run('current.k'),k);nodes.q.value=k+'-D11-E20';nodes.q.oninput();assert.equal(nodes.list.children.length,1);nodes.list.children[0].click();assert.equal(run('current.id'),k+'-D11')}
for(let f of ['known','reply','hidden']){let e=find('memo-'+f);e.value='qa-'+f;e.oninput()}
assert(run('promptFor(current)').includes('qa-hidden'));nodes.mode.click();assert(!find('memo-hidden')&&!v.txt.includes('qa-hidden'));
for(let f of [...Object.keys(files).map(k=>k+'-events.md'),'four-routes.md']){
 let body=read(f);for(let m of body.matchAll(/\]\(([^)]*)\)/g)){
 let [file,section]=m[1].split('#');if(file&&!file.startsWith('./'))continue;
 let dst=file?read(file):body;if(section)assert(dst.includes('id="'+section+'"'),m[1]);
 }}
console.log('OK · 44 scenes, 132 choices, 880 derivative prompts, 4 routes, state & links')

const book=JSON.parse(read('four-routes.json')).entries;
assert.equal(Object.keys(book).length,cards.length);
for(const [i,c] of cards.entries()){
 const x=book[i];assert.equal(x.uid,i);assert.deepEqual(x.key,['【'+c.id+'】']);
 assert.equal(x.constant,false);assert.equal(x.scanDepth,1);
 for(let part of [c.g,c.i,c.sc,c.a,c.b,c.short,c.away,c.warm,c.hurt,c.mend,c.note,c.plus])assert(x.content.includes(part));
 c.ee.forEach((t,j)=>assert(x.content.includes('E'+String(j+1).padStart(2,'0')+' '+t.split(/ · |：|（/)[0])));
}
console.log('OK · 44 worldbook keys, scene text & 880 follow-up titles');
const audit=read('four-routes-review.md');
for(let [i,c] of cards.entries()){
 const {id,k}=c;
 assert(audit.includes('['+id+'](./'+k+'-events.md#'+id+')'));
 for(let key of ['light','origin','gate2','turn','keep']){
  const str=c[key];assert(str.length>5&&files[k].includes(str)&&book[i].content.includes(str),id+' '+key)
 }
 run('host=false;go(find("'+id+'"))');
 assert(!v.txt.includes(c.turn)&&!v.txt.includes(c.gate2)&&!find('reprise'));
 nodes.mode.click();
 const buttons=v.all.filter(e=>e.dataset.route),copy=v.all.find(e=>e.className==='solid'&&e.tag==='button');
 assert.equal(buttons.length,4);
 assert(!find('reprise').txt.includes(c.turn));
 for(let b of buttons){
  b.click();copy.click();
  const m=b.dataset.route,raw=box.copy;
  assert(raw.includes(find('reprise').txt),id+' '+m);
  assert.equal(raw.includes(c.turn),['heard','behind'].includes(m));
  assert.equal(raw.includes(c.keep),m==='other');
  assert.equal(raw.includes(c.light),m==='wait');
  if(m==='behind')assert(raw.includes('仅后台'));
  if(m==='heard')assert(raw.includes('实际看到'));
 }
 find('deriv').all.find(e=>e.tag==='button').click();copy.click();
 assert(!box.copy.includes(c.turn)&&!box.copy.includes(c.keep));
 buttons[1].click();copy.click();assert(!box.copy.includes('本次只试演衍生'));
 run('go(current)');assert(!find('reprise').txt.includes(c.turn));
}
const check=(id,...words)=>{let c=cards.find(c=>c.id===id);for(const w of words)assert(JSON.stringify(c).includes(w),id+' '+w)};
check('ZNX-D04','黑泳帽','银灰队标');
check('ZNX-D11','9 月 8 日','馄饨');
check('BQH-D02','子墨学长','两秒');
check('BQH-D04','子墨哥哥','舞步');
check('BQH-D05','周日','19:16–19:47','2817','2816','431');
check('BQH-D07','白正霆不在席');
check('CQY-D06','01:17','艺术楼','插座');
check('CQY-D08','17:58','还餐盒','尼克本人五次均未进病房');
check('XYM-D08','白亲自接她下班','早到了十分钟','交接单');
check('XYM-D09','第八天');
check('XYM-D10','独立','补签');
assert(!/白泳帽|枕边充电线|共享五感/.test(JSON.stringify(cards)));
console.log('OK · 176 callback states, no premature reveal of the selected passage, 44 scene resets, continuity markers');
const again=start();assert.equal(again('log["XYM-D11"].known'),'qa-known');assert.equal(again('validate(JSON.parse(asJSON()))["XYM-D11"].hidden'),'qa-hidden');
assert.throws(()=>again('validate({format:key, notes:{other:{}}})'));assert.throws(()=>again('validate({format:key,notes:{"XYM-D01":{reply:1}}})'));
// 从完整仓库运行时，顺带检查上层主持文件。单独下载四线试演时仍可检查本包。
if(fs.existsSync(path.join(__dirname,'../江城大学-02-知情常驻指令.txt'))){
 const rules=read('../江城大学-02-知情常驻指令.txt');
 for(const s of ['§226','感官不同步','不带回试玩'])assert(rules.includes(s));
 const docs=['../江城大学-03-过渡剧情常驻指令.txt','../江城大学-03-推进与结算手册.md','../江城大学-03-主线衔接表.md'];
 for(const f of docs){
  const t=read(f);
  for(const n of [45,90,135,150])assert(t.includes(String(n)),f+' '+n);
  assert(!/30门|60门|30、60、90|30→60→90/.test(t),f)
 }
 const totals=read(docs[1]).split('|示例存档，一阶段|')[1].split('\n\n')[0].trim().split('\n');
 let running=Number(totals.shift().split('|')[1]);
 for(let l of totals){const [,name,step,total]=l.split('|');running+=Number(step);assert.equal(running,Number(total),name)}
 assert.equal(running,51);
 const v8='../../worldbook/白子墨_世界书_v8.json';
 if(fs.existsSync(path.join(__dirname,v8))){
  const base=JSON.parse(read(v8)).entries;
  assert(base[33].content.includes('45、90、135'));assert(base[89].content.includes('135与150'));
 }
 console.log('OK · 02A knowledge, 03A/C/D gates, example arithmetic & available v8 entries');
}
