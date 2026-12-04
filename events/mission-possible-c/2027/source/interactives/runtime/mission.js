(function (root) {
  "use strict";

  const levels = { regional: [60, 60], state: [61, 90], national: [91, 120] };
  const startAwards = { first: 25, second: 50, quarter: 200, above: 0, touch: 0 };
  const wholeSeconds = seconds => Math.floor(Math.round(seconds * 1e6) / 1e6);

  function rehearsalScore(run) {
    if (run.status === "participation" || run.status === "disqualified") {
      return { status: run.status };
    }
    const size = run.dimensions.reduce((sum, length) => sum + length, 0);
    const outside = run.dimensions.filter(length => length > 80).length;
    const sizePoints = run.inPerson ? run.dimensions.reduce((sum, length) =>
      sum + Math.min(300, Math.max(0, wholeSeconds((80 - length) * 10))), 0) / 10 : 0;
    const tierThree = (run.level !== "regional" && run.lateImpound) || run.missingEyewear || run.buildQuestions;
    const tier = tierThree ? 3 :
      (run.unpenalized || run.coinsMissing || run.dimensions.some(length => length > 82) ? 2 : 1);
    if (run.missingEyewear) return { status: "eyewear", tier, size };
    const touches = Math.max(run.thirdJam ? 3 : 0, run.touches, Number(run.start === "touch"), Number(Boolean(run.finalTouch)));
    // A late jam can erase ordinary time points after an earlier valid handoff.
    const elapsed = Math.min(run.operation, 2 * run.target);
    if (run.timerQualifies && !(run.timerStart >= 0 && run.timerEnd > run.timerStart && run.timerEnd <= elapsed)) {
      return { status: "timing", size };
    }
    const operation = run.thirdJam ? 0 : elapsed;
    const final = run.validFinal && !run.finalTouch && !run.thirdJam && operation < 2 * run.target;
    const duration = Math.round((run.timerEnd - run.timerStart) * 1e6) / 1e6;
    const timerOverlap = Math.max(0, Math.min(run.timerEnd, run.target) - run.timerStart);
    const timer = run.timerQualifies && duration > 10 ? wholeSeconds(timerOverlap) : 0;
    const awards = {
      setup: run.setup > 30 ? 0 : (run.level !== "regional" && run.setup <= 15 ? 75 : 50),
      asl: 25 * run.asl,
      start: startAwards[run.start],
      actions: 50 * run.actions,
      final: final ? 250 : 0,
      operation: run.finalTouch || operation >= 2 * run.target ? 0 :
        2 * wholeSeconds(Math.min(operation, run.target)),
      water: timer,
      untouched: touches === 0 ? 75 : 0,
      size: sizePoints
    };
    const penalties = {
      overtime: 2 * wholeSeconds(Math.max(0, operation - run.target)),
      dimensions: 25 * outside,
      viewing: run.viewBlocked ? 25 : 0,
      touches: 25 * touches,
      escape: run.escape ? 50 : 0,
      electricity: run.lateElectric ? 250 : 0
    };
    const total = values => Object.values(values).reduce((sum, value) => sum + value, 0);
    return { status: "scored", tier, size, awards, penalties, penaltyTotal: total(penalties),
      score: total(awards) - total(penalties) };
  }

  function planWaterTimer(values) {
    const seconds = values.target - values.before - values.after - values.buffer;
    return { seconds, threshold: Math.max(0, seconds) * values.flow, eligible: seconds > 10,
      finish: values.before + Math.max(0, seconds) + values.after };
  }

  const api = { levels, rehearsalScore, planWaterTimer };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.MissionPossible = api;
})(globalThis);
