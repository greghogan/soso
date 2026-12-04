/* Shared numeric and symbol data for the practice packet and browser. */
"use strict";
const CodebustersMockReference=(()=>{
const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const morse=".- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --.. ----- .---- ..--- ...-- ....- ..... -.... --... ---.. ----.".split(" ");
const english="8.04 1.54 3.06 3.99 12.51 2.30 1.96 5.49 7.26 .15 .67 4.14 2.53 7.09 7.60 2.00 .11 6.12 6.54 9.25 2.71 .99 1.92 .19 1.73 .09".split(" ");
const spanish="12.16 1.49 3.87 4.67 14.08 .69 1.00 1.18 5.98 .52 .11 5.24 3.08 6.83 .17 9.20 2.89 1.11 6.41 7.20 4.60 4.69 1.05 .04 .14 1.09 .47".split(" ");
return {alphabet,morse,english,spanish};
})();
if (typeof module!=="undefined") module.exports=CodebustersMockReference;
