/* Original State-style no-square Nihilist fixture. Student and coach data are separate in the packet. */
"use strict";
const CodebustersNihilistState=(()=>{
  const N=typeof module==="undefined"?CodebustersNihilist:require("./nihilist.js");
  const coords=Array.from({length:25},(_,i)=>11+10*Math.floor(i/5)+i%5);
  const valid=new Set(coords);
  function recoverCandidates(tokens,period) {
    if (!Number.isInteger(period)||period<1||tokens.length<period ||
        tokens.some(n=>!Number.isInteger(n)||n<22||n>110)) throw new Error("Invalid period or full sums.");
    return Array.from({length:period},(_,slot)=>coords.filter(k=>
      tokens.every((n,i)=>i%period!==slot||valid.has(n-k))));
  }
  function makePuzzle(){
    const answer="WE FIXED THE LOOSE WIRE BEFORE WE MEASURED THE VOLTAGE ACROSS THE FUSE";
    const squareKey="FLINT", additiveKey="WAX", period=additiveKey.length;
    const crib="FIXED THE LOOSE WIRE", start=3, normalized=N.letters(crib);
    const tokens=N.encode(answer,squareKey,additiveKey), end=start+normalized.length-1;
    if (normalized.length<2*period || N.letters(answer).slice(start-1,end)!==normalized)
      throw new Error("Invalid located crib.");
    const candidates=recoverCandidates(tokens,period);
    if (candidates.some(x=>x.length!==1)) throw new Error("Numeric key must be forced.");
    const cycle=candidates.flat();
    const groups=[];
    for (let i=0;i<tokens.length;i+=12) groups.push(tokens.slice(i,i+12).join(" "));
    return {type:"Nihilist cryptanalysis",tokens,cribSpan:{start,end},answer,
      text:groups.join("\n"),
      hint:`The additive keyword has ${period} letters. Use the full sums below. Numbers ${start}–${end} decode to ${crib}. Count from 1 across line breaks; the square is not supplied.`,
      proof:"Additive coordinates: "+cycle.join(", ")+". At position 10, 77−51=26 rules out 51; at position 44, 52−22=30 rules out 22; at position 6, 78−51=27 and 78−52=26 rule out both rivals. Subtract the repeating cycle. Label 12 residual coordinates with the crib, then test BEFORE, MEASURED, ACROSS, VOLTAGE, and FUSE against every matching number. Author square: "+N.square(squareKey).rows.join(" / ")+". Neither keyword is needed for scoring."};
  }
  return {recoverCandidates,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersNihilistState;
