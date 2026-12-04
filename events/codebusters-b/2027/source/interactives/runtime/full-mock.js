/* Offline student, reference and coach views for full practice packets. */
"use strict";
(()=>{
  const divisionC=document.body.dataset.division==="C";
  const engine=divisionC?CodebustersDivisionCMock:CodebustersFullMock;
  const revision=divisionC?1:8;
  const byId=id=>document.getElementById(id);
  const {alphabet,morse,english,spanish}=CodebustersMockReference;
  const {questionPoints,scorePacket}=engine;
  const makeElement=(tag,text="",className="")=>{
    const el=document.createElement(tag);
    if(text)el.textContent=text;
    if(className)el.className=className;
    return el;
  };
  const title={student:"Student test",resources:"Reference tables",key:"Coach key"};
  const output=byId("document"),buttons=[...document.querySelectorAll("[data-view],#key")];
  const notice="Generated practice forms can share questions. Keep the coach key separate.";
  let packet=null, view="student";
  const errors=new Map();
  let acceptedSeconds=null;
  function setPacket(next) {
    if (packet?.code!==next.code) {
      errors.clear();
      acceptedSeconds=null;
    }
    packet=next;
    byId("tier").value=packet.code.startsWith("s")?"state":"regional";
    byId("code").value=packet.code;
    byId("actions").hidden=false;
    byId("status").textContent=packet.student.length+" questions · "+packet.minutes+" minutes. "+notice;
    draw("student");
  }
  const subst=new Set(["aristocrat-timed","aristocrat","patristocrat","xenocrypt","keyword-aristocrat"]);
  function addGrid(parent,words,fill) {
    const grid=makeElement("div","","grid");
    for(const word of words) {
      const group=makeElement("span","","word");
      for(const char of word) group.append(makeElement("span",char,fill(char)?"slot":"slot punct"));
      grid.append(group);
    }
    parent.append(grid);
  }
  function addStudent() {
    const maximum=packet.student.reduce((total,q)=>total+questionPoints(q),0);
    const team=makeElement("p","Team","team-line");
    team.append(makeElement("span"));
    output.append(
      makeElement("p",packet.minutes+" minutes · "+packet.student.length+" questions · "+maximum+" ordinary points"),
      team,
      makeElement("p","Print the student test single-sided. Split the pages after the start signal and write answers on the question pages. Use the reference tables supplied by your coach. Signal when the timed opener is ready to check.")
    );
    for(const q of packet.student) {
      const el=makeElement("article","","question");
      const h=makeElement("h3",q.n+". "+q.type);
      h.append(makeElement("span",questionPoints(q)+" pts","question-points"));
      if(q.timed||q.special) h.append(makeElement("span",q.timed?"Timed opener":"Special bonus","tag"));
      el.append(h,makeElement("p",q.hint));
      if(subst.has(q.family)) {
        addGrid(el,q.text.split(/\s+/).map(word=>[...word]),c=>/[A-ZÑ]/.test(c));
        if(q.family==="keyword-aristocrat") {
          const keyword=makeElement("p","Keyword","team-line");
          keyword.append(makeElement("span"));
          el.append(keyword);
        }
      }
      else if(q.family==="nihilist-crib") {
        el.append(makeElement("p","Write the residual coordinates, then the letters, below the sums."));
        for(const row of q.text.trim().split("\n")) {
          const sums=makeElement("div","","grid sum-grid");
          for(const number of row.trim().split(/\s+/)) sums.append(makeElement("span",number,"slot"));
          el.append(sums);
        }
        addAnswerSpace(el,2);
      } else {
        el.append(makeElement("div",q.text,"cipher"));
        if(q.code) {
          el.append(makeElement("p","Decode the digits:"));
          addGrid(el,q.code.split(" ").map(word=>[...word]),()=>true);
        }
        else {
          const needsWorking=["complete-columnar","fractionated-morse","checkerboard-crib","porta-crib"];
          addAnswerSpace(el,needsWorking.includes(q.family)?3:2);
        }
      }
      output.append(el);
    }
  }
  function addAnswerSpace(parent,lines) {
    const space=makeElement("div","","answer-space");
    space.setAttribute("aria-hidden","true");
    for(let i=0;i<lines;i++) space.append(makeElement("span"));
    parent.append(space);
  }
  function table(parent,label,headers,rows) {
    const el=makeElement("table","","reference"), head=el.createTHead().insertRow();
    el.createCaption().textContent=label;
    for(const h of headers) {const th=makeElement("th",h);th.scope="col";head.append(th);}
    const body=el.createTBody();
    for(const r of rows){const tr=body.insertRow();for(const c of r)tr.insertCell().textContent=c;}
    if(headers.length>6) {
      const scroll=makeElement("div","","table-scroll");
      scroll.tabIndex=0;
      scroll.setAttribute("role","region");
      scroll.setAttribute("aria-label",label);
      scroll.append(el);
      parent.append(scroll);
    } else parent.append(el);
  }
  function resources() {
    output.append(makeElement("p","Print one set per teammate. These tables are for this practice packet."));
    const letters=[...alphabet], half=letters.slice(13);
    const basic=makeElement("div","","reference-grid");
    const atbash=makeElement("div"), baconian=makeElement("div");
    if (!divisionC) basic.append(atbash);
    basic.append(baconian);
    output.append(basic);
    if (!divisionC) {
      table(atbash,"Atbash",["Letter","Partner","Letter","Partner"],Array.from({length:7},(_,i)=>
        [i,i+7].flatMap(j=>j<13?[letters[j],letters[25-j]]:["",""])));
      atbash.append(makeElement("p","Use each pair in either direction."));
    }
    const historical=packet.student.some(q=>q.table===24);
    const labels=historical?"A B C D E F G H I/J K L M N O P Q R S T U/V W X Y Z".split(" "):letters;
    table(baconian,"Baconian · "+(historical?"24 cells, I/J and U/V merge":"26 letters"),["Letter","Group","Letter","Group"],Array.from({length:13},(_,i)=>[i,i+13].flatMap(j=>labels[j]?[labels[j],j.toString(2).padStart(5,"0").replaceAll("0","A").replaceAll("1","B")]:["",""])));
    table(output,"Porta",["Key pair",...letters.slice(0,13)],Array.from({length:13},(_,i)=>
      [letters.slice(i*2,i*2+2).join(""),...half.slice(i),...half.slice(0,i)]));
    const second=makeElement("section","","reference-second");
    const charts=makeElement("div","","reference-grid");
    const morseTable=makeElement("div"), frequencyTable=makeElement("div");
    charts.append(morseTable,frequencyTable);
    second.append(makeElement("h3","Morse and letter frequencies"),charts);
    output.append(second);
    const symbols=[...alphabet+"0123456789"];
    table(morseTable,"International Morse",["Symbol","Code","Symbol","Code","Symbol","Code"],Array.from({length:12},(_,i)=>[i,i+12,i+24].flatMap(j=>[symbols[j],morse[j]])));
    const freq=(abc,p)=>[...abc].map((x,i)=>[x,p[i]]).sort((a,b)=>Number(b[1])-Number(a[1]));
    const en=freq(alphabet,english),es=freq("ABCDEFGHIJKLMNÑOPQRSTUVWXYZ",spanish);
    table(frequencyTable,"Approximate letter frequencies",["English","Percent","Spanish","Percent"],es.map((pair,i)=>[...(en[i]??["",""]),...pair]));
    const sources=makeElement("p");
    const frequencies=makeElement("a","Frequency values from the 2027 Toebes practice sheet");
    frequencies.href="https://ncc.toebes.com/codebusters/Samples/2027_Div_B_Resource.pdf";
    const morseSource=makeElement("a","International Morse from ITU-R M.1677-1");
    morseSource.href="https://www.itu.int/rec/R-REC-M.1677-1-200910-I/en";
    sources.append(frequencies," · ",morseSource);
    second.append(sources);
  }
  function scorecard() {
    const section=makeElement("section","","scorecard");
    const heading=makeElement("h3","Team scorecard");
    heading.id="scorecard-title";
    section.setAttribute("aria-labelledby",heading.id);
    const timing=makeElement("input");
    timing.type="number"; timing.min="0"; timing.step="any"; timing.id="accepted-seconds";
    timing.value=acceptedSeconds??"";
    const label=makeElement("label","First accepted opener in seconds");
    label.htmlFor=timing.id;
    label.append(timing);
    const table=makeElement("table");
    const columns=table.createTHead().insertRow();
    for (const name of ["Question","Available","Errors","Earned"]) {
      const th=makeElement("th",name);
      th.scope="col";
      columns.append(th);
    }
    const body=table.createTBody();
    const earnedCells=[];
    const total=makeElement("p","","score-total");
    total.setAttribute("role","status");
    const update=()=>{
      const result=scorePacket(packet,errors,acceptedSeconds);
      result.rows.forEach((earned,index)=>{earnedCells[index].textContent=earned??"—";});
      const printableTiming=result.timing.toLocaleString("en-US",{maximumFractionDigits:3});
      const printableTotal=result.total.toLocaleString("en-US",{maximumFractionDigits:3});
      total.textContent="Exam "+result.ordinary+" · Timing "+printableTiming+
        " · Special "+result.special+" ("+result.marked+" full credit) · Total "+printableTotal;
    };
    timing.addEventListener("input",()=>{
      acceptedSeconds=timing.validity.valid && timing.value!==""?timing.valueAsNumber:null;
      update();
    });
    for (const q of packet.student) {
      const row=body.insertRow();
      const name=makeElement("th",q.n+". "+q.type+(q.special?" ★":""));
      name.scope="row";
      row.append(name);
      row.insertCell().textContent=questionPoints(q);
      const count=makeElement("input");
      count.type="number"; count.min="0"; count.step="1";
      count.setAttribute("aria-label","Errors for question "+q.n);
      count.value=errors.get(q.n)??"";
      row.insertCell().append(count);
      earnedCells.push(row.insertCell());
      count.addEventListener("input",()=>{
        if (count.validity.valid && count.value!=="") errors.set(q.n,count.valueAsNumber);
        else errors.delete(q.n);
        update();
      });
    }
    section.append(heading,makeElement("p","Count errors against the key. Enter 0 for a perfect answer. Leave skipped answers and a missing accepted time blank."),label,table,total);
    update();
    output.append(section);
  }
  function coach() {
    const readable=value=>Array.isArray(value)?value.join(" / "):value&&typeof value==="object"?
      Object.entries(value).map(([k,v])=>k+"="+v).join(", "):String(value);
    const proofLabels={carriesFromUnits:"Carries out (right to left)",coachCheck:"Coach check"};
    output.append(makeElement("p","Keep this copy separate from the student test."));
    scorecard();
    for(const q of packet.key) {
      const el=makeElement("article","","question");
      const problem=packet.student[q.n-1];
      const heading=makeElement("h3",q.n+". "+problem.type);
      heading.append(makeElement("span",questionPoints(problem)+" pts","question-points"));
      el.append(heading,makeElement("p",q.answer,"coach-solution"));
      const proof=typeof q.proof==="string"?q.proof:Object.entries(q.proof??{}).filter(([,v])=>v!==null)
        .map(([k,v])=>(proofLabels[k]??k)+": "+readable(v)).join(" · ");
      if(proof)el.append(makeElement("p",proof,"coach-proof"));
      el.append(makeElement("p","Item "+q.itemId,"item-id"));
      output.append(el);
    }
  }
  function draw(next) {
    view=next;
    byId("key-warning").hidden=true;
    const h=makeElement("h2",title[next]);h.id="packet-heading";
    output.replaceChildren(h,makeElement("p",packet.code,"packet-id"));
    ({student:addStudent,resources,key:coach})[next]();
    output.hidden=false;
    byId("print").textContent="Print "+title[next].toLowerCase();
    for(const b of buttons)b.setAttribute("aria-pressed",String((b.dataset.view??"key")===next));
  }
  byId("make").addEventListener("submit",e=>{
    e.preventDefault();
    const seed=Array.from(crypto.getRandomValues(new Uint32Array(2)),x=>x.toString(36)).join("");
    setPacket((byId("tier").value==="state"?engine.makeState:engine.makeRegional)(seed,revision));
  });
  byId("reopen").addEventListener("submit",e=>{
    e.preventDefault();
    try {setPacket(engine.fromCode(byId("code").value.trim().toLowerCase()));}
    catch {byId("status").textContent="That test code was not recognized."+(packet?" Still showing "+packet.code+".":"");}
  });
  for(const b of buttons.filter(b=>b.dataset.view))b.addEventListener("click",()=>draw(b.dataset.view));
  byId("key").addEventListener("click",()=>{
    if(view==="key")return;
    byId("key-warning").hidden=false;
    byId("reveal").focus();
  });
  byId("reveal").addEventListener("click",()=>{draw("key");byId("key").focus();});
  byId("cancel").addEventListener("click",()=>{byId("key-warning").hidden=true;byId("key").focus();});
  byId("print").addEventListener("click",()=>window.print());
})();
