/* SOSO Porta practice; no network or external data. */
"use strict";
const CodebustersPorta = (() => {
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  const examples = Object.freeze([
    Object.freeze({answer:"SET THE CALIPER TO ZERO BEFORE YOU MEASURE THE BRACKET.",key:"TRACK"}),
    Object.freeze({answer:"CLIP THE WIRES TO THE TERMINALS, THEN RECORD THE VOLTAGE.",key:"METER"}),
    Object.freeze({answer:"WHEN THE BRIDGE SHAKES, CHECK EACH JOINT BEFORE ADDING WEIGHT.",key:"FLASH",crib:"CHECK",position:20})
  ]);
  const mod13 = n => (n+13)%13;
  const letters = text => text.toUpperCase().replace(/[^A-Z]/g,"");
  const row = keyLetter => Math.floor(alphabet.indexOf(keyLetter)/2);
  const pair = index => alphabet.slice(2*index,2*index+2);
  function apply(letter,r) {
    const p = alphabet.indexOf(letter);
    return alphabet[p<13 ? 13+mod13(p+r) : mod13(p-13-r)];
  }
  function transform(text,key) {
    const keyword = key.toUpperCase();
    if (!/^[A-Z]+$/.test(keyword)) throw new Error("Use letters only in the key.");
    let i=0;
    return text.toUpperCase().replace(/[A-Z]/g,letter=>apply(letter,row(keyword[i++%keyword.length])));
  }
  function recoverRows(text,period,crib,position) {
    const cipher=letters(text), plain=letters(crib);
    if (!Number.isInteger(period) || period<1 ||
      !Number.isInteger(position) || position<1 || position-1+plain.length>cipher.length || plain.length<3)
      throw new Error("Use a known positive period and a located crib of at least three letters.");
    const found=Array(period).fill(null);
    [...plain].forEach((p,i)=>{
      const absolute=position-1+i, column=absolute%period, c=cipher[absolute];
      const match=Array.from({length:13},(_,r)=>r).find(r=>apply(p,r)===c);
      if (match===undefined || (found[column]!==null && found[column]!==match))
        throw new Error("Crib contradicts the stated period or cipher.");
      found[column]=match;
    });
    return found.map(r=>r===null?null:pair(r));
  }
  function makePuzzle(index=0) {
    if (!Number.isInteger(index) || index<0 || index>=examples.length) throw new Error("Unknown Porta exercise.");
    const {answer,key,crib,position}=examples[index];
    const encrypted=transform(answer,key);
    const rows=[...key].map(letter=>pair(row(letter)));
    const text=crib ? letters(encrypted).match(/.{1,5}/g).join(" ") : encrypted;
    return {type:crib ? "Porta crib with known period" : "Porta with key",text,answer,
      hint:crib ? "Period: "+key.length+". Letters "+position+"–"+(position+crib.length-1)+
        " decode to "+crib+". Ignore grouping spaces." : "Decode with key "+key+".",
      proof:"Porta rows: "+rows.join(" / ")};
  }
  return {examples,letters,transform,recoverRows,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersPorta;
