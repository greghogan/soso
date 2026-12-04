/* SOSO Nihilist Substitution practice; no network or external data. */
"use strict";
const CodebustersNihilist = (() => {
  const alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ";
  const example = Object.freeze({
    plaintext:"WE ZIP PAST THE WAX SEAL AND CHECK THE MAP TWICE",
    squareKey:"CLOUD", additiveKey:"ZEST", crib:"CHECK THE", cribPosition:23
  });

  function letters(value) {
    const result = value.toUpperCase().replace(/\s+/g, "").replace(/J/g,"I");
    if (!/^[A-Z]+$/.test(result)) throw new Error("Use letters and spaces only.");
    return result;
  }

  function square(key) {
    const flat = [...new Set(letters(key) + alphabet)].join("");
    const rows = flat.match(/.{5}/g);
    const coordinate = letter => {
      const index = flat.indexOf(letter);
      if (letter.length !== 1 || index === -1) throw new Error("Invalid square letter.");
      return 11 + Math.floor(index / 5)*10 + index % 5;
    };
    function at(value) {
      const row = Math.floor(value / 10);
      const col = value % 10;
      if (!Number.isInteger(value) || row < 1 || row > 5 || col < 1 || col > 5)
        throw new Error("Difference is not a square coordinate.");
      return rows[row-1][col-1];
    }
    return {rows,coordinate,at};
  }

  function encode(message, squareKey, additiveKey) {
    const grid = square(squareKey);
    const terms = [...letters(additiveKey)].map(grid.coordinate);
    return [...letters(message)].map((letter,i) => grid.coordinate(letter)+terms[i%terms.length]);
  }

  function fullSums(tokens) {
    if (!tokens.length || tokens.some(n => !Number.isInteger(n) || n < 22 || n > 110))
      throw new Error("Supply full-sum tokens between 22 and 110.");
    return tokens;
  }

  function decode(tokens, squareKey, additiveKey) {
    const grid = square(squareKey);
    const terms = [...letters(additiveKey)].map(grid.coordinate);
    return fullSums(tokens).map((token,i)=>grid.at(token-terms[i%terms.length])).join("");
  }

  function recoverAdditiveKey(tokens, squareKey, keyLength, crib, position) {
    fullSums(tokens);
    const plain = letters(crib);
    if (!Number.isInteger(keyLength) || keyLength < 1 || plain.length < 2 * keyLength)
      throw new Error("Use a crib at least twice the key length.");
    if (!Number.isInteger(position) || position < 1 || position - 1 + plain.length > tokens.length)
      throw new Error("The located crib must fit within the cipher.");
    const grid = square(squareKey);
    const recovered = Array(keyLength).fill(null);
    [...plain].forEach((letter,i) => {
      const index = position - 1 + i;
      const slot = index % keyLength;
      const candidate = grid.at(tokens[index]-grid.coordinate(letter));
      if (recovered[slot] !== null && recovered[slot] !== candidate)
        throw new Error("The crib produces conflicting key letters.");
      recovered[slot] = candidate;
    });
    return recovered.join("");
  }

  function makePuzzle({scaffold=false}={}) {
    const {plaintext,squareKey,additiveKey,crib,cribPosition} = example;
    const tokens = encode(plaintext,squareKey,additiveKey);
    const rows = square(squareKey).rows;
    return {
      type:scaffold?"Nihilist crib scaffold":"Nihilist with both keys",
      text:tokens.join(" "),
      tokens,
      answer:plaintext,
      // I and J are equivalent in this cipher; the UI must use the family normalizer.
      hint:scaffold ? "Square rows: " + rows.join(" / ") + ". Key length: 4. Crib " + crib +
        " begins at token 23 (count from 1)." :
        "Build the I/J Polybius square with CLOUD. Repeat ZEST as the additive key.",
      proof:"Square key CLOUD · Additive key ZEST"
    };
  }

  return {letters,square,encode,decode,recoverAdditiveKey,makePuzzle};
})();
if (typeof module !== "undefined") module.exports = CodebustersNihilist;
