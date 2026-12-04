/* Original SOSO Checkerboard exercises; no network or dependencies. */
"use strict";
const CodebustersCheckerboard = (() => {
  const alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ";
  const letters = text => text.toUpperCase().replace(/[^A-Z]/g,"").replace(/J/g,"I");
  const freeze = fixture => Object.freeze(fixture);
  const examples = Object.freeze([
    freeze({squareKey:"GEOMETRY",rows:"BRICK",columns:"FLAME",
      answer:"AFTER THE LAST TRIAL, RETURN EACH METAL WEIGHT TO THE BLUE DRAWER."}),
    freeze({squareKey:"COMPASS",rows:"SOUND",columns:"STONE",
      answer:"KEEP THE WHEELS STRAIGHT BEFORE YOU MARK THE DISTANCE ON THE FLOOR."}),
    freeze({squareKey:"BRIDGE",rows:"PLANT",columns:"MUSIC",crib:"BRIDGE WITH A LEVEL",position:28,
      answer:"BEFORE THE FINAL TRIAL CHECK THE BRIDGE WITH A LEVEL THEN RECORD EACH READING."})
  ]);
  function square(keyword) {
    if (!/^[A-Za-z]+$/.test(keyword)) throw new Error("Use a nonempty alphabetic square key.");
    return [...new Set(letters(keyword) + alphabet)].join("");
  }
  function headers(rows, columns) {
    const pair = [rows.toUpperCase(),columns.toUpperCase()];
    if (pair.some(key => !/^[A-Z]{5}$/.test(key) || new Set(key).size!==5))
      throw new Error("Use five distinct letters on each axis.");
    return pair;
  }
  function encode(plain, rows, columns, keyword) {
    const [r,c] = headers(rows,columns), grid = square(keyword);
    return [...letters(plain)].map(p => {
      const i=grid.indexOf(p);
      return r[Math.floor(i/5)] + c[i%5];
    });
  }
  function readPairs(text) {
    const words = text.trim().toUpperCase().split(/\s+/);
    if (words.some(word => !/^[A-Z]{2}$/.test(word))) throw new Error("Separate each two-letter pair with whitespace.");
    return words;
  }
  function decode(text,rows,columns,keyword) {
    const [r,c] = headers(rows,columns), grid = square(keyword);
    return readPairs(text).map(pair => {
      const i=r.indexOf(pair[0]), j=c.indexOf(pair[1]);
      if (i<0 || j<0) throw new Error("Cipher pair does not match its row and column headers.");
      return grid[5*i+j];
    }).join("");
  }
  function missingHeaders(text,rows,columns) {
    const [r,c] = headers(rows,columns);
    const pairs=readPairs(text), seenRows=new Set(), seenColumns=new Set();
    for (const [a,b] of pairs) {
      if (!r.includes(a) || !c.includes(b)) throw new Error("Cipher pair does not match its row and column headers.");
      seenRows.add(a); seenColumns.add(b);
    }
    return {rows:[...r].filter(x=>!seenRows.has(x)),columns:[...c].filter(x=>!seenColumns.has(x))};
  }
  function makePuzzle(index=0) {
    if (!Number.isInteger(index) || !examples[index]) throw new Error("Unknown Checkerboard exercise.");
    const {squareKey,rows,columns,answer,crib,position}=examples[index];
    const pairs=encode(answer,rows,columns,squareKey);
    const coverage=missingHeaders(pairs.join(" "),rows,columns);
    if (coverage.rows.length || coverage.columns.length) throw new Error("Incomplete row or column coverage.");
    let cribSpan=null;
    if (crib) {
      const normalized=letters(crib);
      if (normalized.length<5 || letters(answer).slice(position-1,position-1+normalized.length)!==normalized)
        throw new Error("Incorrect Checkerboard crib.");
      cribSpan={start:position,end:position+normalized.length-1};
    }
    const groups=[];
    for (let i=0;i<pairs.length;i+=14) groups.push(pairs.slice(i,i+14).join(" "));
    return {type:crib ? "Checkerboard cryptanalysis" : "Checkerboard with Polybius key",
      text:groups.join("\n"), answer, cribSpan,
      hint:crib ? "The square begins with a six-letter keyword with six distinct letters, followed by the remaining letters in alphabetical order. Pairs "+cribSpan.start+"–"+cribSpan.end+" decode to "+crib+"."
        : "Polybius key: "+squareKey+". Infer the row and column words.",
      proof:{rows,columns,squareKey,grid:square(squareKey).match(/.{5}/g)}};
  }
  return {examples,letters,square,encode,decode,missingHeaders,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersCheckerboard;
