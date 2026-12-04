"use strict";

const { levels, rehearsalScore, planWaterTimer } = MissionPossible;
const get = id => document.getElementById(id);
const number = id => get(id).valueAsNumber;
const checked = id => get(id).checked;
const value = id => get(id).value;
const timerForm = get("timer");
const scoreForm = get("score");
const showNumber = n => Number(n.toFixed(2)).toLocaleString("en-US", {maximumFractionDigits: 2});
const labels = {
  setup: "Setup", asl: "Action Sequence List", start: "Start", actions: "Optional actions",
  final: "Final", operation: "Operation", water: "Water timer", untouched: "No adjustments",
  size: "Size", overtime: "Overtime", dimensions: "Dimensions", viewing: "Visibility",
  touches: "Adjustments", escape: "Escaped materials", electricity: "Late electricity"
};

function output(id, lines) {
  const spans = lines.map(line => {
    const span = document.createElement("span");
    span.textContent = line;
    return span;
  });
  get(id).replaceChildren(...spans);
}

function setLevel(useValidDefault) {
  const level = value("level");
  const [min, max] = levels[level];
  const target = get("target");
  target.min = min;
  target.max = max;
  if (useValidDefault && !target.checkValidity()) target.value = min;
  get("impound-field").hidden = level === "regional";
  get("impound").disabled = level === "regional";
}

function showTimer() {
  if (!timerForm.checkValidity()) return;
  const model = planWaterTimer({ target: number("target"), before: number("before"),
    after: number("after"), buffer: number("buffer"), flow: number("flow") });
  const fit = model.seconds > 0;
  output("timer-result", fit ? [
    `Aim to trigger the next action at ${showNumber(number("before") + model.seconds)} s with ${showNumber(model.seconds)} s of water flow and a tipping threshold near ${showNumber(model.threshold)} mL.`,
    `Predicted finish ${showNumber(model.finish)} s from the first action.`,
    model.eligible ? "Verify that actual water flow trips the next action." :
      "This duration does not exceed the 10 s minimum for the bonus."
  ] : ["The measured phases and margin leave no time for the water timer."]);
}

function score() {
  if (!get("target").checkValidity()) {
    output("score-result", ["Use an allowed Target Operation Time in the timer form."]);
    return;
  }
  const status = value("status");
  const result = rehearsalScore({
    status, level: value("level"), target: number("target"), setup: number("setup"),
    dimensions: ["width", "depth", "height"].map(number), inPerson: checked("in-person"),
    lateImpound: checked("impound"), missingEyewear: checked("eyewear"), buildQuestions: checked("build-questions"),
    unpenalized: checked("unpenalized"), viewBlocked: checked("view"),
    asl: scoreForm.querySelectorAll('[name="asl"]:checked').length, start: value("start"),
    actions: number("actions"), operation: number("operation"), touches: number("touches"),
    timerStart: number("timer-start"), timerEnd: number("timer-end"),
    timerQualifies: checked("timer-qualifies"), validFinal: checked("valid-final"),
    finalTouch: checked("final-touch"), thirdJam: checked("third-jam"), coinsMissing: checked("coins-missing"),
    escape: checked("escape"), lateElectric: checked("late-electric")
  });
  if (result.status !== "scored") {
    const text = { participation: "Participation only", disqualified: "Disqualified",
      timing: "Check the clock. The next action must follow the timer start and occur by the observed stop, within twice the target. If the timer failed, clear the water trigger checkbox.",
      eyewear: `Tier 3 without a run. Dimensional total ${showNumber(result.size)} cm.` };
    output("score-result", [text[result.status]]);
    return;
  }
  const list = fields => Object.entries(fields).map(([k,v]) => `${labels[k]} ${showNumber(v)}`).join(" · ");
  const nonzero = Object.fromEntries(Object.entries(result.penalties).filter(([, amount]) => amount));
  output("score-result", [
    `Tier ${result.tier} · Total ${showNumber(result.score)} points · Dimensional total ${showNumber(result.size)} cm`,
    list(result.awards),
    Object.keys(nonzero).length ? `Deduct ${showNumber(result.penaltyTotal)} · ${list(nonzero)}` : "No deductions."
  ]);
}

function syncTimer() {
  for (const field of ["timer-start", "timer-end"]) get(field).disabled = !checked("timer-qualifies");
}
function syncTouches() {
  if (checked("third-jam")) get("touches").value = 3;
  if ((value("start") === "touch" || checked("final-touch")) && number("touches") < 1) {
    get("touches").value = 1;
  }
}

timerForm.addEventListener("submit", e => { e.preventDefault(); showTimer(); });
scoreForm.addEventListener("submit", e => { e.preventDefault(); syncTouches(); score(); });
get("level").addEventListener("change", () => { setLevel(true); showTimer(); if (scoreForm.checkValidity()) score(); });
get("target").addEventListener("change", () => { showTimer(); if (scoreForm.checkValidity()) score(); });
for (const id of ["start", "final-touch", "third-jam"]) get(id).addEventListener("change", syncTouches);
timerForm.addEventListener("reset", () => setTimeout(() => { setLevel(true); showTimer(); if (scoreForm.checkValidity()) score(); }));
scoreForm.addEventListener("input", () => {
  syncTimer();
  output("score-result", []);
});
timerForm.addEventListener("input", event => {
  output("timer-result", []);
  if (["target", "level"].includes(event.target.id)) output("score-result", []);
});
scoreForm.addEventListener("reset", () => setTimeout(() => { syncTimer(); score(); }));
syncTimer();
setLevel(true);
timerForm.hidden = false;
scoreForm.hidden = false;
showTimer();
score();
