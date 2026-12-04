"use strict";

const node = (id) => document.getElementById(id);
const amount = (id) => node(id).valueAsNumber;
const checked = (id) => node(id).checked;
const display = (id, text) => { node(id).textContent = text; };
const showNumber = (number) => String(Number(number.toFixed(3)));

const fixtures = {
  light: { mass: 20, empty: 25, check: 91, unknown: 170 },
  heavy: { mass: 400, empty: 22, check: 67, unknown: 184 },
  margin: { mass: 420, empty: 25, check: 70, unknown: 235 }
};

const mixes = {
  standard: { nickels: 20, dimes: 15, quarters: 10 },
  many: { nickels: 60, dimes: 10, quarters: 4 },
  few: { nickels: 5, dimes: 5, quarters: 17 },
  long: { nickels: 93, dimes: 1, quarters: 1 }
};

function nearestEvenSecond(seconds) {
  const retained = Math.floor(seconds);
  if (seconds - retained === 0.5 && retained % 2 === 0) return retained;
  return Math.round(seconds);
}

function startingTier(success, compliant) {
  return (compliant ? 0 : 2) + (success ? 1 : 2);
}

function tierMessage(tier, modified) {
  if (!modified) return `Starting tier ${tier}.`;
  if (tier < 4) return `Starting tier ${tier}. Prohibited modification moves the team to Tier ${tier + 1}.`;
  return "Starting Tier 4. The rule calls for a one-tier demotion and defines no lower tier. Ask the supervisor.";
}

function loadFixture() {
  const fixture = fixtures[node("mass-case").value];
  display("check-mass", `${fixture.mass} g`);
  display("empty-position", `${fixture.empty} mm`);
  display("check-position", `${fixture.check} mm`);
  display("load-position", `${fixture.unknown} mm`);
  node("prediction").reset();
  display("prediction-result", "");
}

function loadMix(changeCounts) {
  const mix = mixes[node("coin-case").value];
  for (const [name, count] of Object.entries(mix)) {
    node(name).max = count;
    if (changeCounts) node(name).value = count;
  }
  const intervals = mix.nickels + mix.dimes + mix.quarters - 1;
  display("mix-details", `Supply by denomination · nickels ${mix.nickels}, dimes ${mix.dimes}, quarters ${mix.quarters}. Total 500¢. Allowing 4 s for clearing and calling Stop leaves 56 ÷ ${intervals} ≈ ${(56 / intervals).toFixed(3)} s between coins. Use a blind mixed batch.`);
  display("coin-result", "");
}

node("mass-case").addEventListener("change", loadFixture);
node("coin-case").addEventListener("change", () => loadMix(true));
loadFixture();
loadMix(false);

for (const [form, output] of [["prediction", "prediction-result"], ["coin-score", "coin-result"], ["mass-score", "mass-result"]]) {
  node(form).addEventListener("input", () => display(output, ""));
  node(form).addEventListener("invalid", () => display(output, ""), true);
}

node("prediction").addEventListener("submit", (event) => {
  event.preventDefault();
  const fixture = fixtures[node("mass-case").value];
  const movement = fixture.unknown - fixture.empty;
  const span = fixture.check - fixture.empty;
  const reading = Math.round(fixture.mass * movement / span);
  const given = amount("prediction-mass");
  const result = given === reading ? "Your result matches." : `Your result was ${given} g.`;
  display("prediction-result", `${result} Use ${fixture.mass} × ${movement} ÷ ${span} = ${reading} g to the nearest gram.`);
});

node("mass-score").addEventListener("submit", (event) => {
  event.preventDefault();
  const successful = checked("mass-success");
  const tier = startingTier(successful, checked("mass-compliant"));
  const tierText = tierMessage(tier, checked("mass-modified"));
  const error = Math.abs(amount("official-mass") - amount("reported-mass"));
  const seconds = Math.floor(120 - amount("mass-elapsed"));
  const raw = successful
    ? `Absolute error ${showNumber(error)} g. Mass score ${showNumber(5000 - error)}. Whole seconds left for ties ${seconds}. Highest device point ${showNumber(amount("mass-height"))} cm.`
    : `Highest device point ${showNumber(amount("mass-height"))} cm. Whole seconds left for ties ${seconds}.`;
  display("mass-result", `${tierText} ${raw}`);
});

