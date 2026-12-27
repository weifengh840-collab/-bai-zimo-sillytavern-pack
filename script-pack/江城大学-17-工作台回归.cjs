// 在仓库中使用 Node.js 运行。只读取本地剧本和配置，无外部依赖，不改存档。
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=p=>fs.readFileSync(path.join(__dirname,p),'utf8');
const html=read('江城大学-17-续档工作台.html');
class El{
 constructor(){this.kids=[];this.value='';this.checked=false;this.textContent=''}
 replaceChildren(){this.kids=[]}append(o){this.kids.push(o)}focus(){}select(){}
}
const els={},id=d=>els[d];
for(const [,k] of html.matchAll(/\bid="([^"]+)"/g)){assert(!els[k]);els[k]=new El()}
const sandbox={document:{getElementById:id,createElement:()=>new El()},confirm:()=>true};
vm.createContext(sandbox);
const js=html.split('<script>')[1].split('</script>')[0];
vm.runInContext(js+'\nthis.api={rebuild,report,read,save,ballot,sample,PEOPLE,routes,instant,clock,seg,tables}',sandbox);
const {rebuild:R,report:P,save:S,read:L,ballot:B,sample,PEOPLE,routes,instant,clock,seg,tables}=sandbox.api;
const base=[sample],ok=ops=>R(base.concat(ops)),no=ops=>assert.throws(()=>ok(ops));
const note=(id,who,note,type="亲见",root="")=>({kind:"fact",id,who,note,type,root,source:"本次实际来源"});
const pr=note("台后","仅导演","独有幕后-42","幕后"),rv=note("镜头","读者","读者旁观-24","读过","台后");
const code={kind:"view",view:"群像连载"};
assert.equal(routes.length,61);assert.equal(tables.days.length,14);assert.equal(tables.year.length,47);
assert.equal(new Set(routes.map(a=>a[0])).size,61);
const zero=P(ok([]));assert(zero.includes('还在你手上'));assert(!/账号|医院|幕后|女主播|已经握手/.test(zero));
assert.equal(P(ok([pr,rv])),zero);
assert.equal(P(ok([pr,rv,code,{...code,view:"只跟白"}])),zero);
no([pr,rv,note("漏","白子墨","错","被告知","镜头")]);no([pr,note("漏","白子墨","错","亲见","台后")]);
let personal=0;
for(const [i,p] of PEOPLE.entries())for(const [j,t] of PEOPLE.entries()){
 const only='独有-'+i+'-K',s=ok([note('回执',p,only,p==="仅导演"?"幕后":"亲见")]);
 assert.equal(P(s,t).includes(only),i===j);personal++
}
const hint=note("传言","陈俊南","两个名字","听说");
no([hint,note("定论","白子墨","两个人约好","亲见","传言")]);no([hint,hint]);
no([note("写错","白子墨","不可发","幕后")]);
const trust=note("朋友","白子墨","两个签名"),charge={kind:"book",id:"结一次",root:"朋友",note:"无额外分值",source:"03C"};
no([charge]);no([hint,{...charge,root:"传言"}]);no([trust,charge,{...charge,id:"再核"}]);
assert.equal(ok([trust,charge]).settled.length,1);
assert(!P(ok([trust,charge])).includes('无额外分值'));
const promise={kind:"debt",id:"约",day:4,time:"19:30",who:"白子墨",type:"待选择",source:"本人收到",note:"要不要回复"};
const change=(day,time)=>({kind:"advance",day,time}),at=change(4,"19:30"),later=change(4,"19:31");
const done={kind:"close",id:"约",type:"已兑现",source:"当面",note:"他答应了"};
no([promise,later]);no([promise,at,later]);no([promise,at,done]);no([promise,{...done,type:"已错过"}]);
const yes={...done,confirmed:true};assert.equal(ok([promise,at,yes,later]).time,instant(4,"19:31"));
const fixed={...promise,type:"硬日程",who:"仅导演",id:"硬",note:"原日程"},end={...done,id:"硬"};
no([fixed,end]);no([fixed,at,{...end,type:"已错过"}]);no([fixed,at,{...end,type:"明确取消"}]);
no([promise,fixed,at,yes,later]);const h=[...base,promise,fixed,at,yes,end,later];
assert.equal(P(R(h)).includes("原日程"),false);assert.deepEqual(R(L(S(h))),R(h));
no([change(4,'19:09')]);no([change(5,"24:01")]);no([{kind:"reset"}]);assert.throws(()=>L("null"));assert.throws(()=>L('{"edition":"jiangcheng-17-v1","history":[]}'));
const bg=id=>({...pr,id,kind:"bg"});no([bg("1"),bg("2"),bg("3")]);
no([change(4,"23:09"),bg('1'),change(5,"02:01"),bg("2"),bg("3")]);
assert.equal(seg(instant(4,"23:56")),seg(instant(5,"00:10")));
assert.notEqual(seg(instant(4,"23:56")),seg(instant(5,"05:10")));
ok([change(4,"23:09"),bg("1"),bg("2"),change(5,"05:01"),bg("3")]);
const split=ok([pr,{kind:"fork",branch:"副本"}]);assert(!P(split).includes("副本"));assert.equal(P(split),zero);
let ballots=0;
const scores=[[412,386,61],[771,803,119],[1246,1207,182],[1580,1572,253],[1912,1984,312],[2328,2416,366],[2816,2816,431]];
for(let d=1;d<=7;d++)for(let post=0;post<=d;post++)for(let p=-1;p<=2;p++)for(let v=1;v<=(p<0?1:d);v++){
 const t=B(d,post,p,v);ballots++;
 if(!post){assert.equal(t,"尚无已发布榜");continue}
 const nums=t.match(/\d+/g).map(Number),sum=scores[post-1].reduce((n,x)=>n+x,0);
 assert.equal(nums[4],sum+Number(p>=0&&v<=post));for(let i=0;i<3;i++)assert.equal(nums[1+i],scores[post-1][i]+Number(p===i&&v<=post));
 if(post<7)assert(!t.includes('加演')&&!t.includes('胜一票')&&!t.includes('2816'));
 else assert(t.includes(p===0?'程潇胜一票':p===1?'千花胜一票':'平票'))
}
assert.throws(()=>B(1,2,-1,0));assert.throws(()=>B(3,2,1,5));assert.throws(()=>B(7,7,4,7));
const wb=JSON.parse(read('../worldbook/白子墨_世界书_v8.json')).entries,ent=Object.values(wb);
assert.equal(ent.length,97);assert.equal(ent.filter(e=>e.constant).length,2);
for(const [id,e] of Object.entries(wb)){
 assert.equal(String(e.uid),id);assert(e.content.length<=240&&!e.disable&&e.excludeRecursion&&e.preventRecursion&&e.scanDepth===1);assert(!e.matchWholeWords);
 if(!e.constant)assert(e.key.length>0);assert(e.key.every(k=>k&&k.trim()===k))
}
const act=t=>ent.filter(e=>e.constant||e.key.some(k=>t.toLowerCase().includes(k.toLowerCase())));
for(const [r] of routes){
 const key=r.slice(0,r.indexOf("〕")+1);assert.equal(act(key).filter(e=>e.key.includes(key)).length,1);assert.equal(act(key).length,3)
}
for(const s of ['我推开门','你说尼克来了吗','俊南，倩倩在校花榜上吗','竞选到最后一场了','她生日','回看上一段','今天去机场']){
 assert.equal(act(s).filter(e=>e.comment.startsWith('窗口')||e.comment.startsWith('返校')||e.comment.startsWith('核对')).length,0)
}
const preset=JSON.parse(read('../presets/白子墨_LMStudio预设_v8.json')),card=JSON.parse(read('../cards/白子墨_GM叙事者角色卡_v8.json'));
assert.equal(card.spec,'chara_card_v2');assert(card.data.first_mes.includes('第一天上午')&&card.data.alternate_greetings[0].includes('接旧档'));assert.equal(card.data.mes_example,"");
assert(!/第46天|在场只有白子墨|医院走廊|绿帽值71|只有白子墨、倩云/.test(JSON.stringify([preset,card,wb])));
for(const chain of preset.prompt_order){
 const names=chain.order.filter(x=>x.enabled).map(x=>x.identifier);assert.equal(names.length,new Set(names).size);
 names.forEach(t=>assert(preset.prompts.some(q=>q.identifier===t)));
 for(const k of ['worldInfoBefore','worldInfoAfter','chatHistory','charDescription','hardRulesDepth'])assert(names.includes(k))
}
const trip=(id,time,endTime,travel=0,who='尼克',day=5,endDay=5)=>({kind:'slot',id,who,place:'球馆',time,endTime,travel,day,endDay});
const early=trip('试播','18:10','18:25'),long=trip('整场','18:10','18:50'),second=trip('验片','18:45','19:05',12);
ok([early,second]);no([long,second]);no([second,long]);no([early,{...second,travel:21}]);ok([early,{...second,travel:20}]);
ok([long,{...second,who:'白子墨'}]);no([{...second,who:'仅导演'}]);
no([trip('夜','23:50','00:15')]);
no([trip('夜','23:50','00:15',0,'尼克',5,6),trip('早','00:20','00:35',7,'尼克',6,6)]);
ok([early,{kind:'cancelSlot',id:'试播'},long]);no([early,change(5,'18:10'),{kind:'cancelSlot',id:'试播'}]);
assert.equal(P(ok([early,second])),zero);
no([trust,note("复述","陈俊南","两个签名","亲见","朋友"),{...charge,root:"复述"}]);
for(let j=1;j<=8;j++)assert.equal(act("〔核0"+j+"〕").length,3);
const tap=async n=>{await id(n).onclick();assert.notEqual(id('msg').className,'bad',n+id('msg').textContent)};
(async()=>{
 assert.equal(id('pub').value,zero);
 for(let k=0;k<routes.length;k++){id("route").value=String(k);id("route").onchange();assert.equal(id('lookup').textContent,routes[k][1]);assert.equal(id('pub').value,zero)}
 id("fid").value="幕后";id("fact").value="不可见的声轨";id("from").value="只有导演";await tap('bg');assert.equal(id('pub').value,zero);
 await tap("dump");let original=id("bundle").value;await tap("undo");assert(!id('ledger').textContent.includes("声轨"));await tap("redo");
 id("branch").value="小分支";await tap('fork');await tap('restore');assert(!id('ledger').textContent.includes('小分支'));
 id("bundle").value="{bad";await id('restore').onclick();assert.equal(id("msg").className,'bad');assert.equal(id("pub").value,zero);id("bundle").value=original;
 await tap('lens');assert(!id('pub').value.includes('声轨'));await tap('lens');assert.equal(id('pub').value,zero);
 id("line").value="已放下炒粉，未点第一首歌。";await tap('scene');assert(id('pub').value.includes("已放下"));await tap("undo");assert.equal(id('pub').value,zero);
 await tap("copy");assert(id("msg").textContent.includes("选中"));
 const fill=fields=>Object.entries(fields).forEach(([k,v])=>{id(k).value=String(v)});
 fill({sid:"试听",traveller:"尼克",destination:"机房",sday:5,stime:"18:10",eday:5,etime:"18:50",travel:5});await tap("reserve");
 fill({sid:"验片",destination:"球馆",stime:"18:45",etime:"19:05",travel:12});await id("reserve").onclick();assert.equal(id("msg").className,"bad");
 assert(!id("pub").value.includes("机房"));await tap("cancelSlot");await tap("reserve");assert(!id("pub").value.includes("验片"));
 fill({owner:"仅导演",tk:"硬日程",tid:"演出",job:"社内收件",issuer:"社内通知",due:4,dtime:"19:30"});await tap("plan");
 fill({day:4,hour:"19:31"});await id("advance").onclick();assert.equal(id("msg").className,"bad");assert.equal(id("pub").value,zero);
 fill({day:4,hour:"19:30"});await tap("advance");fill({outcome:"已兑现",effect:"已签字",proof:"社内收据"});await tap("finish");
 assert(!/社内|签字/.test(id("pub").value));fill({actor:"白子墨",type:"亲见",fid:"原件",fact:"放好两袋炒粉",from:"本人动作"});await tap("note");
 fill({original:"原件",bid:"本轮",basis:"03C",delta:"没有变化"});await tap("record");fill({bid:"复算"});await id("record").onclick();assert.equal(id("msg").className,"bad");assert(!id("pub").value.includes("没有变化"));
 fill({vd:7,vp:6,vc:0,vt:7});await tap("vote");assert(!id("tally").textContent.includes("2817"));fill({vp:7});await tap("vote");assert(id("tally").textContent.includes("2817"));
 const old=id("pub").value;await tap("dump");await tap("undo");await tap("restore");assert.equal(id("pub").value,old);
 console.log("通过。独立听者对照 "+personal+" 组，票数与发布 "+ballots+" 组，索引 "+routes.length+" 项，世界书 "+ent.length+" 条。另测截止、回滚、读档、配置与模拟页面控件。")
})().catch(e=>{console.error(e);process.exitCode=1})
