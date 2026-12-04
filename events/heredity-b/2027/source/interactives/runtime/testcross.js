'use strict';

const form = document.getElementById('cross');
const recombination = form.elements.namedItem('recombination');
const phase = form.elements.namedItem('phase');
const value = document.getElementById('recombination-value');
const summary = document.getElementById('summary');
const outcomes = document.querySelectorAll('[data-gamete]');

function display() {
    const percent = recombination.valueAsNumber;
    const parents = phase.value === 'coupled' ? ['AB', 'ab'] : ['Ab', 'aB'];
    value.textContent = percent + '%';
    for (const row of outcomes) {
        const parental = parents.includes(row.dataset.gamete);
        const count = parental ? 100 - percent : percent;
        row.cells[1].textContent = parental ? 'Parental' : 'Recombinant';
        row.cells[2].textContent = count / 2 + '%';
        row.cells[3].textContent = count;
    }
    summary.textContent = 2 * percent + ' of 200 expected progeny are recombinant.';
}

form.addEventListener('input', display);
form.addEventListener('reset', () => requestAnimationFrame(display));
display();
