/* Original Division C practice fixtures for pencil-and-paper ciphers. */
"use strict";
const CodebustersDivisionCCiphers=(()=>{
  const columnar=typeof module==="undefined"?CodebustersCompleteColumnar:require("./complete-columnar.js");
  const homophonic=typeof module==="undefined"?CodebustersHomophonicMock:require("./homophonic-mock.js");
  const xenocrypt=typeof module==="undefined"?CodebustersXenocrypt:require("./xenocrypt.js");
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  const homophonicAlphabet=alphabet.replace("J","");
  const letters=text=>text.toUpperCase().replace(/[^A-Z]/g,"");
  const rotate=(row,shift)=>row.slice(shift)+row.slice(0,shift);
  const keyed=(symbols,key)=>[...new Set(letters(key)+symbols)].join("");

  function alphabetPair(type,key,shift,symbols=alphabet) {
    const mixed=keyed(symbols,key);
    const plain=type==="K2"?symbols:mixed;
    const cipher=rotate(type==="K1"?symbols:mixed,shift);
    if ([...plain].some((char,i)=>char===cipher[i])) throw new Error("Fixed point in authored substitution.");
    return {plain,cipher};
  }
  const translate=(text,from,to)=>[...text].map(char=>from.includes(char)?to[from.indexOf(char)]:char).join("");
  const keywordExamples=[
    {type:"K1",key:"WREN",shift:12,answer:"QUICK WAVES SIZZLE BY THE JETTY AS FOG MIXES WITH DEEP BLUE LIGHT."},
    {type:"K2",key:"VIOLET",shift:9,answer:"SIX BRAVE QUAIL JUMP PAST THE WAX FIGURE AND PECK AT THE LAZY DOG."},
    {type:"K3",key:"FLINT",shift:1,answer:"WAX JARS HOLD FIVE QUIET BEES WHILE THE KEEPER EXAMINES THE BUZZING FRAME."},
    {type:"K3",key:"MOTH",shift:3,answer:"A WIZARD PACKS FIVE QUICK BOXES WHILE JUNE MEASURES THE GLOW OF EACH RUBY."}
  ];
  function makeKeyword(index) {
    const {type,key,shift,answer}=keywordExamples[index];
    const {plain,cipher}=alphabetPair(type,key,shift);
    const text=translate(answer,plain,cipher);
    const missing=[...alphabet].filter(char=>!answer.includes(char));
    const extra=missing.length?" Extra plain→cipher pairs: "+missing.map(char=>char+"→"+cipher[plain.indexOf(char)]).join(", ")+".":"";
    const fixtureHint=type==="K3"?
      "The rotation is "+shift+" places left in the ciphertext row. The deduplicated keyword has "+key.length+" letters.":
      "The deduplicated keyword has "+key.length+" letters.";
    const finish=type==="K3"?
      "Follow each plain→cipher link, moving "+shift+" positions in the recovered alphabet. Read the rotation with its alphabetized tail at the end.":
      "Align the keyed row with the ordinary row and find the rotation whose end is in alphabetical order.";
    return {type:type+" Aristocrat · keyword",text,answer:key,plain,cipher,shift,decoded:answer,
      hint:"Decode this "+type+" Aristocrat, then submit the keyword. "+fixtureHint+extra,
      proof:{decoded:answer,plain,cipher,method:finish}};
  }
  const patristocratExamples=[
    "THE RED MARKER RUBBED AWAY SO WE TIED A BRIGHT RIBBON TO THE HANDLE.",
    "THE FROG HID BELOW THE LEDGE UNTIL THE FOOTSTEPS FADED ACROSS THE BRIDGE."
  ];
  function makePatristocrat(example) {
    const {plain,cipher}=makeKeyword(example);
    const answer=patristocratExamples[example];
    return {type:keywordExamples[example].type+" Patristocrat",
      text:translate(letters(answer),plain,cipher).match(/.{1,5}/g).join(" "),
      hint:"Restore word boundaries after decoding the substitution.",answer,proof:{plain,cipher}};
  }
  const spanishExamples=[
    "El equipo guardó el cuaderno y dejó una señal junto a la puerta para orientar a los demás.",
    "La niña alejó la lámpara de la maqueta y comparó el tamaño de las dos sombras.",
    "Después del ensayo medimos la huella más pequeña y anotamos su distancia en centímetros."
  ];
  function makeSpanish(example,type="K1") {
    const decoded=spanishExamples[example];
    const key=type==="K2"?"GARDEN":"LANTERN";
    let shift;
    for (let s=1;s<xenocrypt.alphabet.length;s++) {
      try { alphabetPair(type,key,s,xenocrypt.alphabet); shift=s; break; }
      catch (error) { if (error.message!=="Fixed point in authored substitution.") throw error; }
    }
    const {plain,cipher}=alphabetPair(type,key,shift,xenocrypt.alphabet);
    return {type:"Spanish Xenocrypt · "+type,text:translate(xenocrypt.normalize(decoded),plain,cipher),answer:decoded,
      hint:"Decode the Spanish sentence. Keep N and Ñ distinct. Vowel accents can be restored afterward.",
      proof:{plain,cipher,keyword:key},plain,cipher};
  }

  const columnarExamples=[
    {answer:"BRING THE RULER TO THE BENCH. WE CAN MARK BOTH ENDS BEFORE WE DRILL THE FIRST SMALL HOLE",
      key:"MICROPLATE",crib:"BRING TH"},
    {answer:"CAREFULLY TRACE THE EDGE BEFORE YOU LIFT THE ALUMINIUM FRAME AND THEN MARK WHERE THE PAPER BEGINS TO SLIDE",
      key:"COUNTERPLAY",crib:"CAREFULL"}
  ];
  function makeWideColumnar(index) {
    const {answer,key,crib}=columnarExamples[index];
    const width=key.length;
    const cipher=columnar.encrypt(answer,key);
    const height=cipher.length/width;
    return {type:"Complete Columnar cryptanalysis",text:cipher.match(/.{1,5}/g).join(" "),answer,crib,width,
      hint:"Use a complete rectangle with at most 11 columns. Locate the unmarked crib "+crib+".",
      proof:{width,height,transmittedOrder:columnar.keyOrder(key).map(i=>i+1),crib}};
  }

  const homophonicExamples=[
    {keyword:"LENS",answer:"TURN THE SMALL WHEEL UNTIL THE MARKS LINE UP BESIDE THE RED STRIP."},
    {keyword:"WAVE",answer:"MOVE THE CART SLOWLY AND RECORD THE DISTANCE WHEN IT PASSES THE TAPE."},
    {keyword:"SILT",answer:"SEND THE NOTES BEFORE THE RAIN WASHES THE MARKS AWAY FROM THE PATH."},
    {keyword:"CAMP",answer:"TEST THE TENT POLE BEFORE THE WIND BLOWS THE LOOSE CLOTH OFF THE FRAME."}
  ];
  function makeHomophonic(index,supplied=false) {
    const {keyword,answer}=homophonicExamples[index];
    let i=0;
    const tokens=[];
    const text=answer.match(/[A-Z]+/g).map(word=>[...word].map(char=>{
      const row=(i<4?[0,2,0,2][i]:(i+Math.floor(i/4))%4);
      i++;
      const offset=(homophonicAlphabet.indexOf(char)+25-homophonicAlphabet.indexOf(keyword[row]))%25;
      const pair=String((25*row+1+offset)%100).padStart(2,"0");
      tokens.push(pair);
      return pair;
    }).join(" ")).join(" | ");
    if (homophonic.decode(tokens,keyword)!==homophonic.plain(answer))
      throw new Error("Incorrect Homophonic fixture.");
    const crib=answer.split(" ")[0];
    const suppliedLetters=[keyword[0],keyword[2]].sort().join(" and ");
    const openingBands=tokens.slice(0,4).map(token=>homophonic.tokenInfo(token).r+1);
    const hint=supplied?
      "Two of the four key letters are "+suppliedLetters+". Their bands are unspecified.":
      "The first four pairs decode to "+crib+".";
    return {type:"Homophonic "+(supplied?"given key letters":"cryptanalysis"),text,answer,
      hint:hint+" Bars indicate word breaks.",tokens,keyword,openingBands,crib,
      proof:{keyword,openingBands,firstWord:crib}};
  }
  return {alphabetPair,translate,makeKeyword,makePatristocrat,makeSpanish,makeWideColumnar,makeHomophonic};
})();
if (typeof module!=="undefined") module.exports=CodebustersDivisionCCiphers;
