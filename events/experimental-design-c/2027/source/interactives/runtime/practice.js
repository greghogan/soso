'use strict';

const duration = document.getElementById('duration');
const toggle = document.getElementById('clock-toggle');
const analysis = document.getElementById('analysis');
const waiting = document.getElementById('handoff-wait');
const feedback = document.getElementById('results');
const quiz = document.getElementById('check-work');
const phase = document.getElementById('phase');
const display = document.getElementById('clock-display');
const schedule = {
    full: {total: 3000, handoff: 1200},
    quick: {total: 300, handoff: 120}
};

let startedAt = null;
let accumulated = 0;
let ticker;
let active = false;
let unlocked = false;

function elapsed() {
    return accumulated + (startedAt === null ? 0 : (performance.now() - startedAt) / 1000);
}

function update() {
    const {total, handoff} = schedule[duration.value];
    const remaining = Math.ceil(Math.max(0, total - elapsed()));
    display.textContent = Math.floor(remaining / 60) + ':' + String(remaining % 60).padStart(2, '0');

    if (!unlocked && active && elapsed() >= handoff) {
        unlocked = true;
        analysis.hidden = false;
        waiting.hidden = true;
        analysis.open = true;
        phase.textContent = 'Part II is open. Begin the analysis. You can continue testing.';
    }

    if (remaining === 0) {
        clearInterval(ticker);
        startedAt = null;
        accumulated = total;
        toggle.disabled = true;
        toggle.textContent = 'Finished';
        phase.textContent = 'Practice time is up.';
    }
}

function reset() {
    clearInterval(ticker);
    startedAt = null;
    accumulated = 0;
    active = false;
    unlocked = false;
    analysis.hidden = false;
    waiting.hidden = true;
    analysis.open = false;
    analysis.querySelectorAll('details').forEach(section => { section.open = false; });
    quiz.reset();
    feedback.textContent = '';
    duration.disabled = false;
    toggle.disabled = false;
    toggle.textContent = 'Start';
    phase.textContent = 'Ready. Choose a practice length, then start.';
    update();
}

toggle.addEventListener('click', () => {
    if (startedAt !== null) {
        accumulated = elapsed();
        startedAt = null;
        clearInterval(ticker);
        toggle.textContent = 'Resume';
        update();
        return;
    }
    if (!active) {
        active = true;
        analysis.hidden = true;
        analysis.open = false;
        analysis.querySelectorAll('details').forEach(section => { section.open = false; });
        quiz.reset();
        feedback.textContent = '';
        waiting.hidden = false;
        phase.textContent = 'Part I is open. Plan the setup and measurements.';
    }
    startedAt = performance.now();
    duration.disabled = true;
    toggle.textContent = 'Pause';
    ticker = setInterval(update, 250);
    update();
});

quiz.addEventListener('submit', event => {
    event.preventDefault();
    const answer = Number(document.getElementById('mean-drop').value);
    const choice = document.getElementById('anomaly').value;
    const trials = [...document.querySelectorAll('#beam-trials tbody tr')]
        .filter(row => row.cells[1].textContent === '100')
        .map(row => Number(row.cells[4].textContent));
    const sum = trials.reduce((total, drop) => total + drop, 0);
    const mean = sum / trials.length;
    const rounded = [mean, Number(mean.toFixed(1)), Math.round(mean)];
    const correct = rounded.includes(answer);
    const calculation = (correct ? 'Your mean agrees. ' : 'Use all four drops at 100 mm. ')
        + `${sum} mm ÷ ${trials.length} = ${mean} mm before rounding.`;
    const decision = choice === 'keep'
        ? 'Keep the row and link the note to trial 100-4. Another trial tests whether a stable clamp gives a similar drop.'
        : 'Keep the original row. A labeled comparison without the slipped trial and a new independent run preserve the evidence.';
    feedback.textContent = calculation + ' ' + decision;
});

document.getElementById('clock-reset').addEventListener('click', reset);
duration.addEventListener('change', reset);
quiz.hidden = false;
document.getElementById('clock-controls').hidden = false;
reset();
