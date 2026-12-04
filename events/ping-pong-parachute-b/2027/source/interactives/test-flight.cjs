"use strict";
const assert = require("node:assert/strict");
const {scoreEntry, scoreFlight, descent, compareOpening} = require("./runtime/flight.js");

const launch = (times, separated = true, ceiling = false) => ({times, separated, ceiling});
const normal = launch([10.01, 9.84, 9.70]);
const noSeparation = launch([8.84, 8.95, 9.10], false);
assert.deepEqual(scoreEntry("incomplete", [normal, noSeparation]), {
    flights: [{raw: 9.84, multiplier: 0.85, score: 8.364},
        {raw: 8.95, multiplier: 0.765, score: 6.84675}],
    best: 8.364, other: 6.84675
});
assert.deepEqual(scoreFlight(launch([2.78, 2.74, 2.76], false, true), "incomplete"),
    {raw: 2.76, multiplier: 0.19125, score: 0.52785});
assert.equal(scoreFlight(launch([2.78, 2.74, 2.76], true, true), "missing").score, 0.483);
assert.equal(scoreEntry("complete", [null, normal]).other, 0);
assert.deepEqual(scoreEntry("missing", [null, null]), {flights: [null, null], best: null, other: null});
assert.equal(scoreEntry("complete", [launch([0, 0, 0]), null]).best, 0);
assert.throws(() => scoreFlight(launch([1.01, NaN, 1.03]), "complete"), /timer readings/i);
assert.throws(() => scoreFlight(launch([1, 1.001, 1]), "complete"), /decimal places/i);
assert.throws(() => scoreFlight(launch([1, 2]), "complete"), /three timer readings/i);
assert.throws(() => scoreEntry("unknown", [null, null]), /practice log status/i);

const octagon = {widthCm: 36, ventCm: 0, massGrams: 5.8, drag: .9, openingHeight: 3.5};
const baseline = descent(octagon);
const compare = descent({...octagon, widthCm: 30, ventCm: 3, massGrams: 5});
assert.ok(Math.abs(baseline.area - .1073641554) < 1e-9);
assert.ok(Math.abs(compare.area - .0738515829) < 1e-9);
assert.equal(baseline.speed.toFixed(2), "0.99");
assert.equal(baseline.seconds.toFixed(2), "3.53");
assert.equal(compare.speed.toFixed(2), "1.11");
assert.equal(compare.seconds.toFixed(2), "3.16");
assert.ok(Math.abs(descent({...octagon, massGrams: 4 * octagon.massGrams}).speed - 2 * baseline.speed) < 1e-9);
assert.throws(() => descent({...octagon, ventCm: 40}), /vent must fit/i);
assert.throws(() => descent({...octagon, drag: 0}), /positive/i);
const opening = compareOpening(octagon);
assert.equal(opening.equalHeight.toFixed(2), "3.13");
assert.equal(opening.margin.toFixed(2), "0.37");
assert.ok(compareOpening({...octagon, openingHeight: 3.12}).margin < 0);
assert.equal(scoreFlight(launch([4, 4.06, 4.10], false), "complete").score, 3.654);
console.log("Parachute scoring, median and tiebreak, and octagon descent checks passed.");
