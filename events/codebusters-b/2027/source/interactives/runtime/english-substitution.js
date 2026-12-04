/* Original SOSO substitution bank, separate from v1 practice packets. */
"use strict";
const CodebustersEnglishSubstitution=(()=>{
  const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  const fixtures=[
  {
    "family": "aristocrat-timed",
    "answer": "The best part of our first successful run was hearing everyone cheer before the ball reached the cup.",
    "row": "PCHRFOBNQMWYDZKJULTXVIAEGS",
    "key": null
  },
  {
    "family": "aristocrat-timed",
    "answer": "A tiny mistake can send a whole team back to the workbench, but it can also teach them where to look.",
    "row": "TDBMHVWSJNLYQGICOPFZERAUKX",
    "key": null
  },
  {
    "family": "aristocrat",
    "answer": "We thought the cart needed a stronger motor until someone noticed that one wheel rubbed against the frame.",
    "row": "RLYJIKWSEQBTUAFMHGNOZCXVPD",
    "key": null
  },
  {
    "family": "aristocrat",
    "answer": "I measured the two boards again because the shorter one somehow looked longer when we stood it upright.",
    "row": "MNPQSTUVWXYZCARDBOEFGHIJKL",
    "key": "CARDBOARD"
  },
  {
    "family": "aristocrat",
    "answer": "Every group brought a different sketch, and we learned more from the disagreements than from the drawings.",
    "row": "TCRQOXZASNFMLDBGUEYHKJPWVI",
    "key": null
  },
  {
    "family": "aristocrat",
    "answer": "The room went quiet when our teacher asked which part of the experiment could prove our own idea wrong.",
    "row": "MNQRUVWXZHYPOTESIABCDFGJKL",
    "key": "HYPOTHESIS"
  },
  {
    "family": "aristocrat",
    "answer": "Our first map showed the quickest way down the hill, but left out the muddy corner where everyone slowed.",
    "row": "CIJMZDRUGSNYAOVLTPKXBWQHFE",
    "key": null
  },
  {
    "family": "aristocrat",
    "answer": "We saved the failed pieces in a small box so the next team could see exactly where our design had changed.",
    "row": "STGUYMXWARODQENZBKCLVFHPJI",
    "key": null
  },
  {
    "family": "patristocrat",
    "answer": "The first time we tested the bridge, a loose joint made the whole deck twist, even though every beam looked straight from the side.",
    "row": "OPQSTUVWXYZBRIDGEACFHJKLMN",
    "key": "BRIDGE"
  },
  {
    "family": "patristocrat",
    "answer": "Our team kept two notebooks because it was easier to compare the predictions and results when neither one could change the other.",
    "row": "PQRSUVWXYZNOTEBKACDFGHIJLM",
    "key": "NOTEBOOK"
  },
  {
    "family": "aristocrat-timed",
    "answer": "The first time we tried the track, the ball stopped at the same joint on every run until we moved a support.",
    "row": "HMQCWZUELBSJFGXTRIVKANDYOP",
    "key": null
  },
  {
    "family": "aristocrat-timed",
    "answer": "I thought the wire was loose, but the light stayed on when I moved it, so we checked the old switch.",
    "row": "RFPCKWONDGIUTXEVHSYJBMZLQA",
    "key": null
  },
  {
    "family": "aristocrat-timed",
    "answer": "Our first sketch showed the ball turning left, but the path we built sent it right past the mark on the floor.",
    "row": "SCPLMJDQVOWRYTEAXBNZHKFIGU",
    "key": null
  },
  {
    "family": "aristocrat-timed",
    "answer": "The twins could see the trail from the bridge, but they had to cross the field to reach the gate.",
    "row": "FQTEMYSAVUJCHPDLGKIRBXNOZW",
    "key": null
  }
];
  const examples=Object.freeze(fixtures.map(Object.freeze));
  function rows(example) {
    const {row,key,family}=example;
    if (!/^[A-Z]{26}$/.test(row) || new Set(row).size!==26 ||
      [...row].some((c,i)=>c===alphabet[i]))
      throw new Error("Expected a 26-letter bijection with no self-mappings.");
    if (family==="patristocrat" && !key) throw new Error("Use K1 for Patristocrats.");
    if (key) {
      if (!/^[A-Z]+$/.test(key)) throw new Error("Use a letter-only K1 keyword.");
      const base=[...new Set(key+alphabet)].join("");
      if (!(base+base).includes(row)) throw new Error("K1 row must rotate the keyed plaintext alphabet.");
      return {plain:row,cipher:alphabet};
    }
    return {plain:alphabet,cipher:row};
  }
  const letters=text=>text.toUpperCase().replace(/[^A-Z]/g,"");
  const convert=(text,from,to)=>text.toUpperCase().replace(/[A-Z]/g,c=>to[from.indexOf(c)]);
  function makePuzzle(index=0) {
    if (!Number.isInteger(index) || !examples[index]) throw new Error("Unknown substitution exercise.");
    const fixture=examples[index], {plain,cipher}=rows(fixture);
    const encrypted=convert(fixture.answer,plain,cipher);
    const grouped=fixture.family==="patristocrat";
    return {family:fixture.family,type:grouped?"Patristocrat":"Aristocrat",
      text:grouped?letters(encrypted).match(/.{1,5}/g).join(" "):encrypted,
      hint:grouped?"Restore the words after decoding. The groups are not word breaks.":"Decode the English message.",
      answer:fixture.answer,proof:{plain,cipher,kind:fixture.key?"K1":"random",key:fixture.key}};
  }
  return {examples,letters,rows,convert,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersEnglishSubstitution;
