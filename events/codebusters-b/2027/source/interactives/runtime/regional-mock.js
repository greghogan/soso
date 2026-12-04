/* Printable practice packets and the Division B practice scoring rules. */
"use strict";
const CodebustersFullMock=(()=>{
const isNode=typeof module!=="undefined" && !!module.exports;
const {profiles,validateSchedule,resourceTables}=(isNode?require("./mock-profiles.js"):CodebustersMockProfiles);
const S=(isNode?require("./english-substitution.js"):CodebustersEnglishSubstitution), W=(isNode?require("./classical-warmups.js"):CodebustersClassicalWarmups);
const B=(isNode?require("./baconian.js"):CodebustersBaconian), B24=(isNode?require("./baconian-24.js"):CodebustersBaconian24), C=(isNode?require("./checkerboard.js"):CodebustersCheckerboard), P=(isNode?require("./porta.js"):CodebustersPorta);
const N=(isNode?require("./nihilist.js"):CodebustersNihilist), N2=(isNode?require("./nihilist-fixtures.js"):CodebustersNihilistFixtures);
const K=(isNode?require("./cryptarithms.js"):CodebustersCryptarithms), X=(isNode?require("./xenocrypt.js"):CodebustersXenocrypt);
const T=(isNode?require("./complete-columnar.js"):CodebustersCompleteColumnar), F=(isNode?require("./fractionated-morse.js"):CodebustersFractionatedMorse);
const F2=(isNode?require("./fractionated-morse-fixtures.js"):CodebustersFractionatedMorseFixtures), H=(isNode?require("./homophonic-mock.js"):CodebustersHomophonicMock);

const banks=Object.freeze({
  "aristocrat-timed":[()=>S.makePuzzle(0),()=>S.makePuzzle(1)],
  aristocrat:Array.from({length:6},(_,i)=>()=>S.makePuzzle(i+2)),
  patristocrat:[()=>S.makePuzzle(8),()=>S.makePuzzle(9)],
  atbash:[()=>W.makePuzzle(0),()=>W.makePuzzle(1)],
  caesar:[()=>W.makePuzzle(2),()=>W.makePuzzle(3)],
  baconian:[()=>B.makePuzzle(0),()=>B.makePuzzle(1),()=>B.makePuzzle(2)],
  "checkerboard-keys":[()=>C.makePuzzle(0),()=>C.makePuzzle(1)],
  "porta-key":[()=>P.makePuzzle(0),()=>P.makePuzzle(1)],
  "nihilist-keys":[()=>N.makePuzzle(),N2.makeLeadPuzzle],
  cryptarithm:[()=>K.makePuzzle(1),()=>K.makePuzzle(2),()=>K.makePuzzle(0)],
  "complete-columnar":[()=>T.makePuzzle(0),()=>T.makePuzzle(1)],
  xenocrypt:[0,1,2].map(example=>()=>X.makePuzzle({example})),
  "fractionated-morse":[()=>F.makePuzzle(),F2.makeCoilPuzzle],
  homophonic:[()=>H.makePuzzle(0),()=>H.makePuzzle(1)]
});
const advancedBanks=Object.freeze({
  "checkerboard-crib":[()=>C.makePuzzle(2)],
  "porta-crib":[0,1].map(i=>()=>(isNode?require("./porta-state.js"):CodebustersPortaState).makePuzzle(i)),
  "nihilist-crib":[()=>(isNode?require("./nihilist-state.js"):CodebustersNihilistState).makePuzzle()],
  "homophonic-key-letters":[()=>H.makePuzzle(2)]
});
function randomFor(seed) {
  let state=2166136261;
  for (const char of seed) state=Math.imul(state^char.charCodeAt(0),16777619);
  return limit=>{
    state=(Math.imul(state,1664525)+1013904223)>>>0;
    return Math.floor(state/4294967296*limit);
  };
}
function shuffled(values,pick) {
  const queue=[...values];
  for (let i=queue.length-1;i>0;i--) {
    const j=pick(i+1);
    [queue[i],queue[j]]=[queue[j],queue[i]];
  }
  return queue;
}
// Keep each bank index stable so saved packet codes reproduce the same questions.
const spanishD2=[
  ()=>X.makePuzzle({example:3,keyword:"LANTERN",offset:3}),
  ()=>X.makePuzzle({example:4,keyword:"BRICK",offset:2})
];
const unplacedHomophonic=[()=>H.makeUnplacedPuzzle(0),()=>H.makeUnplacedPuzzle(1)];
const regionalBaconian=[...banks.baconian,B.makeInferencePuzzle];

function makeDrill(seed,family) {
  const drills={baconian:regionalBaconian,"homophonic-key-letters":unplacedHomophonic};
  const bank=drills[family]??banks[family]??advancedBanks[family];
  if (!Array.isArray(bank)) throw new Error("Unknown practice mode.");
  const pick=randomFor("drill-2027/"+seed+"/"+family);
  return bank[pick(bank.length)]();
}
function makePacket(tier,seed,revision) {
  if (typeof seed!=="string" || !/^[a-z0-9]{1,24}$/.test(seed))
    throw new Error("A draft seed takes 1–24 lowercase letters or digits.");
  if (![1,2,3,4,5,6,7,8].includes(revision)) throw new Error("Unknown packet revision.");
  const code=(tier==="state"?"s":"r")+"2027d"+revision+"-"+seed;
  const profile=profiles[tier];
  validateSchedule(profile);
  const rand=randomFor(code);
  const indexed=(family,bank,base=1)=>shuffled(bank.map((create,i)=>({create,id:family+":"+(base+i)})),rand);
  function pool(family) {
    if (family==="xenocrypt" && revision>=2) return indexed(family,[...banks[family],...spanishD2]);
    if (family==="aristocrat-timed" && revision>=3)
      return indexed(family,[...banks[family],...[10,11,12,13].map(i=>()=>S.makePuzzle(i))]);
    // Assign distinct Columnar passages to the two tiers in d4, preserving prior IDs.
    if (family==="complete-columnar" && tier==="state" && revision>=4)
      return indexed(family,[()=>T.makePuzzle(2),()=>T.makePuzzle(3)],3);
    if (family==="fractionated-morse" && tier==="state" && revision>=5)
      return indexed(family,[()=>F2.makeAdvancedPuzzle(0),()=>F2.makeAdvancedPuzzle(1)],3);
    if (family==="baconian" && tier==="state" && revision>=6)
      return indexed(family,[0,1,2].map(i=>()=>B24.makePuzzle(i)),4);
    if (family==="baconian" && revision>=8)
      return indexed(family,regionalBaconian);
    if (family==="cryptarithm" && tier==="state" && revision>=7)
      return indexed(family,[()=>K.makePuzzle(3),()=>K.makePuzzle(4)],4);
    return indexed(family,banks[family]);
  }
  const pools=Object.fromEntries(Object.keys(banks).sort().map(f=>[f,pool(f)]));
  if (tier==="state") for (const [family,bank] of Object.entries(advancedBanks)) pools[family]=indexed(family,bank);
  if (tier==="state" && revision>=8) {
    pools["homophonic-key-letters"]=indexed("homophonic-key-letters",unplacedHomophonic,2);
  }
  const student=[], key=[], used=new Set();
  for (const [i,slot] of profile.slots.entries()) {
    const pick=pools[slot.family]?.pop();
    if (!pick) throw new Error("Insufficient distinct questions for "+slot.family);
    const q=pick.create(), n=i+1;
    // Normalize only for the cross-bank repeat check. Family-specific grading is separate.
    const bare=q.answer.normalize("NFD").toUpperCase().replace(/[^A-Z]/g,"");
    if (!bare || used.has(bare)) throw new Error("Repeated or missing plaintext in the selected packet.");
    used.add(bare);
    const problem={n,family:slot.family,type:q.type,special:slot.special,timed:n===1,text:q.text,hint:q.hint};
    if (q.table) problem.table=q.table;
    if (q.code) problem.code=q.code;
    if (q.cribSpan) problem.cribSpan=q.cribSpan;
    student.push(problem);
    key.push({n,family:slot.family,special:slot.special,answer:q.answer,proof:q.proof,itemId:pick.id});
  }
  return {code,minutes:profile.minutes,resourceTableNames:resourceTables(profile),student,key};
}
const makeRegional=(seed="review",revision=1)=>makePacket("regional",seed,revision);
const makeState=(seed="review",revision=1)=>makePacket("state",seed,revision);
function fromCode(code) {
  const m=/^([rs])2027d([1-8])-([a-z0-9]{1,24})$/.exec(code);
  if (!m) throw new Error("Unknown full mock code.");
  return (m[1]==="s"?makeState:makeRegional)(m[3],Number(m[2]));
}
// Authored practice values. They are fixed by family and do not change saved questions.
const points=Object.freeze({
  "aristocrat-timed":225, aristocrat:225, patristocrat:475, xenocrypt:400,
  atbash:100, caesar:125, baconian:250, "checkerboard-keys":250,
  "complete-columnar":275, cryptarithm:275, "fractionated-morse":400,
  "nihilist-keys":225, "porta-key":200, homophonic:275,
  "checkerboard-crib":400, "nihilist-crib":425, "porta-crib":275,
  "homophonic-key-letters":375
});
function questionPoints({family,points:authored}) {
  if (authored !== undefined) return authored;
  if (!Object.hasOwn(points,family)) throw new Error("Unknown scoring family.");
  return points[family];
}
function scorePacket(packet, errors, acceptedSeconds=null) {
  let ordinary=0, marked=0;
  const rows=packet.student.map(q=>{
    const value=questionPoints(q);
    const count=errors.get(q.n);
    if (!Number.isSafeInteger(count) || count<0) return null;
    const free=q.freeErrors??(q.family==="cryptarithm"?0:2);
    const earned=Math.max(0,value-100*Math.max(0,count-free));
    ordinary+=earned;
    if (q.special && earned===value) marked++;
    return earned;
  });
  const timing=Number.isFinite(acceptedSeconds) && acceptedSeconds>=0?
    Math.max(0,2*(600-acceptedSeconds)):0;
  const special=[0,150,400,750][marked];
  return {rows,ordinary,timing,special,marked,total:ordinary+timing+special};
}
return {makeRegional,makeState,fromCode,makeDrill,questionPoints,scorePacket};
})();
if (typeof module!=="undefined") module.exports=CodebustersFullMock;
