// 仅从三份文字稿截取小说单场。含幕后，请勿当成白子墨的知情存档。
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const read = file => fs.readFileSync(path.join(__dirname,file),'utf8');
const files = ['赌神轮到你了.md','白子墨-你演得真好-双夜修订稿.md','第六张照片.md'];
const order = '01 02 03 04 05 06 07 08 09 09A 09B 09C 09D 10 11 12 13 13A 13B'.split(' ');
const alt = 'ABCDEFGHIJKLM'.split('');
const parts = new Map();
for(const file of files) {
  const src = read(file).replace(/\r\n/g,'\n');
  const heads = [...src.matchAll(/^(?:## (\d\d[A-D]?)　|### ([A-M])　).+$/gm)];
  for(const head of heads) {
    const id = head[1] || head[2];
    assert(!parts.has(id),'编号重复 '+id);
    const body = src.slice(head.index).split(/\n(?:---$|## |### [A-M]　|<a id=)/m,1)[0].trim();
    assert(body.length>100,id+' 正文过短');
    parts.set(id,body);
  }
}
assert.deepEqual([...parts.keys()].sort(),[...order,...alt].sort());
const arg = (process.argv[2]||'').toUpperCase();
if(!arg){
  console.log('主持查稿，含幕后。指定编号取一场。');
  for(const id of [...order,...alt]) console.log(parts.get(id).split('\n')[0].replace(/^#+ /,''));
} else if(arg==='--CHECK'){
  const html=read('白子墨-赌神轮到你了-双夜合读版.html');
  assert.deepEqual([...html.matchAll(/<section id="chapter(\w+)"/g)].map(m=>m[1]),order);
  for (const [id,body] of parts){
    assert(!/编剧附页|接读 \[|核对附页|<a id=/.test(body),id);
    for(const row of body.split('\n')){
      if(!row||/^[#*]/.test(row))continue;
      const encoded=row.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#x27;');
      assert(html.includes(encoded),id+' 与合读版不一致，'+row.slice(0,18));
    }
  }
  for(const [name,n] of [['pov',7],['alt',13]])assert.equal(html.split('<details class="'+name+'">').length-1,n);
  const ids=[...html.matchAll(/ id="([^"]+)"/g)].map(m=>m[1]);
  assert.equal(new Set(ids).size,ids.length);
  for(const x of html.matchAll(/href="#([^"]+)"/g))assert(ids.includes(x[1]),x[1]);
  const chapters = order.map(k=>parts.get(k)).join('\n');
  assert.equal(chapters.split('输了那场牌，白子墨坐在车里反复想起的').length-1,1);
  assert.equal([180,260,-90,150,60,-760,320].reduce((a,b)=>a+b),120);
  assert.equal(12+5-3-1,13);
  assert.equal(12-5+3+1,11);
  console.log('校验通过。19 场、13 个分歧、7 段幕间，合读正文与跳转已核对。');
} else if(parts.has(arg)) console.log(parts.get(arg));
else { console.error('未找到场次。运行 node 取稿.cjs 查看编号。');process.exitCode=1; }
