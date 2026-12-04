"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const {test}=require("node:test");
const {createHash}=require("node:crypto");
const dir=path.join(__dirname,"runtime");
test("offline mock file order preserves the generated student forms, coach key and practice tables",()=>{
const s=fs.readFileSync(path.join(dir,"full-mock.html"),"utf8");
const scripts=[...s.matchAll(/<script defer src="([^"]+)"><\/script>/g)].map(m=>m[1]);
assert.deepEqual(scripts.slice(-3),["regional-mock.js","mock-reference-data.js","full-mock.js"]);
const sandbox=vm.createContext({});
for(const script of scripts.slice(0,-1)) {
  assert.match(script,/^[a-z0-9-]+\.js$/);
  assert.doesNotThrow(()=>vm.runInContext(fs.readFileSync(path.join(dir,script),"utf8"),sandbox,{filename:script}));
}
const packetFor=vm.runInContext("CodebustersFullMock.fromCode",sandbox);
const nodePacket=require(path.join(dir,"regional-mock.js")).fromCode;
let checked=0;
for(const tier of ["r","s"])for(let d=1;d<=8;d++)for(let i=0;i<20;i++){
  const c=tier+"2027d"+d+"-"+i.toString(36);
  assert.equal(JSON.stringify(packetFor(c)),JSON.stringify(nodePacket(c)),c);
  checked++;
}
const b=vm.runInContext("CodebustersMockReference",sandbox);
assert.equal(b.morse.length,36);
assert.equal(b.english.length,26);
assert.equal(b.spanish.length,27);
assert.equal(checked,320);
});

const {fromCode,questionPoints,scorePacket}=require("./runtime/regional-mock.js");

test("old full-mock codes keep their exact question and answer records",()=>{
  for(const [code,expected] of [
    ["r2027d1-review","a5c155b98b7b2a0a5d87fdbf95ba7862d7e6ab9dc8904194cb00cc928d996f69"],
    ["s2027d1-review","24dbedf25f48dca1865d089006441088856b7a752ec3fa84a18631f168457bbe"],
    ["r2027d7-review","57a9782e7072230398cad6f731c6c0179b65f6a6c0a5694f3c23fa973b72657e"],
    ["s2027d7-review","9313196fe4b9b3790e7b43193a52b01b0f4ab93be95f2e09d8489e2c162cd1f0"]
  ]) assert.equal(createHash("sha256").update(JSON.stringify(fromCode(code))).digest("hex"),expected);
});

test("scorecard separates allowed errors, zero scores, timing and special bonuses",()=>{
  const packet=fromCode("s2027d8-review");
  const specials=packet.student.filter(q=>q.special);
  const crypt=packet.student.find(q=>q.family==="cryptarithm");
  const counts=new Map([[1,2],[crypt.n,1],[specials[0].n,0],[specials[1].n,2],[specials[2].n,3]]);
  const ordinary=225+questionPoints(crypt)-100+specials.reduce((sum,q)=>sum+questionPoints(q),0)-100;
  const result=scorePacket(packet,counts,435);
  assert.equal(result.ordinary,ordinary);
  assert.equal(result.rows[1],null);
  assert.equal(result.rows[crypt.n-1],questionPoints(crypt)-100);
  assert.equal(result.timing,330);
  assert.equal(result.special,400);
  assert.equal(result.total,ordinary+730);
  counts.set(specials[2].n,1);
  counts.set(crypt.n,100);
  const late=scorePacket(packet,counts,601);
  assert.equal(late.rows[crypt.n-1],0);
  assert.equal(late.timing,0);
  assert.equal(late.special,750);
  assert.equal(scorePacket(packet,new Map()).total,0);
  assert.equal(scorePacket(packet,new Map(),599.75).timing,.5);
});

test("new State packets use unplaced rather than prepositioned Homophonic letters",()=>{
  const H=require("./runtime/homophonic-mock.js");
  const selected=new Set();
  for(let i=0;i<40;i++) {
    const packet=fromCode("s2027d8-check"+i);
    const index=packet.student.findIndex(q=>q.family==="homophonic-key-letters");
    const q=packet.student[index], k=packet.key[index];
    assert.match(q.hint,/unknown order/);
    const [,,keyword]=k.proof.match(/^(Keyword) ([A-Z]{4})/);
    assert.equal(H.decode(q.text.match(/\d{2}/g),keyword),H.plain(k.answer));
    selected.add(k.itemId);
  }
  assert.deepEqual([...selected].sort(),["homophonic-key-letters:2","homophonic-key-letters:3"]);
});
