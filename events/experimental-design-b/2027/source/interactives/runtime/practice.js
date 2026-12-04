'use strict';

function summarize(values) {
    if (!values.length || values.some(value => !Number.isFinite(value))) throw new Error('A finite sample is required.');
    const sorted = [...values].sort((a, b) => a - b);
    const mid = Math.floor(sorted.length / 2);
    return {
        count: sorted.length,
        mean: sorted.reduce((a, b) => a + b, 0) / sorted.length,
        median: sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2,
        range: sorted[sorted.length - 1] - sorted[0]
    };
}

function timeState(elapsed, total, handoff) {
    const remaining = Math.max(0, total - Math.max(0, elapsed));
    const seconds = Math.ceil(remaining);
    return {
        label: Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0'),
        phase: remaining === 0 ? 'end' : elapsed >= handoff ? 'analysis' : 'design'
    };
}

function mountPractice(document, clock) {
    const $ = id => document.getElementById(id);
    const select = $('duration'), toggle = $('clock-toggle'), phase = $('phase');
    const transfer = $('wick-part-two'), waiting = $('wick-waiting'), transferFeedback = $('wick-feedback');
    const presets = {full: [3000, 1200], quick: [300, 120]};
    const phases = {
        design: 'Design window: plan and collect data.',
        analysis: 'Handoff: begin analysis. The wicking records are open. You may continue collecting data.',
        end: 'Practice time is up. Check your reasoning and record one improvement.'
    };
    let start = null, elapsed = 0, handle, lastPhase = '';
    const secondsSinceStart = () => start === null ? 0 : (clock.performance.now() - start) / 1000;
    function render() {
        const [total, handoff] = presets[select.value];
        const state = timeState(elapsed + secondsSinceStart(), total, handoff);
        $('clock-display').textContent = state.label;
        const active = start !== null || elapsed > 0;
        const locked = active && state.phase === 'design';
        transfer.hidden = locked;
        waiting.hidden = !locked;
        if (locked) {
            transfer.open = false;
            transferFeedback.open = false;
        }
        if (!active) return;
        if (state.phase !== lastPhase) {
            if (!locked) transfer.open = true;
            phase.textContent = phases[state.phase];
            lastPhase = state.phase;
        }
        if (state.phase === 'end') {
            elapsed = total;
            start = null;
            clock.clearInterval(handle);
            toggle.textContent = 'Finished';
            toggle.disabled = true;
        }
    }
    function reset() {
        clock.clearInterval(handle);
        start = null;
        elapsed = 0;
        lastPhase = '';
        transfer.open = false;
        transferFeedback.open = false;
        toggle.disabled = false;
        toggle.textContent = 'Start';
        select.disabled = false;
        phase.textContent = 'Ready. Choose a practice length, then start.';
        render();
    }
    toggle.addEventListener('click', () => {
        if (start === null) {
            start = clock.performance.now();
            handle = clock.setInterval(render, 250);
            toggle.textContent = 'Pause';
            select.disabled = true;
        } else {
            elapsed += secondsSinceStart();
            start = null;
            clock.clearInterval(handle);
            toggle.textContent = 'Resume';
        }
        render();
    });
    $('clock-reset').addEventListener('click', reset);
    select.addEventListener('change', reset);
    reset();
    $('clock-controls').hidden = false;

    const groups = {'3': [29,31,30], '6': [48,49,50], '9': [58,60,92]};
    const rise = $('rise'), comparable = $('comparable'), stats = $('stats');
    function changed() {
        comparable.disabled = rise.value !== '9';
        stats.textContent = 'Compute the mean, median and range before checking.';
    }
    rise.addEventListener('change', changed);
    comparable.addEventListener('change', changed);
    $('reveal-stats').addEventListener('click', () => {
        const isSubset = rise.value === '9' && comparable.checked;
        const sample = isSubset ? groups['9'].slice(0, 2) : groups[rise.value];
        const {count, mean, median, range} = summarize(sample);
        stats.textContent = `${rise.value} cm rise, ${count} runs: mean ${mean} cm, median ${median} cm, range ${range} cm.` +
            (isSubset ? ' Comparable subset only. Keep the 92 cm run and nudge note in the raw table.' : '');
    });
    changed();
    $('stats-controls').hidden = false;
}

if (typeof module === 'object' && module.exports) module.exports = {summarize, timeState, mountPractice};
if (typeof document === 'object' && typeof window === 'object') mountPractice(document, window);
