'use strict';
const sites = new Map([
  [4, [26.772, 33.436, 9.197]],
  [5, [28.605, 33.965, 12.503]],
  [14, [30.505, 33.884, 6.512]],
  [34, [39.676, 35.547, 12.072]],
  [66, [23.212, 32.762, 11.891]],
]);
function compareResidue(n) {
  if (!Number.isInteger(n) || n === 4 || !sites.has(n)) throw new RangeError('Choose one of the four comparison residues.');
  const delta = sites.get(n).map((v, i) => v - sites.get(4)[i]);
  return { steps: n - 4, delta, distance: Math.hypot(...delta) };
}
if (typeof module !== 'undefined') module.exports = { compareResidue };
if (typeof document !== 'undefined') {
  const form = document.getElementById('measure');
  const select = document.getElementById('residue');
  const result = document.getElementById('result');
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const { steps, delta, distance } = compareResidue(Number(select.value));
    result.textContent = `Separation: ${steps} sequence ${steps === 1 ? 'step' : 'steps'}. Coordinate changes: (${delta.map((v) => v.toFixed(3)).join(', ')}) Å. Straight-line distance: ${distance.toFixed(2)}\u00a0Å.`;
  });
  form.addEventListener('reset', () => { result.textContent = ''; });
}
