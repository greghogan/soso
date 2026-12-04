/* Additional original Fractionated Morse fixtures. */
"use strict";
const CodebustersFractionatedMorseFixtures=(()=>{
  const engine=typeof module==="undefined"?CodebustersFractionatedMorse:require("./fractionated-morse.js");
  const coil=Object.freeze({plaintext:"COUNT THE TURNS ON THE SMALL COIL BEFORE YOU ATTACH THE METER",
    keyword:"COBALT",crib:"SMALL COIL BEFORE"});
  const advanced=Object.freeze([
    Object.freeze({plaintext:"WE TRACED THE WIRE FROM THE SWITCH TO THE LAMP",keyword:"SWITCH",crib:"THE SWITCH TO"}),
    Object.freeze({plaintext:"MEASURE THE DROP BEFORE YOU CHANGE THE RAMP",keyword:"SUPPORT",crib:"DROP BEFORE"})
  ]);
  function makeAdvancedPuzzle(i){
    if (!Number.isInteger(i)||!advanced[i]) throw new Error("Unknown Fractionated Morse exercise.");
    const q=engine.makePuzzle(advanced[i]), {clue}=q;
    const start=clue.ciphertextPosition, end=clue.completePositions.at(-1);
    if (clue.symbolInTriplet!==1 || clue.completePositions[0]!==start)
      throw new Error("This print hint requires an aligned crib start.");
    const encoded=engine.encode(advanced[i].plaintext,advanced[i].keyword);
    const stop=encoded.answer.indexOf(clue.crib)+clue.crib.length-1;
    if (encoded.ends[stop]!==end*3) throw new Error("This print hint requires an aligned crib end.");
    return {...q,text:q.text.match(/.{1,5}/g).join(" "),
      hint:`Cipher letters ${start}–${end} (${q.text.slice(start-1,end)}) encode the Morse stream for ${clue.crib}. Ignore spaces in the cipher. Decode the full message.`,
      proof:q.proof+" · Crib reveals "+Object.entries(clue.mappings).map(([a,b])=>a+"="+b).join(", ")};
  }
  return Object.freeze({coil,advanced,makeCoilPuzzle:()=>engine.makePuzzle(coil),makeAdvancedPuzzle});
})();
if (typeof module!=="undefined") module.exports=CodebustersFractionatedMorseFixtures;
