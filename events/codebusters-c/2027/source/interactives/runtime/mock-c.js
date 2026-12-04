/* Division C packet variants. The d8 bank retains the original shared item IDs. */
"use strict";
const CodebustersDivisionCMock=(()=>{
  const shared=typeof module==="undefined"?CodebustersFullMock:require("./regional-mock.js");
  const ciphers=typeof module==="undefined"?CodebustersDivisionCCiphers:require("./ciphers-c.js");
  const baseRevision=8;
  function makePacket(tier,seed,revision) {
    if (typeof seed!=="string" || !/^[a-z0-9]{1,24}$/.test(seed) || revision!==1)
      throw new Error("Unknown Division C test code.");
    const higher=tier==="state";
    const base=(higher?shared.makeState:shared.makeRegional)(seed,baseRevision);
    const code=(higher?"s":"r")+"2027c1-"+seed;
    let variation=0;
    for (const char of seed) variation=(variation*31+char.charCodeAt(0))>>>0;
    variation%=2;
    const student=[],key=[];
    const counts=new Map();
    for (const question of base.student) {
      const {family,n,special}=question;
      const index=counts.get(family)??0;
      counts.set(family,index+1);
      let fixture,slot=family,value,freeErrors,variant;
      if (family==="atbash") {
        variant=higher?[1,2+variation][index]:[0,2][variation];
        fixture=ciphers.makeKeyword(variant);
        slot="keyword-aristocrat";
        value=variant>=2?450:300;
        freeErrors=0;
      } else if (family==="caesar" && (!higher || index===1)) {
        variant=variation;
        fixture=ciphers.makeSpanish(variant,"K2");
        slot="xenocrypt";
        value=400;
      } else if (family==="caesar") {
        variant=0;
        fixture=ciphers.makeKeyword(variant);
        slot="keyword-aristocrat";
        value=300;
        freeErrors=0;
      } else if (family==="patristocrat" && (!higher || index===1)) {
        variant=1;
        fixture=ciphers.makePatristocrat(variant);
      } else if (family==="complete-columnar" && higher) {
        variant=(index+variation)%2;
        fixture=ciphers.makeWideColumnar(variant);
        value=425;
      } else if (family==="homophonic" || family==="homophonic-key-letters") {
        const supplied=family==="homophonic-key-letters";
        variant=variation+(supplied?2:0);
        fixture=ciphers.makeHomophonic(variant,supplied);
      }
      if (fixture) {
        student.push({n,family:slot,special,timed:question.timed,type:fixture.type,text:fixture.text,
          hint:fixture.hint,...(value===undefined?{}:{points:value}),...(freeErrors===undefined?{}:{freeErrors})});
        key.push({n,family:slot,special,answer:fixture.answer,proof:fixture.proof,itemId:"c1/"+slot+":"+variant});
      } else {
        student.push(question);
        key.push(base.key[n-1]);
      }
    }
    const used=new Set(key.map(row=>row.answer.normalize("NFD").toUpperCase().replace(/[^A-Z]/g,"")));
    if (used.size!==key.length) throw new Error("Repeated answer in the Division C packet.");
    return {code,minutes:base.minutes,student,key,resourceTableNames:[
      "English letter frequencies","Spanish letter frequencies","Morse code","Porta","Baconian"
    ]};
  }
  const makeRegional=(seed="review",revision=1)=>makePacket("regional",seed,revision);
  const makeState=(seed="review",revision=1)=>makePacket("state",seed,revision);
  function fromCode(code) {
    const match=/^([rs])2027c1-([a-z0-9]{1,24})$/.exec(code);
    if (!match) throw new Error("Unknown Division C test code.");
    return (match[1]==="s"?makeState:makeRegional)(match[2]);
  }
  return {makeRegional,makeState,fromCode,questionPoints:shared.questionPoints,scorePacket:shared.scorePacket};
})();
if (typeof module!=="undefined") module.exports=CodebustersDivisionCMock;
