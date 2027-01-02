// 只读当前章节与 qianyun.md，按已发生的选择取出一条正文。
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read=name=>fs.readFileSync(path.join(__dirname,name+'.md'),'utf8').replace(/\r\n/g,'\n');
const variants=new Map([...read('qianyun').matchAll(/^### ([a-z-]+)\n([\s\S]*?)(?=^##+ |(?![\s\S]))/gm)].map(m=>[m[1],m[2].trim()]));
const get=k=>{assert(variants.has(k),k);return variants.get(k)};
const ids=['Q32','Q33','Q35','Q42','Q43','Q44','Q45'];
const book=['borrow','return'],game=['blind','invite','alone','noplay'];
const usage='取稿用法见 qianyun.md。先核前提，不猜旧选项。';
function render(id,...args){
 assert(ids.includes(id),usage);
 const [a,b,c]=args;
 const count={Q32:1,Q33:0,Q35:1,Q42:2,Q43:0,Q44:1,Q45:3}[id];
 assert(args.length===count||(id==='Q42'&&args.length===1),usage);
 let s=read(id).split('## 正文\n')[1].split('## 接档')[0].trim();
 function at(t){const i=s.indexOf(t);assert(i>=0&&i===s.lastIndexOf(t),id+' 无法定位 '+t);return i}
 function change(t,r){at(t);s=s.replace(t,r)}
 function cut(start,end,part){
  const i=at(start),j=end?at(end):s.length;assert(j>i);
  s=[s.slice(0,i).trim(),part,s.slice(j).trim()].filter(Boolean).join('\n\n');
 }
 if(id==='Q32'){
  assert(['ask','quiet'].includes(a),usage);
  if(a==='quiet')cut('“你一个人去取？”','子墨那边锅盖响了一声。','我等了等，想着他会问我跟谁出去，连怎么回他都在心里想好了。谁知他只顾着跟店家要两个干净的袋子，回头跟我说，要是有朋友一起，饼他就多买一份。\n\n“不用。我的就好。”我说。');
 }
 if(id==='Q35'){
  assert(game.includes(a),usage);
  if(a!=='blind'){
   const skipped=a==='noplay';
   cut('她要是问你，二月十六号那晚','你挑了一张对门的位置',skipped?get(a):get('checked')+'\n\n'+get(a));
   cut('你及时把那两个字咽下去','“二十三号吧。',skipped?'你忽然记起，她的答案你前几天就已经听过一遍了。':'你忽然记起，明天下午一点半去哪里，三天前你自己选过。');
   cut('“那天最后一把，为什么还是蓝的？”','身后一声响。老板拎着',get(skipped?'noplay-talk':'checked-talk'));
   cut('“二十三号你一定来。”','她已经转过身去。','“二十三号你一定来。到时候你可得想清楚，咱们俩以后，到底能不能还跟今天这样，一块儿在这儿坐着。”\n\n你还没想好怎么答她。');
  }
 }
 if(id==='Q42'){
  assert(['stay','bar'].includes(a)&&(!b||b==='photo'),usage);
  if(b)change('子墨伸手托住。',get('photo')+'\n\n子墨伸手托住。');
  if(a==='bar'){
   cut('子墨拎着两支冰激凌先到。','两个人到我面前，差了',get('bar'));
   change('一支快化的冰激凌','半支快化的冰激凌');
  }
 }
 if(id==='Q44'){
  assert(book.includes(a),usage);
  if(a==='return')cut('她把包从你手上拿走，才发现','你望着她小跑着追上去','她把包从你手上拿走。\n\n'+get('return'));
 }
 if(id==='Q45'){
  assert(['theatre','home'].includes(a)&&['friend','time'].includes(b)&&book.includes(c),usage);
  if(c==='return'){
   cut('你把手里那个纸袋递给她。','“勺呢？”',get('returned'));
   cut('她把书翻到你折过两道的那一页','到今天，整整一年。',get('dessert'));
   change('叫你自己去看书页最底下那行比芝麻大不了多少的字','跟你打听俊南最喜欢什么样的浇头');
   change('我把书签夹回去，又临时换了一页。','我去书架上拿起五月收回的旧书，把书签往后挪了一页。');
  }
  if(b==='time')change('“我想去看。',get('time')+'\n\n“我想去看。');
  if(b==='time')change('“朋友，劳驾，鞋拔子。”','“子墨，劳驾，鞋拔子。”');
  if(a==='home'){
   cut('“我想去看。',b==='time'?'“子墨，劳驾，鞋拔子。”':'“朋友，劳驾，鞋拔子。”',get('home-ask'));
   cut('一直到子墨伸手往屁股底下摸',c==='return'?'我去书架上拿起五月':'我把书签夹回去',get('home-door'));
   cut('剧院最后一排，真的能把腿伸直。',null,get('home'));
  }
 }
 return s;
}
const han=s=>s.match(/\p{Script=Han}/gu).length;
function check(){
 let count=0,min=Infinity;
 const take=(...args)=>{
  const s=render(...args);
  assert(!s.includes('##')&&!s.includes('undefined'));
  ++count;min=Math.min(min,han(s));assert(han(s)>5000,args.join(' ')+' '+han(s));return s;
 };
 for(const a of ['ask','quiet'])assert.equal(take('Q32',a).includes('明早我想跟他拍张照片'),a==='ask');
 take('Q33');take('Q43');
 for(const a of game){
  const s=take('Q35',a);
  assert.equal(s.includes('最后一把，为什么还是蓝的'),a==='blind');
  assert.equal(s.includes('四比一'),a==='invite'||a==='alone');
  if(a==='noplay')assert(!s.includes('击掌')&&!s.includes('票，你输了'));
 }
 for(const a of ['bar','stay'])for(const p of [[],['photo']]){
  const s=take('Q42',a,...p);
  assert.equal(s.includes('自己的双棒掰成两半'),a==='bar');
  assert.equal(s.includes('你二月里拍照'),!!p.length);
 }
 for(const c of book){
  assert.equal(take('Q44',c).includes('挨在一起的小方框'),c==='borrow');
  for(const a of ['theatre','home'])for(const b of ['friend','time']){
   const s=take('Q45',a,b,c);
   assert.equal(s.includes('剧院最后一排，真的'),a==='theatre');
   assert.equal(s.includes('我可就给台里'),a==='home');
   assert.equal(s.includes('朋友，劳驾'),b==='friend');
   assert.equal(s.includes('二月我说给我点时间'),b==='time');
   assert.equal(s.includes('今年五月又从她手上借走'),c==='borrow');
  }
 }
 for(const args of [['Q35','check'],['Q42','stay','guess'],['Q45','home','time'],['Q45','home','friend','missing']])assert.throws(()=>render(...args));
 return count+' 种单篇取稿通过，最短 '+min+' 汉字。另拒绝 4 组不完整或冲突选项。';
}
module.exports={render,check};
if(require.main===module){
 const args=process.argv.slice(2);
 try{console.log(args[0]==='--check'?check():render(...args))}
 catch(e){console.error(e.message);process.exitCode=1}
}
