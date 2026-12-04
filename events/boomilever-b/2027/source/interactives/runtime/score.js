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

function bonusTrial(baseMass, trialMass, missLoad, holds) {
    const base = scoreResult(baseMass, 15000, 'base', 'meets').ratio;
    const high = scoreResult(trialMass, 15000, 'bonus', 'meets').ratio;
    const low = scoreResult(trialMass, missLoad, 'base', 'meets').ratio;
    if (missLoad === 15000 || !Number.isInteger(holds) || holds < 0 || holds > 5) {
        throw new RangeError('Use a partial load and zero to five full holds.');
    }
    return {base, high, low, mean: (high * holds + low * (5 - holds)) / 5,
        threshold: (base - low) / (high - low)};
}

function seatGeometry(nose, force) {
    const length = x => Math.hypot(x, 38, 135);
    const offset = 425 - nose;
    return {offset, moment: force * offset / 1000, member: length(nose),
        change: length(425) - length(nose)};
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
    if (i('risk-form')) form('risk-form', 'risk-result', () => {
        const trial = bonusTrial(...['base-mass', 'trial-mass', 'miss-load', 'holds'].map(id => i(id).valueAsNumber));
        const hurdle = trial.threshold < 0 ? 'Even the miss beats the base.' :
            trial.threshold >= 1 ? 'Even a full hold cannot beat the base score.' :
            `To beat the base on average, exceed about ${decimal(100 * trial.threshold)}% full holds.`;
        return `Base ${decimal(trial.base)}. Shallow mean ${decimal(trial.mean)} with scores of ${decimal(trial.high)} per full hold and ${decimal(trial.low)} per miss. ${hurdle} Five trials cannot establish the true rate.`;
    });
    if (i('seat-form')) form('seat-form', 'seat-result', () => {
        const seat = seatGeometry(i('nose').valueAsNumber, i('seat-force').valueAsNumber);
        const position = seat.offset === 0 ? 'Chain centered.' :
            `Chain ${decimal(Math.abs(seat.offset))} mm ${seat.offset > 0 ? 'beyond' : 'behind'} nodes.`;
        return `${position} Moment across both supports ${Math.abs(seat.moment).toFixed(2)} N·m. Each member spans ${decimal(seat.member)} mm. Moving nodes to 425 mm changes that length by ${decimal(seat.change)} mm. Check buckling and eye clearance on the fixture.`;
    });
}

if (typeof module !== 'undefined') module.exports = { scoreResult, horizontalReaction, bonusTrial, seatGeometry };
if (typeof document !== 'undefined') bindExplorer(document);
