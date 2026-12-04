'use strict';

const liquidComposition = 30;
const solidComposition = 70;
const startingBulk = 45;
const predictionBulk = 54;
const byId = id => document.getElementById(id);
const bulk = byId('bulk');
const prediction = byId('solid-prediction');
const feedback = byId('feedback');

function solidFraction(composition) {
  return (composition - liquidComposition) / (solidComposition - liquidComposition);
}

function showPhaseProportions() {
  const composition = bulk.valueAsNumber;
  const solid = solidFraction(composition);
  const liquid = 1 - solid;
  byId('bulk-label').textContent = `${composition}%`;
  bulk.setAttribute('aria-valuetext', `${composition} percent B`);
  byId('solid-bar').style.width = `${100 * solid}%`;
  byId('liquid-bar').style.width = `${100 * liquid}%`;
  byId('solid-text').textContent = `${(100 * solid).toFixed(1)}% solid`;
  byId('liquid-text').textContent = `${(100 * liquid).toFixed(1)}% liquid`;
  byId('balance').textContent = `${liquid.toFixed(3)} × ${liquidComposition}% + ${solid.toFixed(3)} × ${solidComposition}% = ${composition}% B`;
}

bulk.addEventListener('input', showPhaseProportions);
byId('reset').addEventListener('click', () => {
  bulk.value = String(startingBulk);
  prediction.value = '';
  feedback.textContent = '';
  showPhaseProportions();
});
byId('prediction').addEventListener('submit', event => {
  event.preventDefault();
  const answer = prediction.valueAsNumber;
  const expected = 100 * solidFraction(predictionBulk);
  if (!Number.isFinite(answer) || answer < 0 || answer > 100) {
    feedback.textContent = 'Enter a phase fraction from 0% to 100%.';
  } else if (Math.abs(answer - expected) <= 0.1) {
    feedback.textContent = 'Correct. A sample with 54% B contains 60% solid and 40% liquid on this tie line.';
  } else {
    feedback.textContent = 'Compare the interval from the liquid end to the bulk sample with the full interval between liquid and solid.';
  }
});
showPhaseProportions();
