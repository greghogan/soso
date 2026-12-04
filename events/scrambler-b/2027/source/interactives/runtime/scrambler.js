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

// Distances in metres except for the edge-to-edge gap. Model tangency at
// the rear axle center, with the egg tip on the longitudinal centerline.
function canRoute(chord, gapCm, wheelbase, tipOffset = 0, track = 0) {
  const excursion = 1 - gapCm / 200;
  const radius = chord ** 2 / (8 * excursion) + excursion / 2;
  if (!(tipOffset >= 0 && tipOffset < radius && track >= 0 && wheelbase > 0)) {
    throw new RangeError('Check the axle spacing, track and egg offset.');
  }
  const tangent = 2 * Math.atan(2 * excursion / chord);
  const correction = Math.asin(tipOffset / radius);
  const rearRadius = Math.sqrt(radius ** 2 - tipOffset ** 2);
  const degrees = 180 / Math.PI;
  return { excursion, radius, rearRadius, tangent: tangent * degrees, correction: correction * degrees,
    launch: (tangent + correction) * degrees, steer: Math.atan(wheelbase / rearRadius) * degrees,
    length: 2 * radius * tangent, rearLength: 2 * rearRadius * tangent,
    wheelDifference: 2 * track * tangent, chordShift: chord * Math.sin(correction) };
}

function brakeClearance(distanceM, circumferenceMm, pitchMm) {
  const turns = 1000 * distanceM / circumferenceMm;
  return { turns, travel: turns * pitchMm };
}
