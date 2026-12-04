const assert = require("node:assert/strict");
const test = require("node:test");
const {createHash} = require("node:crypto");
const {readFileSync} = require("node:fs");
const {join} = require("node:path");
const vm = require("node:vm");
const {makePacket,checkOpener,alphabet,merged} = require("./runtime/practice-tests.js");
const clean=s=>s.replace(/[^A-Z]/g,"");
// "00" is the 100th token, not a token preceding row one.
const band=token=>Math.floor(((Number(token)||100)-1)/25);
const cribBands=tokens=>new Set(tokens.map(band)).size;

test("repeatable, correct, fully explained packets across 200 different seeds",()=>{
  const openers=new Set(),crypts=new Set();
  for(let i=0;i<200;i++){
    const seed="team-"+i, p=makePacket(seed);
    assert.deepEqual(p,makePacket(seed));
    for(const [j,mode] of ["timed","caesar","atbash","homophonic","cryptarithm"].entries())
      assert.deepEqual([p[j]],makePacket(seed,mode));
    assert.equal(p.length,5);
    assert.equal(new Set(p.map(q=>q.answer)).size,5);
    for(const q of p)assert.ok(q.text&&q.proof&&q.answer);
    const [a,c,t,h,k]=p;
    const sub=a.proof.split("Cipher: ")[1];
    assert.equal(new Set(sub).size,26);
    assert.ok([...sub].every((x,j)=>x!==alphabet[j]));
    assert.equal(a.text.replace(/[A-Z]/g,x=>alphabet[sub.indexOf(x)]),a.answer);
    const shift=alphabet.indexOf(c.hint.at(-2));
    assert.equal(c.text.replace(/[A-Z]/g,x=>alphabet[(alphabet.indexOf(x)-shift+26)%26]),c.answer);
    assert.equal(t.text.replace(/[A-Z]/g,x=>alphabet[25-alphabet.indexOf(x)]),t.answer);
    const keys=/row key is ([A-Z]{4})/.exec(h.proof)[1];
    assert.equal(new Set(keys).size,4);
    const pairs=h.text.split(" ");
    const values=pairs.map(n=>Number(n)||100);
    assert.ok(pairs.every(n=>/^\d{2}$/.test(n)));
    assert.ok(cribBands(pairs.slice(0,4))>=3);
    assert.equal(values.map(n=>merged[(merged.indexOf(keys[Math.floor((n-1)/25)])+(n-1)%25)%25]).join(""),clean(h.answer));
    assert.equal(/decode to ([A-Z]{4})/.exec(h.hint)[1], clean(h.answer).slice(0,4));
    openers.add(a.text);crypts.add(k.text);
  }
  assert.ok(openers.size>180);
  assert.equal(crypts.size,3);
});

test("each cryptarithm has only one valid digit assignment",()=>{
  for(const [seed,seen] of [[0,new Set()]]){
    for(let i=seed;i<50;i++){
      const p=makePacket("review-"+i)[4];
      if(seen.has(p.text))continue;
      seen.add(p.text);
      const [x,y,z]=p.text.match(/[A-Z]+/g);
      const letters=[...new Set(x+y+z)];
      const hits=[];
      for(let a=0;a<10;a++)for(let b=0;b<10;b++)for(let c=0;c<10;c++){
        if(new Set([a,b,c]).size!==3)continue;
        const digit=l=>[a,b,c][letters.indexOf(l)];
        if([x,y,z].some(w=>digit(w[0])===0))continue;
        const number=w=>Number([...w].map(digit).join(""));
        if(number(x)+number(y)===number(z))hits.push([...p.answer].map(digit).join(""));
      }
      assert.deepEqual(hits,[p.hint.match(/\d+/)[0]]);
    }
    assert.equal(seen.size,3);
  }
});

test("timed opener accepts two substitutions, ignores punctuation and caps the bonus at zero",()=>{
  assert.deepEqual(checkOpener("bone!","done",30),{accepted:true,errors:1,seconds:30,bonus:1140});
  assert.equal(checkOpener("ba-ne","DONE",599).bonus,2);
  assert.equal(checkOpener("DONE","DONE",600).bonus,0);
  assert.equal(checkOpener("DONE","DONE",601).bonus,0);
  assert.equal(checkOpener("cart","DONE",10).accepted,false);
  assert.equal(checkOpener("don","DONE",10).errors,null);
  assert.throws(()=>makePacket("not a code"));
});

test("a Regional crib must identify three bands, not just contain several letters",()=>{
  const recover=(tokens,plain)=>tokens.map((token,i)=>{
    const n=Number(token)||100;
    return merged[(merged.indexOf(plain[i])-(n-1)%25+25)%25];
  }).join("");
  const good=["06","30","26","97"], bad=["06","19","26","29"];
  assert.equal(recover(good,"READ"),"MAAH");
  assert.equal(recover(bad,"READ"),"MMAA");
  assert.equal(cribBands(good),3);
  assert.equal(cribBands(bad),2);
  assert.equal(cribBands(["25","26","00"]),3);
});

test("existing v1 packet code keeps its exact questions and answer key",()=>{
  const packet=JSON.stringify(makePacket("soso-review"));
  assert.equal(createHash("sha256").update(packet).digest("hex"),
    "c57acd057c6c16777a4c5453d004651811416fe9a28b4a6deef1007ec393f7b8");
});

test("every listed practice mode opens offline and reproduces its answer",()=>{
  const path=join(__dirname,"runtime");
  const markup=readFileSync(join(path,"practice-tests.html"),"utf8");
  const environment=vm.createContext({});
  for(const [,script] of markup.matchAll(/<script defer src="([^"]+)"><\/script>/g))
    vm.runInContext(readFileSync(join(path,script),"utf8"),environment);
  const browser=vm.runInContext("CodebustersPractice.makePacket",environment);
  const modes=[...markup.matchAll(/<option value="([^"]+)"/g)].map(match=>match[1]);
  assert.ok(modes.includes("complete-columnar"));
  assert.ok(modes.includes("homophonic-key-letters"));
  for(const mode of modes) {
    const expected=makePacket("author-drill",mode);
    assert.ok(expected.every(q=>q.text && q.answer && q.proof),mode);
    assert.equal(JSON.stringify(browser("author-drill",mode)),JSON.stringify(expected),mode);
  }
});
