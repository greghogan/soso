const assert = require("node:assert/strict");
const {rehearsalScore} = require("./runtime/mission.js");
const scores = overrides => rehearsalScore({
  status:"scored", level:"regional", target:60, setup:24, dimensions:[56,50,64],
  inPerson:true, asl:4, start:"quarter", actions:4, operation:59.8, touches:0,
  timerQualifies:true, timerStart:6, timerEnd:53.9, validFinal:true, ...overrides
});
assert.equal(scores({}).score,1110);
for (const bad of [{operation:20},{timerStart:55},{timerEnd:6},{timerEnd:60},{timerStart:-1},
                   {timerEnd:121,operation:125},{timerEnd:undefined}]) {
  assert.equal(scores(bad).status,"timing");
}
assert.equal(scores({operation:20,timerQualifies:false}).awards.water,0);
assert.equal(scores({timerEnd:44}).awards.water,38);
assert.equal(scores({timerStart:1.2,timerEnd:11.2}).awards.water,0);
assert.equal(scores({timerEnd:16.1}).awards.water,10);
assert.equal(scores({timerStart:12.8,timerEnd:65.3,operation:70}).awards.water,47);
assert.equal(scores({timerStart:61,timerEnd:73,operation:76}).awards.water,0);
assert.equal(scores({timerStart:55,timerEnd:67,operation:70}).awards.water,5);
const jam = scores({timerEnd:44,thirdJam:true});
assert.equal(jam.awards.water,38);
assert.equal(jam.awards.operation,0);
assert.equal(scores({finalTouch:true}).awards.water,47);
assert.equal(scores({status:"participation"}).status,"participation");
