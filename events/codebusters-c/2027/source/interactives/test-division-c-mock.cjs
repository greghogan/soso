"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const local = path.join(__dirname, "runtime");
const shared = path.resolve(__dirname, "../../../../codebusters-b/2027/source/interactives/runtime");
const page = fs.readFileSync(path.join(local, "full-mock.html"), "utf8");
const context = vm.createContext({});
for (const [,relative] of page.matchAll(/<script defer src="([^"]+\.js)"><\/script>/g)) {
  if (relative === "full-mock.js") continue;
  const file = [local,shared].map(base=>path.join(base,relative)).find(fs.existsSync);
  vm.runInContext(fs.readFileSync(file,"utf8"),context,{filename:relative});
}
const {cMock,bMock,ciphers,columns,homophonic,spanish} = vm.runInContext(
  "({cMock:CodebustersDivisionCMock,bMock:CodebustersFullMock,ciphers:CodebustersDivisionCCiphers,"+
  "columns:CodebustersCompleteColumnar,homophonic:CodebustersHomophonicMock,spanish:CodebustersXenocrypt})",context);

for (const seed of ["review","medal","release22","puzzle","z".repeat(24)]) {
  for (const [make,higher] of [[cMock.makeRegional,false],[cMock.makeState,true]]) {
    const p=make(seed);
    assert.equal(JSON.stringify(p),JSON.stringify(cMock.fromCode(p.code)));
    assert.equal(p.student.length,higher?30:25);
    assert.equal(p.student[0].family,"aristocrat-timed");
    assert.equal(p.student.filter(q=>q.family==="xenocrypt").length,higher?3:2);
    assert.ok(p.student.some(q=>q.family==="xenocrypt" && q.type.endsWith("K2")));
    assert.ok(!p.student.some(q=>["atbash","caesar","hill"].includes(q.family)));
    assert.equal(p.student.filter(q=>q.special).length,3);
    assert.equal(p.student.filter(q=>q.special&&q.family==="homophonic").length,1);
    assert.ok(p.student.some(q=>q.type==="K2 Patristocrat"));
    const keywords=p.student.filter(q=>q.family==="keyword-aristocrat");
    assert.equal(keywords.length,higher?3:1);
    assert.ok(keywords.every(q=>q.freeErrors===0));
    assert.ok(p.student.every(q=>!Object.hasOwn(q,"answer")));
    const scores=cMock.scorePacket(p,new Map(p.student.map(q=>[q.n,q===keywords[0]?1:2])),255);
    assert.equal(scores.rows[keywords[0].n-1],cMock.questionPoints(keywords[0])-100);
    assert.equal(scores.rows[0],225);
    assert.equal(scores.timing,690);
    assert.equal(scores.special,750);
    assert.equal(cMock.scorePacket(p,new Map(),600.5).timing,0);
    assert.equal(cMock.scorePacket(p,new Map(),null).total,0);
  }
}
assert.throws(()=>cMock.fromCode("r2027d8-review"));
assert.equal(bMock.fromCode("r2027d8-review").student[1].family,"atbash");
assert.equal(bMock.fromCode("s2027d8-review").student.filter(q=>q.family==="xenocrypt").length,2);

const bare=text=>text.toUpperCase().replace(/[^A-Z]/g,"");
const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ";
for (let i=0;i<4;i++) {
  const q=ciphers.makeKeyword(i);
  assert.ok([...q.plain].every((char,j)=>char!==q.cipher[j]));
  assert.equal(ciphers.translate(q.text,q.cipher,q.plain),q.decoded);
  const row=q.type.startsWith("K2")?q.cipher:q.plain;
  const trimmed=[...row].map((_,n)=>(row.slice(n)+row.slice(0,n))).filter(candidate=>
    candidate.slice(q.answer.length)===[...alphabet].filter(c=>!candidate.slice(0,q.answer.length).includes(c)).join(""));
  assert.equal(trimmed.length,1);
  assert.equal(trimmed[0].slice(0,q.answer.length),q.answer);
}
const k3=ciphers.makeKeyword(3);
let step="M";
for(let i=0;i<9;i++) step=k3.cipher[k3.plain.indexOf(step)];
assert.equal(step,"O");

const x=ciphers.makeSpanish(1,"K2");
assert.equal(ciphers.translate(x.text,x.cipher,x.plain),spanish.normalize(x.answer));
assert.ok(x.plain.includes("Ñ") && x.cipher.includes("Ñ"));

for (let i=0;i<2;i++) {
  const q=ciphers.makeWideColumnar(i);
  const {height,transmittedOrder}=q.proof;
  const strips=bare(q.text).match(new RegExp(".{"+height+"}","g"));
  const ordered=[];
  transmittedOrder.forEach((column,index)=>{ordered[column-1]=strips[index];});
  const readback=Array.from({length:height},(_,row)=>ordered.map(strip=>strip[row]).join("")).join("");
  assert.equal(readback,bare(q.answer));
  assert.equal(bare(q.crib).length,q.width-3);
  assert.ok(readback.includes(bare(q.crib)));
  const tested=columns.countCribCandidates(q.text,q.crib,{maxWidth:11,cribShortfall:3});
  assert.equal(tested.widths.length,1);
  assert.equal(tested.widths[0].width,q.width);
  assert.ok(tested.distinctPlaintexts>1);
}
for (let i=0;i<4;i++) {
  const q=ciphers.makeHomophonic(i,i>1);
  assert.equal(new Set(q.keyword).size,4);
  assert.equal(new Set(q.openingBands).size,2);
  assert.equal(homophonic.decode(q.tokens,q.keyword),homophonic.plain(q.answer));
  assert.equal(homophonic.decode(q.tokens.slice(0,4),q.keyword),q.crib);
}
console.log("Division C packet rosters, cipher fixtures, replay IDs and exact-answer scoring passed.");
