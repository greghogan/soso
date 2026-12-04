/* Two original State-format Porta cryptanalysis fixtures. */
"use strict";
const CodebustersPortaState=(()=>{
  const P=typeof module==="undefined"?CodebustersPorta:require("./porta.js");
  const fixtures=Object.freeze([
    Object.freeze({answer:"WE TESTED THE HINGE BEFORE WE TIGHTENED THE SCREWS ON THE FRAME.",key:"GLOVE",crib:"HINGE",start:12}),
    Object.freeze({answer:"WHEN THE SPRING SLIPS, MEASURE THE DISTANCE BEFORE YOU MOVE THE STOP.",key:"SPRING",crib:"DISTANCE",start:29})
  ]);
  function makePuzzle(i=1) {
    if (!Number.isInteger(i)||!fixtures[i]) throw new Error("Unknown State Porta exercise.");
    const {answer,key,crib,start}=fixtures[i], period=key.length;
    if (P.letters(answer).slice(start-1,start-1+crib.length)!==crib)
      throw new Error("Plaintext does not match the Porta crib.");
    const complete=P.letters(P.transform(answer,key));
    const cycle=P.recoverRows(complete,period,crib,start);
    if (cycle.some(x=>!x)) throw new Error("This fixture needs one directly inferred row per slot.");
    const end=start+crib.length-1;
    return {type:"Porta cryptanalysis",family:"porta-crib",answer,
      text:complete.match(/.{1,5}/g).join(" "),cribSpan:{start,end},
      hint:`The keyword is ${period} letters long. Cipher letters ${start}–${end} (${complete.slice(start-1,end)}) decode to ${crib}. Ignore grouping spaces.`,
      proof:{period,cycle,authorKey:key}};
  }
  return {fixtures,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersPortaState;
