'use strict';

function scoreResult(mass, load, zone, other, bonusPoints = 5000) {
    if (other === 'participation') {
        return { tier: 'Participation only', bonus: null, scored: null, ratio: null };
    }
    if (!Number.isFinite(mass) || mass <= 0 || !Number.isInteger(load) ||
        load <= 0 || load > 15000 || !['bonus', 'base', 'below'].includes(zone) ||
        !['meets', 'tier2'].includes(other)) {
        throw new RangeError('Enter a positive mass and a recorded load from 1 to 15,000 grams.');
    }
    const bonus = zone === 'bonus' && load === 15000 ? bonusPoints : 0;
    const scored = load + bonus;
    return { tier: zone === 'below' || other === 'tier2' ? 'Tier 2' : 'Tier 1', bonus, scored, ratio: scored / mass };
}

function horizontalReaction(weight, reach, depth) {
    if (![weight, reach, depth].every(x => Number.isFinite(x) && x > 0)) {
        throw new RangeError('Enter positive values for force, reach, and separation.');
    }
    return weight * reach / depth;
}

function bindExplorer(doc) {
    const i = id => doc.getElementById(id);
    const whole = n => new Intl.NumberFormat('en-US').format(n);
    const decimal = n => new Intl.NumberFormat('en-US', { maximumFractionDigits: 1 }).format(n);
    function form(id, output, calculate) {
        i(id).addEventListener('submit', event => {
            event.preventDefault();
            try { i(output).textContent = calculate(); }
            catch (error) { i(output).textContent = error.message; }
        });
        i(id).addEventListener('input', () => { i(output).textContent = ''; });
        i(id).hidden = false;
    }
    const bonusPoints = Number(i('score-form').dataset.bonus ?? 5000);
    form('score-form', 'score-result', () => {
        const result = scoreResult(i('mass').valueAsNumber, i('load').valueAsNumber, i('zone').value, i('other').value, bonusPoints);
        return result.bonus === null ? 'Participation only; no normal score.' :
            `${result.tier}. Bonus: ${whole(result.bonus)} g. Load scored: ${whole(result.scored)} g. Approximate score: ${decimal(result.ratio)}.`;
    });
    form('force-form', 'force-result', () => {
        const force = horizontalReaction(i('weight').valueAsNumber, i('reach').valueAsNumber, i('depth').valueAsNumber);
        return `Estimated horizontal reaction: ${decimal(force)} N. This is a model force, not a load rating.`;
    });
}

if (typeof module !== 'undefined') module.exports = { scoreResult, horizontalReaction };
if (typeof document !== 'undefined') bindExplorer(document);
