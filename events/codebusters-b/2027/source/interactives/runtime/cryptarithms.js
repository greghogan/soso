/* Codebusters B base-ten addition fixtures and offline author-side uniqueness check. */
"use strict";
const CodebustersCryptarithms=(()=>{
  const examples=Object.freeze([
    Object.freeze({left:"VOLT",right:"VOLT",sum:"METER",answer:"MOVE",code:"1975"}),
    Object.freeze({left:"RAIL",right:"BALL",sum:"RELAY",answer:"EARLY",code:"03174"}),
    Object.freeze({left:"WATT",right:"MICA",sum:"METER",answer:"EMIT",code:"0136"}),
    Object.freeze({left:"AMPS",right:"STAR",sum:"SHEET",answer:"SET THE RAMP",code:"174 407 3928"}),
    Object.freeze({left:"MESH",right:"SEAL",sum:"PLATE",answer:"TEST THE LAMPS",code:"4364 483 57916"})
  ]);
  function solve(left,right,sum) {
    const words=[left,right,sum].map(word=>word.toUpperCase());
    if (words.some(word=>!(/^[A-Z]{1,12}$/).test(word))) throw new Error("Each term needs 1–12 letters.");
    if (new Set(words.join("")).size>10) return [];
    const leaders=new Set(words.filter(word=>word.length>1).map(word=>word[0]));
    const reversed=words.map(word=>[...word].reverse());
    const width=Math.max(...words.map(word=>word.length));
    const assigned={}, output=[];
    let used=0;
    function withDigit(letter,visit) {
      if (!letter) return visit(0);
      if (assigned[letter]!==undefined) return visit(assigned[letter]);
      for (let n=0;n<10;n++) {
        if ((n===0 && leaders.has(letter)) || (used & (1<<n))) continue;
        assigned[letter]=n; used |= 1<<n;
        visit(n);
        delete assigned[letter]; used ^= 1<<n;
      }
    }
    function column(i,carry) {
      if (i===width) {
        if (!carry) output.push({...assigned});
        return;
      }
      const [a,b,c]=reversed.map(word=>word[i]);
      withDigit(a,x=>withDigit(b,y=>{
        const total=x+y+carry, digit=total%10, carryOut=Math.floor(total/10);
        if (!c) {
          if (!digit) column(i+1,carryOut);
          return;
        }
        if (assigned[c]!==undefined) {
          if (assigned[c]===digit) column(i+1,carryOut);
          return;
        }
        if ((digit===0 && leaders.has(c)) || (used & (1<<digit))) return;
        assigned[c]=digit; used |= 1<<digit;
        column(i+1,carryOut);
        delete assigned[c]; used ^= 1<<digit;
      }));
    }
    column(0,0);
    return output;
  }
  function makePuzzle(i=0) {
    if (!Number.isInteger(i) || !examples[i]) throw new Error("Unknown cryptarithm.");
    const {left,right,sum,answer,code}=examples[i], maps=solve(left,right,sum);
    if (maps.length!==1) throw new Error("Expected exactly one valid digit mapping.");
    const map=maps[0];
    const value=word=>[...word].map(letter=>{
      if (letter===" ") return letter;
      if (map[letter]===undefined) throw new Error("Letter is missing from the equation.");
      return map[letter];
    }).join("");
    if (value(answer)!==code) throw new Error("Code does not match the unique solution.");
    let width=Math.max(left.length,right.length,sum.length)+2;
    const text=left.padStart(width)+"\n+ "+right.padStart(width-2)+"\n"+"─".repeat(width)+"\n"+sum.padStart(width);
    const proof={arithmetic:value(left)+" + "+value(right)+" = "+value(sum), digitMap:map};
    if (code.includes(" ")) {
      const digits=word=>[...value(word)].reverse().map(Number);
      const a=digits(left), b=digits(right), carries=[];
      let carry=0;
      for (let j=0;j<Math.max(a.length,b.length);j++) {
        carry=Math.floor(((a[j]??0)+(b[j]??0)+carry)/10);
        carries.push(carry);
      }
      proof.carriesFromUnits=carries;
      proof.coachCheck="Check the equation first. If it is correct, compare each answer group against the digit map.";
    }
    return {type:"Cryptarithm",text,code,answer,
      hint:code.includes(" ")?
        "Solve the addition using a different digit for each letter. No term starts with zero. Then use your mapping to decode the phrase below.":
        "Each letter stands for a different digit. Equation terms cannot begin with zero; the separate code can.",
      proof};
  }
  function score(pointValue,errors) {
    if (!Number.isSafeInteger(pointValue) || pointValue<0 || !Number.isSafeInteger(errors) || errors<0)
      throw new Error("Use nonnegative whole numbers.");
    return Math.max(0,pointValue-100*errors);
  }
  return {examples,solve,makePuzzle,score};
})();
if (typeof module!=="undefined") module.exports=CodebustersCryptarithms;
