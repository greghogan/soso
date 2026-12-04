/* Original Codebusters Atbash and Caesar fixtures. */
"use strict";
const CodebustersClassicalWarmups=(()=>{
  const alpha="ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  const atbash=text=>text.toUpperCase().replace(/[A-Z]/g,c=>alpha[25-alpha.indexOf(c)]);
  function caesar(text,shift) {
    if (!Number.isSafeInteger(shift)) throw new Error("Use a whole-number Caesar shift.");
    const s=((shift%26)+26)%26;
    return text.toUpperCase().replace(/[A-Z]/g,c=>alpha[(alpha.indexOf(c)+s)%26]);
  }
  const examples=Object.freeze([
    Object.freeze({type:"Atbash",answer:"COMPARE THE TWO SAMPLES BEFORE YOU LABEL THEM."}),
    Object.freeze({type:"Atbash",answer:"TIGHTEN THE CLAMP BEFORE ADDING ANOTHER WEIGHT."}),
    Object.freeze({type:"Caesar",answer:"TURN THE KNOB SLOWLY UNTIL BOTH MARKS LINE UP.",shift:7}),
    Object.freeze({type:"Caesar",answer:"USE A FRESH FILTER FOR THE SECOND WATER SAMPLE.",shift:19})
  ]);
  function makePuzzle(i=0) {
    if (!Number.isInteger(i) || !examples[i]) throw new Error("Unknown warm-up exercise.");
    const {type,answer,shift}=examples[i];
    return {type,answer,text:type==="Atbash"?atbash(answer):caesar(answer,shift),
      hint:type==="Atbash"?"Decode with the Atbash alphabet.":"A-to-Z letter order wraps around. Find the shift used to encode the message.",
      proof:type==="Atbash"?"A ↔ Z, B ↔ Y, C ↔ X, …":"Encoding shift: +"+shift+"; decoding shift: −"+shift+"."};
  }
  return {atbash,caesar,examples,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersClassicalWarmups;
