/* SOSO educational Spanish Xenocrypt puzzles; no network or external data. */
"use strict";
const CodebustersXenocrypt = (() => {
  const alphabet = "ABCDEFGHIJKLMNÑOPQRSTUVWXYZ";
  const examples = Object.freeze([
    "Mañana, Inés medirá la sombra de un árbol y anotará cómo cambia su longitud.",
    "Después de la lluvia, el niño dibujó un mapa para recordar dónde habían quedado los charcos.",
    "Al caer la tarde, señalamos las huellas más pequeñas y comparamos su distancia hasta el río.",
    "En otoño, el equipo pesó las piedras del jardín y anotó los resultados en una hoja.",
    "La niña oyó un ruido extraño junto a la ventana, pero solo era una rama movida por el viento."
  ]);
  // NFC composes N + tilde before accented vowels are folded; Ñ is not a vowel.
  function normalize(value) {
    return value.normalize("NFC").toUpperCase()
      .replace(/[ÁÉÍÓÚÜ]/g, letter => ({Á:"A",É:"E",Í:"I",Ó:"O",Ú:"U",Ü:"U"})[letter]);
  }
  const scoringLetters = value => normalize(value).replace(/[^A-ZÑ]/g, "");
  const rotate = (row, off) => row.slice(off) + row.slice(0, off);
  function plaintextRow(keyword) {
    if (!/^[A-Z]+$/i.test(keyword)) throw new Error("Use an English-letter keyword.");
    return [...new Set(keyword.toUpperCase() + alphabet)].join("");
  }
  function validRows(plain, cipher) {
    const sorted = [...alphabet].sort().join("");
    return [plain,cipher].every(row=>[...row].sort().join("")===sorted) &&
      [...plain].every((letter,index)=>letter!==cipher[index]);
  }
  function offsets(keyword) {
    const plain=plaintextRow(keyword);
    return [...alphabet].map((_,i)=>i).filter(i=>validRows(plain,rotate(alphabet,i)));
  }
  function makePuzzle({example=0, keyword="CLOUD", offset}={}) {
    if (!Number.isInteger(example) || example < 0 || example >= examples.length) throw new Error("Unknown sentence.");
    if (offset!==undefined && (!Number.isInteger(offset)||offset<0||offset>=alphabet.length)) {
      throw new Error("Offset is outside the Spanish alphabet.");
    }
    const plain=plaintextRow(keyword);
    const cipher=rotate(alphabet,offset??offsets(keyword)[0]);
    if (!validRows(plain,cipher)) throw new Error("This mapping has a letter that encrypts to itself.");
    const answer=examples[example];
    const text=normalize(answer).replace(/[A-ZÑ]/g, letter=>cipher[plain.indexOf(letter)]);
    return {
      type:"Spanish Xenocrypt",
      text,
      answer,
      hint:"Decode the Spanish sentence. N and Ñ are distinct; you may leave vowel accents off.",
      proof:"Plain: "+plain+" · Cipher: "+cipher,
      plain,
      cipher
    };
  }
  return {alphabet,examples,normalize,scoringLetters,plaintextRow,validRows,offsets,makePuzzle};
})();
if (typeof module!=="undefined") module.exports=CodebustersXenocrypt;
