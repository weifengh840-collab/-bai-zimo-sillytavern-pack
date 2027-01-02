// 从 Markdown 原文中取一条分支。只读，不写存档。
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read=name=>fs.readFileSync(path.join(__dirname,name+'.md'),'utf8').replace(/\r\n/g,'\n');
const src=read('yumi-after');
const parts=new Map([...src.matchAll(/^### ([a-z-]+)\n([\s\S]*?)(?=^##+ |(?![\s\S]))/gm)].map(m=>[m[1],m[2].trim()]));
const part=id=>{assert(parts.get(id),'找不到分支 '+id);return parts.get(id)};
const chapter=id=>read(id).split('## 正文\n')[1].split('## 接档')[0].trim();
const mornings=['breakfast','alarm','habit','unknown'];
const trips=['ride','stay','change','unknown'];
const receipt=['done','pending','unknown'];
const usage='用法见 yumi-after.md，选项须与实况一致。';
function cut(body,from,to,insert){
 const a=body.indexOf(from),b=to?body.indexOf(to,a+from.length):body.length;
 assert(a>=0&&a===body.lastIndexOf(from)&&b>a,'正文定位失败 '+from);
 return [body.slice(0,a).trim(),insert,body.slice(b).trim()].filter(Boolean).join('\n\n');
}
function before(body,key,add){return cut(body,key,null,add+'\n\n'+body.slice(body.indexOf(key)))}
function render(id,option,extra){
 if(id==='F87'){
  assert([...mornings,'miss'].includes(option)&&receipt.includes(extra),usage);
  return part('receipt-'+extra)+'\n\n'+part(option+'-return');
 }
 assert(['Y42','Y43','Y44','Y45'].includes(id),usage);
 let body=chapter(id);
 if(id==='Y42'){
  assert(mornings.includes(option)&&!extra,usage);
  return option==='unknown'?body:before(body,'走到楼梯下面，迎面一股胡椒煎猪排的香味',part(option));
 }
 assert(trips.includes(option),usage);
 if(id==='Y43'){
  assert(option!=='unknown'&&!extra,usage);
  return option==='change'?body:cut(body,'“你在这儿等他吧。',null,part(option));
 }
 if(id==='Y44'){
  assert(!extra||extra==='loss',usage);
  if(!extra)body=body.replace('昨晚我输得很惨，早上家里也没给我留什么好消息。','家里的事办完，我今天挺不好受的。');
  return option==='unknown'?body:before(body,'十一点五十，你在饭店门口',part(option+'-call'));
 }
 assert(extra==='done'||extra==='pending',usage);
 if(option==='unknown')body=cut(body,'他关掉半扇车门，歪头看我。','“今天我只跟您约到四点四十。','他关掉半扇车门，等我把话说完。');
 if(option!=='change')body=cut(body,'“那天在码头，我挨着你坐着','隔了许久，我想起那通没打完的电话。',part('first-ship'));
 if(extra==='pending')body=cut(body,'第二天早上九点五十九分',null,part('pending'));
 return body;
}
function check(){
 let n=0;
 const take=(...args)=>{
  const s=render(...args);
  assert(s&&!s.includes('##')&&!s.includes('undefined'));
  if(args[0]!=='F87')assert((s.match(/\p{Script=Han}/gu)||[]).length>5000,args.join(' '));
  ++n;return s;
 };
 for(const m of mornings)take('Y42',m);
 for(const t of trips){
  if(t!=='unknown'){
   const s=take('Y43',t);
   assert.equal(s.includes('我把头发束起来'),t==='ride');
   assert.equal(s.includes('短腿，好半天没动'),t==='stay');
   assert.equal(s.includes('我今天留下来了'),t==='change');
  }
  assert(!take('Y44',t).includes('输得很惨'));
  assert(take('Y44',t,'loss').includes('输得很惨'));
  for(const r of ['done','pending']){
   const s=take('Y45',t,r);
   assert.equal(s.includes('那天在码头，我挨着你'),t==='change');
   assert.equal(s.includes('明天记得问夏悠米'),r==='done');
   assert.equal(s.includes('你把这句话转给悠米'),r==='pending');
   if(t==='unknown')assert(!s.includes('金表'));
  }
 }
 for(const r of receipt)for(const m of [...mornings,'miss']){
  const s=take('F87',m,r);
  assert.equal(s.includes('亲手拿回来'),r==='done');
  assert.equal(s.includes('换我请'),m==='breakfast');
  assert.equal(s.includes('两杯豆浆'),m==='habit');
  assert.equal(s.includes('六点五十五'),m==='alarm');
 }
 assert.throws(()=>render('Y43','unknown'));
 assert.throws(()=>render('Y45','ride'));
 assert.throws(()=>render('F87','breakfast',''));
 return n+' 种单段取稿通过，另拒绝 3 种缺前提输入。';
}
module.exports={render,check};
if(require.main===module){
 const args=process.argv.slice(2);
 if(args.length>3||!args.length){console.error(usage);process.exitCode=1}
 else console.log(args[0]==='--check'?check():render(...args));
}
