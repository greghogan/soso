/* Original 24-cell Baconian passages. I/J and U/V share cells. */
"use strict";
const CodebustersBaconian24=(()=>{
  const cells="ABCDEFGHIKLMNOPQRSTUWXYZ";
  const fold=text=>text.toUpperCase().replace(/[^A-Z]/g,"").replaceAll("J","I").replaceAll("V","U");
  const fixtures=Object.freeze([
    {mode:"symbols",answer:"CHECK THE JOINT BEFORE THE RUN",
      text:"+++=+ ++=== ++=++ +++=+ +=++= =++=+ ++=== ++=++ +=+++ +==+= +=+++ +==++ =++=+ ++++= ++=++ ++=+= +==+= =++++ ++=++ =++=+ ++=== ++=++ =++++ =++== +==++"},
    {mode:"letters",answer:"KEEP THE BALL AWAY FROM THE EDGE",
      text:"CWDKR GAUBI KEYFM BVPWD SMGNH JDXRY AHOIC ELFMT ICJDK MTAUB DXEYF HBICJ YFZGA CJDKE TAUOI KEYFZ OICJD FZTAU JQKRY NHBVC ELSZT ICWDK MGNHB DKEYS HBVPJ LFZGA"},
    {mode:"word",answer:"MARK THE RAMP AND CHECK THE RAIL",
      text:"GRASS CABLE SHALE CRAFT SCARE ABOUT BLOCK SHADE BADGE DRAWS CROWD CABLE CROAK CHEST BEARD ABOUT BLOCK BEARD CRAFT SCARE ABOUT BLOCK SHALE BADGE BRICK CRANE"}
  ].map(Object.freeze));
  function decode(text,mode) {
    return text.trim().split(/\s+/).map(g=>{
      if (mode==="symbols" ? !/^[+=]{5}$/.test(g) : !/^[A-Z]{5}$/.test(g))
        throw new Error("Use five characters per group.");
      const bits=[...g].map(c=>mode==="symbols"?Number(c==="="):Number(c>"M")).join("");
      const letter=cells[parseInt(bits,2)];
      if (!letter) throw new Error("Unused group for the 24-cell table.");
      return letter;
    }).join("");
  }
  function makePuzzle(index){
    const f=fixtures[index];
    if (!Number.isInteger(index)||!f) throw new Error("Unknown 24-cell Baconian question.");
    const {mode,text,answer}=f, decoded=decode(text,mode);
    if (decoded!==fold(answer)) throw new Error("Baconian key disagrees with printed cipher.");
    const intro="Use the 24-cell Baconian table (I/J and U/V share cells). One letter per group.";
    const rule=mode==="symbols"?"One symbol stands for A; the other for B.":"A–M stands for A; N–Z stands for B.";
    const crib=mode==="word"?" Words 1–7 (GRASS through BLOCK) decode to MARK THE.":"";
    if(crib&&!decoded.startsWith("MARKTHE")) throw new Error("Incorrect crib.");
    const method=mode==="symbols"?"Plus = A, equals = B.":"A–M = A, N–Z = B.";
    return {type:"Baconian",text,answer,hint:intro+" "+rule+crib,table:24,
      cribSpan:crib?{start:1,end:7}:null,
      proof:"24-cell table · "+method+" Raw letters: "+decoded+". Restore ordinary spelling for merged cells."};
  }
  return {cells,fold,decode,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersBaconian24;
