/* Original SOSO Baconian fixtures using the explicitly stated 26-letter table. */
"use strict";
const CodebustersBaconian = (() => {
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  const letters=text=>text.toUpperCase().replace(/[^A-Z]/g,"");
  const toGroup=letter=>[...alphabet.indexOf(letter).toString(2).padStart(5,"0")]
    .map(bit=>bit==="0"?"A":"B").join("");
  const table=Object.freeze([...alphabet].map(letter=>Object.freeze({letter,group:toGroup(letter)})));
  const examples=Object.freeze([
    Object.freeze({answer:"MARK THE LEVEL BEFORE THE TRIAL",mode:"symbols",low:"+",high:"−"}),
    Object.freeze({answer:"PLACE THE RULER BESIDE THE TRACK",mode:"letters",low:"FGJMW",high:"KPRSY"}),
    Object.freeze({answer:"CHECK EACH CABLE BEFORE TESTING",mode:"word",crib:"CHECK",position:1})
  ]);
  const carrier=Object.freeze({A:"MAGIC",B:"BAKER",C:"ALARM",E:"LARGE",F:"CARDS",G:"EARTH",
    H:"CARRY",I:"BRICK",K:"CRATE",L:"COAST",N:"CROFT",O:"CROWD",R:"SHALT",S:"SHARK",T:"SHARP"});
  function decodeGroup(group) {
    if (!/^[AB]{5}$/.test(group)) throw new Error("Each group needs five A/B positions.");
    const value=parseInt(group.replace(/A/g,"0").replace(/B/g,"1"),2);
    if (value>=26) throw new Error("This group is unused in the 26-letter table.");
    return alphabet[value];
  }
  function wordGroup(word) {
    if (!/^[A-Z]{5}$/.test(word)) throw new Error("A carrier word must have five letters.");
    return [...word].map(c=>c<="M"?"A":"B").join("");
  }
  function makePuzzle(index=0) {
    if (!Number.isInteger(index) || !examples[index]) throw new Error("Unknown Baconian exercise.");
    const {answer,mode,low,high,crib,position}=examples[index], plain=letters(answer);
    const groups=[...plain].map(toGroup);
    let cribSpan=null;
    const displayed=groups.map((group,i)=>{
      if (mode==="word") {
        const word=carrier[plain[i]];
        if (!word || wordGroup(word)!==group) throw new Error("Invalid Baconian carrier word.");
        return word;
      }
      return [...group].map((b,j)=>{
        const chars=b==="A"?low:high;
        return chars[(i+2*j)%chars.length];
      }).join("");
    });
    let hint;
    if (mode==="word") {
      if (crib.length<4 || plain.slice(position-1,position-1+crib.length)!==crib)
        throw new Error("A word Baconian needs a correct located crib of at least four letters.");
      cribSpan={start:position,end:position+crib.length-1};
      hint="Each word gives five positions. Letters A through M mean A; N through Z mean B. Words "+cribSpan.start+"–"+cribSpan.end+" decode to "+crib+".";
    } else hint="Use "+low+" for A and "+high+" for B.";
    return {type:"Baconian", mode, text:displayed.join(" "), hint:hint+" Use the 26-letter table.",
      answer, cribSpan, proof:groups};
  }
  function makeInferencePuzzle() {
    const answer="FOLLOW THE LOW BANK UNTIL YOU REACH THE BRIDGE.";
    const groups=[...letters(answer)].map(toGroup);
    const marks=groups.map(group=>group.replaceAll("A","+").replaceAll("B","−"));
    return {type:"Baconian",mode:"symbols",
      text:Array.from({length:Math.ceil(marks.length/10)},(_,i)=>marks.slice(10*i,10*i+10).join(" ")).join("\n"),
      hint:"Use the 26-letter table. Each mark always carries the same value. Decide which mark means A.",
      answer,proof:"Plus means A. The first group becomes AABAB (F). If minus meant A, that same group would be BBABA, which the 26-letter table leaves unused."};
  }
  return {examples,table,decodeGroup,wordGroup,makePuzzle,makeInferencePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersBaconian;
