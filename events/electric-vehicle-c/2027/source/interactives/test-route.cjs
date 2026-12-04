'use strict';
const assert = require('node:assert/strict');
const {planRoute, scoreRun} = require('./runtime/electric-vehicle.js');
const course = {level:'state', target:9, offset:3, time:10};
const vehicle = {reach:.532, diameter:.065, clearance:.05, slowTime:2, slowTravel:.4};
const plan = planRoute(course, vehicle);
assert.equal(plan.totalTravel.toFixed(3), '14.036');
assert.equal(plan.meanSpeed.toFixed(3), '1.404');
assert.ok(Math.abs(plan.remainingSpeed - 1.7045) < 1e-10);
for (const impossible of [{slowTime:10}, {slowTime:0}, {slowTravel:15}]) {
  assert.throws(() => planRoute(course, {...vehicle, ...impossible}), RangeError);
}
const simple = planRoute(course, {...vehicle, slowTime:0, slowTravel:0});
assert.equal(simple.meanSpeed, simple.remainingSpeed);
const meet = {targetTime:10, opening:14, kitPenalty:false};
const fast = {status:'success', bottleGate:true, vehicle:4, time:10, bottle:5, fullyBeyond:true,
  competition:false, construction:false};
const slow = {...fast, vehicle:3.5, time:12};
assert.equal(scoreRun(fast, meet).score, scoreRun(slow, meet).score);
console.log('EV speed budget, infeasible phases and 5 mm break-even passed.');
