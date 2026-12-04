/* SOSO Fractionated Morse practice; no network or external data. */
"use strict";
const CodebustersFractionatedMorse = (() => {
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  const table = [
    ".-", "-...", "-.-.", "-..", ".", "..-.", "--.", "....", "..", ".---",
    "-.-", ".-..", "--", "-.", "---", ".--.", "--.-", ".-.", "...", "-",
    "..-", "...-", ".--", "-..-", "-.--", "--.."
  ];
  const triplets = Object.freeze([...".-x"].flatMap(a =>
    [...".-x"].flatMap(b => [...".-x"].map(c => a + b + c))
  ).filter(group => group !== "xxx"));
  const example = Object.freeze({
    plaintext:"MEASURE TWICE THEN DRAW THE GRAPH WITH A RULER",
    keyword:"GRAPH",
    crib:"WITH A RULER"
  });

  function canonical(value) {
    const text = value.trim().toUpperCase().replace(/\s+/g, " ");
    if (!/^[A-Z]+(?: [A-Z]+)*$/.test(text)) throw new Error("Use letters and spaces only.");
    return text;
  }

  function keyRow(keyword) {
    const key = canonical(keyword).replace(/ /g, "");
    return [...new Set(key + alphabet)].join("");
  }

  function encode(plaintext, keyword) {
    const answer = canonical(plaintext);
    const key = keyRow(keyword);
    let stream = "";
    const starts = [];
    const ends = [];
    for (const letter of answer) {
      starts.push(stream.length);
      if (letter === " ") {
        // A preceding letter already emitted one x; add the second.
        stream += "x";
      } else {
        stream += table[alphabet.indexOf(letter)];
      }
      ends.push(stream.length);
      if (letter !== " ") stream += "x";
    }
    stream = stream.slice(0,-1); // End on the last letter, then pad only as needed.
    const pad = (3 - stream.length % 3) % 3;
    const groups = (stream + "x".repeat(pad)).match(/.{3}/g);
    const ciphertext = groups.map(group => key[triplets.indexOf(group)]).join("");
    return {answer, key, starts, ends, groups, ciphertext};
  }

  function locateCrib(encoded, clue, start) {
    const crib = canonical(clue);
    if (crib.replace(/ /g,"").length < 4) throw new Error("Use at least four plaintext letters.");
    if (start === undefined) {
      start = encoded.answer.indexOf(crib);
      if (start >= 0 && encoded.answer.indexOf(crib, start + 1) >= 0)
        throw new Error("Specify the position of a repeated crib.");
    }
    if (!Number.isInteger(start) || start < 0 || !encoded.answer.startsWith(crib, start))
      throw new Error("The crib does not match that location.");
    const firstSymbol = encoded.starts[start];
    const endSymbol = encoded.ends[start + crib.length - 1];
    const mappings = {};
    const positions = [];
    for (let i = Math.ceil(firstSymbol / 3); i < Math.floor(endSymbol / 3); i++) {
      positions.push(i + 1);
      mappings[encoded.ciphertext[i]] = encoded.groups[i];
    }
    return {
      crib,
      ciphertextPosition:Math.floor(firstSymbol / 3) + 1,
      symbolInTriplet:firstSymbol % 3 + 1,
      completePositions:positions,
      mappings
    };
  }

  function decode(ciphertext, keyword) {
    const key = keyRow(keyword);
    const text = ciphertext.replace(/\s+/g,"").toUpperCase();
    if (!/^[A-Z]+$/.test(text)) throw new Error("Use cipher letters and spaces only.");
    const stream = [...text].map(letter => triplets[key.indexOf(letter)]).join("").replace(/x{1,2}$/,"");
    return stream.split("xx").map(word => word.split("x").map(bits => {
      const idx = table.indexOf(bits);
      if (idx < 0) throw new Error("The key does not produce valid letter Morse.");
      return alphabet[idx];
    }).join("")).join(" ");
  }

  function makePuzzle({plaintext = example.plaintext, keyword = example.keyword,
      crib = example.crib, start} = {}) {
    const encoded = encode(plaintext, keyword);
    const clue = locateCrib(encoded, crib, start);
    const startHint = "starts at symbol " + clue.symbolInTriplet +
      " of cipher letter " + clue.ciphertextPosition;
    return {
      type:"Fractionated Morse",
      text:encoded.ciphertext,
      answer:encoded.answer,
      hint:'Decode the message. The crib "' + clue.crib + '" ' + startHint + ".",
      proof:"Cipher row: " + encoded.key,
      clue
    };
  }

  return {triplets, example, encode, decode, locateCrib, makePuzzle};
})();
if (typeof module !== "undefined") module.exports = CodebustersFractionatedMorse;
