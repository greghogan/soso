(function (root) {
  "use strict";

  const levels = {
    regional: { step: 0.25, launch: 2 },
    state: { step: 0.10, launch: 3 },
    national: { step: 0.01, launch: 4 }
  };

  function planRoute(course, vehicle) {
    const level = levels[course.level];
    const line = course.target + course.offset;
    const reverse = line + vehicle.clearance - vehicle.reach;
    const contact = level.launch - vehicle.diameter / 2 - vehicle.reach;
    const returnTravel = reverse - course.target;
    const totalTravel = reverse + returnTravel;
    const slowTime = vehicle.slowTime ?? 0;
    const slowTravel = vehicle.slowTravel ?? 0;
    if (!(slowTime >= 0 && slowTime < course.time && slowTravel >= 0 && slowTravel < totalTravel) ||
        (slowTime === 0 && slowTravel > 0)) {
      throw new RangeError("Reserve less than the full route and time. Set slow distance to zero if no time is reserved.");
    }
    const remainingSpeed = (totalTravel - slowTravel) / (course.time - slowTime);
    return { line, reverse, contact, returnTravel, totalTravel, remainingSpeed,
      meanSpeed: totalTravel / course.time, launch: level.launch };
  }

  function scoreRun(run, meet) {
    const successful = run.status === "success";
    const bottleGate = successful && run.bottleGate;
    const vehicle = successful ? run.vehicle : Infinity;
    const bottle = bottleGate ? run.bottle : 400;
    const distance = successful ? 2 * vehicle + bottle : 2500;
    const time = 0.5 * Math.abs(meet.targetTime - (successful ? run.time : 0));
    const bottleBonus = bottleGate && run.fullyBeyond ? -20 : 0;
    const pusherBonus = successful ? Math.min(0, 1.5 * (meet.opening - 35)) : 0;
    const penalties = 150 * Number(run.competition) + 300 * Number(run.construction) + 50 * Number(meet.kitPenalty);
    return { distance, time, vehicle, bottle, bottleGate, bottleBonus, pusherBonus, penalties,
      score: 100 + distance + time + bottleBonus + pusherBonus + penalties };
  }

  function compareRuns(first, second, meet) {
    const scores = [scoreRun(first, meet), scoreRun(second, meet)];
    const fields = ["score", "distance", "time", "vehicle"];
    const decidingField = fields.find(field => Math.abs(scores[0][field] - scores[1][field]) > 1e-9);
    const winner = decidingField && scores[1][decidingField] < scores[0][decidingField] ? 1 : 0;
    const nationalBonus = meet.level === "national" ? (meet.timeUsed - 480) / 30 : 0;
    const impoundPenalty = meet.impounded ? 0 : 5000;
    return { scores, winner, decidingField, nationalBonus, impoundPenalty,
      final: scores[winner].score + nationalBonus + impoundPenalty };
  }

  function points(value) {
    const magnitude = Math.round(Math.abs(value) * 100 + 1e-9) / 100;
    return (magnitude && value < 0 ? -magnitude : magnitude).toFixed(2);
  }

  const api = { levels, planRoute, scoreRun, compareRuns, points };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.ElectricVehicle = api;
})(globalThis);
