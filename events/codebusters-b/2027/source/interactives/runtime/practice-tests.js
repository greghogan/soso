/* Original SOSO Codebusters B practice. No network, storage, or external inputs beyond the seed. */
"use strict";
const CodebustersPractice = (() => {
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  const merged = "ABCDEFGHIKLMNOPQRSTUVWXYZ";
  const phrases = [
    ["When you turn the stone over, the smaller creatures usually move before the larger ones.", "Look under a rock"],
    ["The tide left a curve of shells on the beach, but the wind drew a different line in the sand.", "Along the shore"],
    ["A cloud can cover the moon without changing how much of the moon is lit by the sun.", "Light in the sky"],
    ["The short path through the meadow was wet, so we took the long path beside the creek.", "A choice on a walk"],
    ["We found the tracks near the bridge, where the mud had held the shape of each little foot.", "Evidence left behind"],
    ["Two jars sat in the same light, but the jar with the dark label felt warmer to the touch.", "An observation in sunlight"],
    ["The last seed to sprout grew the tallest stem, which surprised everyone who had kept a record.", "An unexpected result"],
    ["The kite tugged at the string as the wind rose and then dipped as the wind fell again.", "A windy afternoon"],
    ["Below the blue paint we found another color, and below that there was nothing but wood.", "Layers uncovered"],
    ["We drew the route twice because the first map showed the steps but not the steep hill.", "Two ways to describe a route"],
    ["At the edge of the pond the tracks were clear, but deeper water had erased them altogether.", "A track that ends"],
    ["The glass looked empty until we turned it toward the window and saw a thin film of water.", "Looking from a different angle"]
  ];
  const sums = [
    {text:"CA + CA = ATT",digits:"162",answer:"ACT",proof:"61 + 61 = 122; the digit 1 is A, 6 is C and 2 is T."},
    {text:"TT + TA = RRR",digits:"165",answer:"RAT",proof:"55 + 56 = 111; the digit 1 is R, 6 is A and 5 is T."},
    {text:"NN + OT = NTN",digits:"190",answer:"NOT",proof:"11 + 90 = 101; the digit 1 is N, 9 is O and 0 is T."}
  ];
  function rng(seed) {
    let h=2166136261;
    for(const c of seed) h=Math.imul(h^c.codePointAt(0),16777619);
    return n => {
      h=(Math.imul(h,1664525)+1013904223)>>>0;
      return Math.floor(h/4294967296*n);
    };
  }
  function shuffle(list, rand) {
    const a=[...list];
    for(let i=a.length-1;i>0;i--) {const j=rand(i+1); [a[i],a[j]]=[a[j],a[i]];}
    return a;
  }
  const map = (text,key) => text.toUpperCase().replace(/[A-Z]/g, c=>key[alphabet.indexOf(c)]);
  function derangement(rand) {
    for(let tries=0;tries<128;tries++) {
      const key=shuffle(alphabet,rand).join("");
      if([...key].every((c,i)=>c!==alphabet[i])) return key;
    }
    return alphabet.slice(13)+alphabet.slice(0,13);
  }
  function makePacket(seed, mode="mixed") {
    if(!/^[A-Za-z0-9-]{1,32}$/.test(seed)) throw new Error("Use 1–32 letters, digits or hyphens for the packet code.");
    if(!["mixed","timed","caesar","atbash","homophonic","cryptarithm"].includes(mode)) {
      const full=typeof module!=="undefined" && module.exports?require("./regional-mock.js"):CodebustersFullMock;
      return [full.makeDrill(seed,mode)];
    }
    const rand=rng("v1/"+seed);
    const chosen=shuffle(phrases,rand);
    const sub=derangement(rand);
    const p=(type,text,answer,hint,proof) => ({type,text,answer:answer.toUpperCase(),hint,proof});
    const first=p("Timed Aristocrat",map(chosen[0][0],sub),chosen[0][0],chosen[0][1],"Plain: "+alphabet+" · Cipher: "+sub);
    if(mode==="timed") return [first];
    const shift=1+rand(25);
    const cryptarithm=sums[rand(sums.length)];
    const key=alphabet.slice(shift)+alphabet.slice(0,shift);
    const raw=chosen[3][0].toUpperCase().replace(/J/g,"I");
    const norm=raw.replace(/[^A-Z]/g,"");
    const rowKeys=shuffle(merged,rand).slice(0,4);
    const numbers=[...norm].map((c,i)=>{
      const row=i<4?i:rand(4);
      return String((row*25+(merged.indexOf(c)-merged.indexOf(rowKeys[row])+25)%25+1)%100).padStart(2,"0");
    });
    const packet=[first,
      p("Caesar",map(chosen[1][0],key),chosen[1][0],"To encode, A became "+key[0]+".","Move each encrypted letter back "+shift+" positions."),
      p("Atbash",map(chosen[2][0],[...alphabet].reverse().join("")),chosen[2][0],"","Read the alphabet backward: A ↔ Z, B ↔ Y, and so on."),
      p("Homophonic",numbers.join(" "),raw,"The first four number pairs decode to "+norm.slice(0,4)+". I and J share one spot; use I on the worksheet.","The row key is "+rowKeys.join("")+". The rows begin with 01, 26, 51 and 76; 00 ends row four."),
      p("Cryptarithm",cryptarithm.text,cryptarithm.answer,"Decode the digits "+cryptarithm.digits+".",cryptarithm.proof)
    ];
    return mode==="mixed"?packet:[packet[["timed","caesar","atbash","homophonic","cryptarithm"].indexOf(mode)]];
  }
  const letters = s => s.toUpperCase().replace(/[^A-Z]/g,"");
  function checkOpener(input,expected,seconds) {
    const guess=letters(input), key=letters(expected);
    const comparable=guess.length===key.length;
    const errors=comparable ? [...guess].filter((c,i)=>c!==key[i]).length : null;
    const accepted=comparable && errors<=2;
    return {accepted,errors,seconds,bonus:accepted?Math.max(0,2*(600-seconds)):0};
  }
  return {makePacket,checkOpener,alphabet,merged};
})();
if(typeof module!=="undefined") module.exports=CodebustersPractice;
if(typeof document!=="undefined") {
  const $=id=>document.getElementById(id);
  const out=$("questions"), status=$("status"), timer=$("timer");
  let packet=null, keyMode=false, started=null, interval=null, completed=false;
  let code="", mode="mixed";
  const pad=n=>String(n).padStart(2,"0");
  function proofText(value) {
    if (Array.isArray(value)) return value.map(proofText).join(" / ");
    if (value && typeof value==="object") return Object.entries(value)
      .filter(([,entry])=>entry!==null)
      .map(([key,entry])=>key.replace(/([a-z])([A-Z])/g,"$1 $2")+": "+proofText(entry)).join(" · ");
    return String(value??"");
  }
  function updateTimer() {
    if(started===null)return;
    const s=Math.floor((performance.now()-started)/1000);
    timer.textContent=Math.floor(s/60)+":"+pad(s%60);
  }
  function resetClock() {
    started=null; clearInterval(interval); timer.textContent="0:00";
  }
  function render() {
    out.replaceChildren();
    $("output").classList.toggle("key-view",keyMode);
    $("view-title").textContent=keyMode?"Answer key":"Practice test";
    $("packet-id").textContent="Code "+code+" · "+((mode==="mixed")?"Mixed mini-test":packet[0].type);
    for(const [i,q] of packet.entries()) {
      const card=document.createElement("section"); card.className="question";
      const body=(tag,value,cls)=>{const el=document.createElement(tag);el.textContent=value;if(cls)el.className=cls;card.append(el);};
      body("h3",(i+1)+". "+q.type);
      if(keyMode) {body("p",q.answer,"solution");body("p",proofText(q.proof));}
      else {
        if(mode!=="timed"||started!==null||completed) {
          const sum=q.type==="Cryptarithm"&&q.text.match(/^([A-Z]+) \+ ([A-Z]+) = ([A-Z]+)$/);
          if(!sum&&q.hint)body("p",q.hint,"hint");
          const columnText=sum?(() => {
            const [,left,right,total]=sum, width=Math.max(left.length,right.length,total.length)+2;
            return [left.padStart(width),"+ "+right.padStart(width-2),"─".repeat(width),total.padStart(width)].join("\n");
          })():q.text;
          body("p",columnText,"cipher");
          if(sum) {
            const digits=q.hint.match(/^Decode the digits ([0-9]+)\.$/);
            if(digits) {
              body("p","Decode the digits:","hint");
              body("p",[...digits[1]].join(" "),"cipher");
            } else if(q.hint)body("p",q.hint,"hint");
          }
          body("p","Answer:","work");
        }
        else body("p","Press Start to reveal the puzzle.");
      }
      out.append(card);
    }
    $("start").hidden=keyMode||mode!=="timed"||started!==null||completed;
    $("timer-tools").hidden=keyMode||mode!=="timed"||(started===null&&!completed);
    $("paper-note").hidden=keyMode||mode!=="mixed";
    $("print").textContent=keyMode?"Print answer key":"Print test";
    $("print").disabled=mode==="timed"&&!keyMode&&started===null&&!completed;
    $("toggle-key").textContent=keyMode?"Show test":"Show answer key";
  }
  function prepare() {
    const input=$("seed");
    if(!input.value.trim()) input.value=Date.now().toString(36)+"-"+Math.floor(Math.random()*0xffffff).toString(36);
    const nextCode=input.value.trim(), nextMode=$("mode").value;
    try {packet=CodebustersPractice.makePacket(nextCode,nextMode);}
    catch(err){status.textContent=err.message;return;}
    code=nextCode; mode=nextMode; keyMode=false; completed=false; resetClock(); $("answer").value=""; $("answer-form").hidden=false;
    $("output").hidden=false;status.textContent="Packet ready.";render();
  }
  $("config").addEventListener("submit",e=>{e.preventDefault();prepare();});
  $("new-code").addEventListener("click",()=>{$("seed").value="";prepare();});
  $("toggle-key").addEventListener("click",()=>{
    if(!keyMode&&started!==null){resetClock(); $("answer").value="";}
    keyMode=!keyMode; status.textContent=keyMode?"Showing answer key.":"Showing practice test.";render();
  });
  $("print").addEventListener("click",()=>window.print());
  $("start").addEventListener("click",()=>{
    started=performance.now(); interval=setInterval(updateTimer,250);
    status.textContent="Clock started.";render();$("answer").focus();
  });
  $("answer-form").addEventListener("submit",e=>{
    e.preventDefault();
    if(started===null)return;
    const sec=Math.floor((performance.now()-started)/1000);
    const r=CodebustersPractice.checkOpener($("answer").value,packet[0].answer,sec);
    if(!r.accepted){
      status.textContent=r.errors===null?"Check the number of letters. Spaces and punctuation do not count.":"Not yet. The clock is still running.";
      return;
    }
    updateTimer();clearInterval(interval);started=null;
    completed=true;$("answer-form").hidden=true;
    status.textContent="Accepted at "+sec+" seconds with "+r.errors+" letter errors. Practice time bonus: "+r.bonus+".";
  });
  prepare();
}
