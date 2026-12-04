'use strict';

function scoreRun(run, kitIssue) {
  const distance = run.failed ? null : run.distance;
  const time = run.failed ? 0 : run.time;
  const distancePoints = run.failed ? 2500 : 2 * distance;
  const bonus = run.failed || run.gap === null ? 0 : -0.5 * (110 - run.gap);
  const penalties = (run.competition ? 150 : 0) + (run.construction ? 300 : 0) + (kitIssue ? 50 : 0);
  const total = Number((100 + distancePoints + time + bonus + penalties).toFixed(10));
  return { distance, time, distancePoints, bonus, penalties, total };
}

function scoreMeet(entries, { kitIssue, impounded, firstEggBroken }) {
  const [first, second] = entries;
  const runs = [
    scoreRun({ ...first, competition: first.competition || firstEggBroken }, kitIssue),
    scoreRun(firstEggBroken ? { failed: true } : second, kitIssue),
  ];
  const order = runs.map((run, index) => ({ ...run, index })).sort((a, b) =>
    a.total - b.total ||
    (a.distance ?? Infinity) - (b.distance ?? Infinity) ||
    a.time - b.time ||
    a.index - b.index
  );
  const [scored, other] = order;
  const finalPenalty = impounded ? 0 : 5000;
  return { runs, scored, other, finalPenalty, finalScore: scored.total + finalPenalty };
}

function canRoute(chord, gapCm, wheelbase) {
  const excursion = 1 - gapCm / 200;
  const radius = chord ** 2 / (8 * excursion) + excursion / 2;
  const launch = 2 * Math.atan(2 * excursion / chord);
  const steer = Math.atan(wheelbase / radius);
  const degrees = 180 / Math.PI;
  return { excursion, radius, launch: launch * degrees, steer: steer * degrees, length: 2 * radius * launch };
}

function brakeClearance(distanceM, circumferenceMm, pitchMm) {
  const turns = 1000 * distanceM / circumferenceMm;
  return { turns, travel: turns * pitchMm };
}