node("coin-score").addEventListener("submit", (event) => {
  event.preventDefault();
  const slotHeight = amount("slot-height");
  const totalHeight = amount("coin-height");
  if (slotHeight > totalHeight) {
    display("coin-result", "The entry cannot be higher than the highest device point. Check both measurements.");
    return;
  }
  const nickels = amount("nickels");
  const dimes = amount("dimes");
  const quarters = amount("quarters");
  const successful = Math.min(nickels, dimes, quarters) > 0;
  const tier = startingTier(successful, checked("coin-compliant"));
  const tierText = tierMessage(tier, checked("coin-modified"));
  const value = 5 * nickels + 10 * dimes + 25 * quarters;
  const bonus = checked("coin-stop") ? nearestEvenSecond(60 - amount("coin-elapsed")) : 0;
  display("coin-result", `${tierText} Correct value ${value}¢. Slot height ${showNumber(slotHeight)} cm. Bonus seconds ${bonus}. Highest device point ${showNumber(totalHeight)} cm.`);
});

let timer = null;
let deadline = 0;
let remaining = 0;
let clockState = "ready";

function clockLimit() {
  if (node("phase").value === "build") return 1800;
  return node("category").value === "mass" ? 120 : 60;
}

function showClock() {
  const whole = Math.ceil(remaining / 1000);
  display("time", `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, "0")}`);
}

function stopTick() {
  clearInterval(timer);
  timer = null;
}

function setClockState(state) {
  clockState = state;
  node("start-clock").disabled = state === "running" || state === "ended";
  display("start-clock", state === "paused" ? "Resume" : "Start");
  node("pause-clock").disabled = state !== "running";
  node("finish-clock").disabled = state !== "running" && state !== "paused";
}

function tick() {
  remaining = Math.max(0, deadline - performance.now());
  showClock();
  if (remaining === 0) {
    stopTick();
    setClockState("ended");
    display("clock-result", "Time expired.");
  }
}

function resetClock() {
  stopTick();
  remaining = 1000 * clockLimit();
  setClockState("ready");
  display("clock-result", "");
  showClock();
}

function setCategory() {
  const mass = node("category").value === "mass";
  node("mass-cases").hidden = !mass;
  node("coin-cases").hidden = mass;
  node("phase").options[1].text = mass ? "Demonstration · 2 min" : "Demonstration · 1 min";
  display("clock-help", mass
    ? "Start the demonstration clock at placement for rehearsal. Stop when the written measurement and object are handed over."
    : "Start at the first coin entering the hopper. Stop when the team calls Stop or when one minute has elapsed.");
  resetClock();
}

node("category").addEventListener("change", setCategory);
node("phase").addEventListener("change", resetClock);
node("reset-clock").addEventListener("click", resetClock);
node("start-clock").addEventListener("click", () => {
  if (clockState !== "ready" && clockState !== "paused") return;
  deadline = performance.now() + remaining;
  setClockState("running");
  display("clock-result", "Clock running.");
  timer = setInterval(tick, 100);
});
node("pause-clock").addEventListener("click", () => {
  tick();
  if (clockState !== "running") return;
  stopTick();
  setClockState("paused");
  display("clock-result", "Clock paused for rehearsal.");
});
node("finish-clock").addEventListener("click", () => {
  if (clockState === "running") tick();
  if (clockState === "ended") return;
  stopTick();
  setClockState("ended");
  const elapsed = Math.min(clockLimit(), clockLimit() - remaining / 1000);
  display("clock-result", `Stopped after ${elapsed.toFixed(2)} seconds.`);
});
setCategory();
