/* Second original given-keys Nihilist question; full sums, never digits mod 10. */
"use strict";
const CodebustersNihilistFixtures=(()=>{
  const N=typeof module==="undefined"?CodebustersNihilist:require("./nihilist.js");
  function makeLeadPuzzle(){
    const answer="PUT THE LONG LEAD ON THE LEFT TERMINAL", squareKey="FIELD", additiveKey="TRACE";
    const tokens=N.encode(answer,squareKey,additiveKey);
    return {type:"Nihilist with both keys",text:tokens.join(" "),tokens,answer,
      hint:"Build an I/J Polybius square with FIELD; repeat TRACE as the additive key.",
      proof:"Polybius rows: "+N.square(squareKey).rows.join(" / ")};
  }
  return Object.freeze({makeLeadPuzzle});
})();
if (typeof module!=="undefined") module.exports=CodebustersNihilistFixtures;
