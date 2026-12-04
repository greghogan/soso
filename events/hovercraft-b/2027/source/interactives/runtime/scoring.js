'use strict';

const trackLength = 185;
const massPointsPerRoll = 4;
const massPointsPerCoin = 0.1;

function targetRule(division, level) {
  if (!['B', 'C'].includes(division) || !['regional', 'state', 'national'].includes(level)) {
    throw new RangeError('Choose a division and tournament level.');
  }
  return {min: 6, max: division === 'C' ? 26 : 18, step: level === 'regional' ? 1 : 0.5};
}

function scoreRun(run, target, impounded) {
  const complete = run.outcome !== 'incomplete';
  const progress = complete ? 1 : Math.max(0, Math.min(1, (trackLength - run.remaining) / trackLength));
  const multiplier = (impounded ? 1 : 0.7) * 0.8 ** run.construction * 0.9 ** run.competition;
  if (run.outcome === 'interference') {
    return {distance: 0, time: 0, mass: 0, total: 0, complete, multiplier};
  }
  const distance = 40 * progress * (run.ramp ? 0.5 : 1) * multiplier;
  const time = complete ? Math.max(0, 40 * (1 - Math.abs(run.seconds - target) / target)) * multiplier : 0;
  const mass = run.ramp ? 0 : Math.min(20, (massPointsPerRoll * run.rolls + massPointsPerCoin * run.coins) * progress) * multiplier;
  return {distance, time, mass, total: distance + time + mass, complete, multiplier};
}

function thirdAllowed(outcomes) {
  return outcomes.every(outcome => outcome !== 'none') && (outcomes[0] === 'incomplete') !== (outcomes[1] === 'incomplete');
}

function summarize(scores) {
  const totals = scores.map(score => score.total).sort((a, b) => b - a);
  return {
    best: totals[0] ?? 0,
    bestTime: Math.max(0, ...scores.map(score => score.time)),
    bestMass: Math.max(0, ...scores.map(score => score.mass)),
    secondBest: totals[1] ?? 0,
  };
}

function liftEstimate(tare, cargo, length, width) {
  return 9.81 * (tare + cargo) / (length * width);
}
