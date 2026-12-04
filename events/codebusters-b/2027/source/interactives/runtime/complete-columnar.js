/* Complete Columnar mock fixtures and author-side crib check. No dependencies. */
"use strict";
const CodebustersCompleteColumnar = (() => {
  const letters = text => text.toUpperCase().replace(/[^A-Z]/g,"");
  const examples=Object.freeze([
    Object.freeze({answer:"CHECK EACH JOINT BEFORE YOU RELEASE THE FIRST BALL", keyword:"TRACKS", crib:"CHECK EACH"}),
    Object.freeze({answer:"MARK EACH TRACK SUPPORT BEFORE THE FIRST PRACTICE RUN", keyword:"LEVEL", crib:"FIRST PRACTICE"}),
    Object.freeze({answer:"LABEL BOTH ENDS OF THE TIMING INSERT BEFORE YOU TAPE DOWN BOTH RAILS", keyword:"BRIDGES", crib:"TIMING INSERT"}),
    Object.freeze({answer:"MEASURE THE GAP AT BOTH ENDS BEFORE YOU TAPE THE NEW RAILS IN PLACE", keyword:"WOODEN", crib:"NEW RAILS IN PLACE"})
  ]);
  function keyOrder(keyword) {
    const key=keyword.toUpperCase();
    if (!/^[A-Z]{2,11}$/.test(key)) throw new Error("Use a keyword of 2–11 letters.");
    return [...key].map((_,i)=>i).sort((a,b)=>key.charCodeAt(a)-key.charCodeAt(b) || a-b);
  }
  function encrypt(plaintext,keyword) {
    const plain=letters(plaintext), order=keyOrder(keyword), width=order.length;
    if (!plain.length || plain.length%width) throw new Error("Plaintext must fill an exact rectangle.");
    return order.map(c=>[...plain].filter((_,i)=>i%width===c).join("")).join("");
  }
  function decrypt(ciphertext,keyword) {
    const cipher=letters(ciphertext), order=keyOrder(keyword), width=order.length;
    if (!cipher.length || cipher.length%width) throw new Error("Ciphertext must fill an exact rectangle.");
    const height=cipher.length/width, columns=Array(width);
    order.forEach((col,i)=>columns[col]=cipher.slice(i*height,(i+1)*height));
    return readRows(columns);
  }
  function readRows(columns) {
    let plain="";
    for (let row=0;row<columns[0].length;row++)
      for (const column of columns) plain+=column[row];
    return plain;
  }
  function countCribCandidates(ciphertext,crib,{maxWidth=9,cribShortfall=1}={}) {
    if (!Number.isInteger(maxWidth) || maxWidth<2 || maxWidth>11 ||
        !Number.isInteger(cribShortfall) || cribShortfall<1 || cribShortfall>3)
      throw new Error("Use a maximum width of 2–11 and crib shortfall of 1–3.");
    const cipher=letters(ciphertext), known=letters(crib);
    if (!cipher.length || !known.length || known.length>cipher.length)
      throw new Error("Use nonempty ciphertext and a crib no longer than the message.");
    const distinct=new Set(), widths=[];
    for (let width=2;width<=maxWidth;width++) {
      if (cipher.length%width || known.length<width-cribShortfall) continue;
      const height=cipher.length/width;
      const columns=Array.from({length:width},(_,i)=>cipher.slice(i*height,(i+1)*height));
      const seen=new Set(), orders=Array(width);
      // For every possible crib start, intersect the allowed transmitted columns
      // for each plaintext column. Assign each transmitted column exactly once.
      for (let start=0;start<=cipher.length-known.length;start++) {
        const options=Array.from({length:width},()=>Array.from({length:width},(_,i)=>i));
        for (let i=0;i<known.length;i++) {
          const pos=start+i, c=pos%width, row=Math.floor(pos/width);
          options[c]=options[c].filter(j=>columns[j][row]===known[i]);
        }
        if (options.some(o=>!o.length)) continue;
        const next=[...options.keys()].sort((a,b)=>options[a].length-options[b].length);
        function assign(depth,used) {
          if (depth===width) {
            const signature=orders.join(",");
            if (!seen.has(signature)) {
              seen.add(signature);
              distinct.add(readRows(orders.map(j=>columns[j])));
            }
            return;
          }
          const c=next[depth];
          for (const j of options[c]) if (!(used & (1<<j))) {
            orders[c]=j;
            assign(depth+1,used | (1<<j));
          }
        }
        assign(0,0);
      }
      if (seen.size) widths.push({width,orders:seen.size});
    }
    return {widths, distinctPlaintexts:distinct.size};
  }
  function makePuzzle(index=0) {
    if (!Number.isInteger(index) || !examples[index]) throw new Error("Unknown Complete Columnar exercise.");
    const {answer,keyword,crib}=examples[index], order=keyOrder(keyword);
    const cipher=encrypt(answer,keyword), width=order.length, height=cipher.length/width;
    return {type:"Complete Columnar cryptanalysis",text:cipher.match(/.{1,5}/g).join(" "),
      hint:"The full rectangle has 2–9 columns and no padding. Find the unmarked crib: "+crib+".",
      answer,proof:{keyword,width,height,readOrder:order.map(i=>i+1)}};
  }
  return {examples,keyOrder,encrypt,decrypt,countCribCandidates,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersCompleteColumnar;
