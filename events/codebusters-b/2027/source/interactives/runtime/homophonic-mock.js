/* 2027 original Homophonic mock fixtures; separate from v1. */
"use strict";
const CodebustersHomophonicMock=(()=>{
  const alphabet="ABCDEFGHIKLMNOPQRSTUVWXYZ";
  const plain=text=>text.toUpperCase().replace(/[^A-Z]/g,"").replace(/J/g,"I");
  const originals=[
  {
    "tokens": "18 29 66 02 47 76 45 70 51 54 26 00 42 34 45 04 04 10 01 87 88 96 99 87 62 70 67 51 38 49 42 31 45 04 11 13 18 96 99 88 96 99 59 73 70 60 50 42 33 42 50 16 19 12",
    "key": "BOLT",
    "answer": "TRACK THE LOOSE WHEEL BEFORE WE BLAME THE MOTOR FOR THE UNEVEN RUN.",
    "crib": "TRACK",
    "position": 1
  },
  {
    "tokens": "68 24 32 66 17 48 61 82 29 70 16 61 49 29 49 11 17 25 03 77 85 88 76 90 64 61 53 64 29 26 45 37 29 12 02 03 11 00 76 99 81 98 61 63 65 69 33 34 29 33 48 24 08 03",
    "key": "CLUE",
    "answer": "MARK THE LOOSE JOINT BEFORE THE WHOLE WOODEN DECK BEGINS TO SHAKE.",
    "crib": "MARK THE",
    "position": 1
  },
  {
    "tokens": "80 33 69 37 69 17 30 56 61 69 38 44 41 45 34 03 17 20 06 91 99 80 94 91 75 53 53 57 30 47 34 42 30 16 09 07 13 76 91 90 00 81 58 00 70 58 33 30 28 36 34 13",
    "key": "CAMP",
    "answer": "THE METER WENT QUIET WHEN THE LOOSE WIRE SLIPPED OUT OF THE CLIP.",
    "partial": "CAM_"
  }
];
  const examples=Object.freeze(originals.map(Object.freeze));
  function tokenInfo(token) {
    if (typeof token!=="string" || !/^\d{2}$/.test(token))
      throw new Error("Keep each code pair as two digits.");
    const z=(token==="00"?100:Number(token))-1;
    return {r:Math.floor(z/25),c:z%25};
  }
  const mod=n=>(n+25)%25;
  function decode(tokens,keyword) {
    const key=plain(keyword);
    if (!/^[A-Za-z]{4}$/.test(keyword) || new Set(key).size!==4)
      throw new Error("Use four distinct keyword letters with I/J merged.");
    return tokens.map(token=>{
      const {r,c}=tokenInfo(token);
      return alphabet[mod(alphabet.indexOf(key[r])+c)];
    }).join("");
  }
  function recoverKey(tokens,clue,position) {
    const crib=plain(clue), key=Array(4).fill(null);
    if (!Number.isInteger(position)||position<1||!crib||position-1+crib.length>tokens.length)
      throw new Error("Use a located crib within the ciphertext.");
    for (const [i,letter] of [...crib].entries()) {
      const {r,c}=tokenInfo(tokens[position-1+i]), k=alphabet[mod(alphabet.indexOf(letter)-c)];
      if (key[r]!==null && key[r]!==k) throw new Error("Crib contradicts a row.");
      if (key.some((l,j)=>l===k&&j!==r)) throw new Error("Crib repeats a keyword letter.");
      key[r]=k;
    }
    if (key.filter(Boolean).length<3) throw new Error("Crib must reveal at least three distinct rows.");
    return key.map(l=>l??"_").join("");
  }
  const unplacedExercises=[
    {
      key:"WAVE", supplied:"A E V",
      answer:"MOVE THE CART BACK TO THE BLUE LINE BEFORE WE RELEASE THE BRAKE.",
      text:"67 18 92 30 | 74 79 76 | 58 05 72 74 | 06 05 99 14 | 23 69 | 23 63 09\n06 36 75 30 | 36 80 17 76 | 27 09 10 39 72 60 | 52 60\n21 76 15 09 56 73 76 | 74 12 76 | 57 42 56 35 09",
      opener:"MOVE gives band starts 67 → V, 18 → W, 92 → E and 30 → A."
    },
    {
      key:"SILT", supplied:"I S T",
      answer:"SEND THE RECORDED DEPTHS BEFORE THE RAIN COVERS THE LOWER TRAIL.",
      text:"58 13 95 46 | 76 50 47 | 57 70 68 22 99 69 70 12\n86 87 55 36 73 01 | 10 47 71 22 99 47 | 36 90 70 | 57 66 91 53\n68 31 61 87 99 35 | 36 50 13 | 51 96 05 87 25 | 59 25 83 26 19",
      opener:"SEND gives band starts 58 → L, 13 → S, 95 → T and 46 → I."
    }
  ];
  function makeUnplacedPuzzle(i) {
    const {key,supplied,answer,text,opener}=unplacedExercises[i];
    const tokens=text.match(/\d{2}/g);
    if (decode(tokens,key)!==plain(answer) || [...supplied.replaceAll(" ","")].some(c=>!key.includes(c)))
      throw new Error("Unplaced key clue or solution is inconsistent.");
    return {family:"homophonic-key-letters",type:"Homophonic",tokens,text,answer,
      hint:"Three of the four key letters are "+supplied+" in an unknown order. The bars mark word breaks.",
      proof:"Keyword "+key+". "+opener+" Read the rest using those same band starts."};
  }
  function makePuzzle(i=0) {
    if (!Number.isInteger(i)||!examples[i]) throw new Error("Unknown Homophonic exercise.");
    const {tokens:raw,key,answer,crib,position,partial}=examples[i], tokens=raw.split(" ");
    if (decode(tokens,key)!==plain(answer)) throw new Error("Incorrect answer key.");
    const known=crib?recoverKey(tokens,crib,position):partial;
    if ([...known].some((c,j)=>c!=="_"&&c!==key[j])) throw new Error("Clue disagrees with the key.");
    const cribSpan=crib?{start:position,end:position+plain(crib).length-1}:null;
    const lines=[];
    for (let j=0;j<tokens.length;j+=15) lines.push(tokens.slice(j,j+15).join(" "));
    return {family:crib?"homophonic":"homophonic-key-letters",type:"Homophonic",tokens,
      text:lines.join("\n"),answer,cribSpan,hint:crib?
        "Pairs "+cribSpan.start+"–"+cribSpan.end+" decode to "+crib+".":
        "The four-letter keyword begins "+partial+".",proof:{key,known}};
  }
  return {examples,plain,tokenInfo,decode,recoverKey,makePuzzle,makeUnplacedPuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersHomophonicMock;
