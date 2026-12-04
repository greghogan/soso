"use strict";

const $ = id => document.getElementById(id);
const labs = {
  ice: {
    title: "Ice cream height",
    stages: [
      ["Seal the inner mix and the outer ice and salt bath.", 0],
      ["Shake the nested bags. This rehearsal uses 8 minutes within the rule’s approximate range.", 480],
      ["Shape the mound and observe whether it stands five seconds.", 5]
    ],
    results: [
      {label: "Stable mound", fields: [["Rounded height","108 mm"],["Five-second stability","Pass"]],
       values: {height:108,pass:true}},
      {label: "Early slump", fields: [["Initial height","126 mm"],["Five-second stability","Slumped at 3 s"]],
       values: {height:126,pass:false}}
    ]
  },
  curd: {
    title: "Curd mass",
    stages: [
      ["Weigh 120 mL milk near room temperature and record the dose and delivery method you choose for the supplied food acid.", 0],
      ["Swirl gently for 30 seconds.", 30],
      ["Rest the milk and acid mixture for about five minutes.", 300],
      ["Drain through fastened cheesecloth for 15 minutes.", 900],
      ["Weigh the net curd as directed.", 0]
    ],
    results: [
      {label:"Matched drain", fields:[["Starting milk","123.0 g"],["Team curd","13.8 g"],["Supervisor curd","15.0 g"]],
       values:{"curd-team":13.8,"curd-ref":15}},
      {label:"Higher wet yield", fields:[["Starting milk","123.0 g"],["Team curd","16.2 g"],["Supervisor curd","15.0 g"],["Limit","Moisture content was not measured"]],
       values:{"curd-team":16.2,"curd-ref":15}}
    ]
  },
  butter: {
    title: "Butter mass",
    stages: [
      ["Weigh 150 mL heavy cream near 13 °C and close the allowed container.", 0],
      ["Watch for distinct butter grains. This modeled observation took six minutes; actual time varies.", 360],
      ["Drain separated liquid and weigh the butter as directed.", 0]
    ],
    results: [
      {label:"Recovered grains",fields:[["Team butter","49.8 g"],["Supervisor butter","52.0 g"],["Observation","Some fine grains remained in liquid"]],
       values:{"butter-team":49.8,"butter-ref":52}},
      {label:"Higher wet mass",fields:[["Team butter","55.5 g"],["Supervisor butter","53.0 g"],["Observation","Moisture content was not measured"]],
       values:{"butter-team":55.5,"butter-ref":53}}
    ]
  }
};
const task = $("task");
const speed = $("speed");
const steps = $("steps");
const advance = $("advance");
const trial = $("trial");
const result = $("result");
const labStatus = $("lab-status");
const points = $("points");
const score = $("score-form");
let index = -1;
let deadline = 0;
let clock;

function list(parent, values, render) {
  parent.replaceChildren(...values.map(render));
}

function option(value, label) {
  return new Option(label, value);
}

function resetLab() {
  clearInterval(clock);
  deadline = 0;
  index = -1;
  const {title, stages, results} = labs[task.value];
  $("exhibit-title").textContent = title;
  for (const id of Object.keys(labs)) $(id + "-illustration").hidden = id !== task.value;
  list(steps, stages, ([description]) => {
    const row = document.createElement("li");
    row.textContent = description;
    return row;
  });
  list(trial, results, (item, index) => option(index, item.label));
  advance.disabled = false;
  advance.textContent = "Start";
  $("remaining").textContent = "0:00";
  result.hidden = true;
  labStatus.textContent = "Ready.";
}

function updateClock() {
  const seconds = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
  $("remaining").textContent = `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2,"0")}`;
  if (seconds) return;
  clearInterval(clock);
  deadline = 0;
  advance.disabled = false;
  labStatus.textContent = "Stage complete.";
}

function showResult() {
  const record = labs[task.value].results[Number(trial.value)];
  $("observations").replaceChildren(...record.fields.flatMap(([label,value]) => {
    const term = document.createElement("dt");
    const definition = document.createElement("dd");
    term.textContent = label;
    definition.textContent = value;
    return [term,definition];
  }));
}

advance.addEventListener("click", () => {
  const stages = labs[task.value].stages;
  steps.children[index]?.removeAttribute("aria-current");
  index += 1;
  if (index === stages.length) {
    result.hidden = false;
    showResult();
    advance.disabled = true;
    labStatus.textContent = "Rehearsal complete. Read the modeled result.";
    trial.focus();
    return;
  }
  steps.children[index].setAttribute("aria-current","step");
  const seconds = stages[index][1];
  advance.textContent = index === stages.length - 1 ? "Show result" : "Next stage";
  labStatus.textContent = "Stage " + (index + 1);
  if (seconds === 0) return;
  const duration = speed.value === "real" ? seconds : Math.min(seconds, 3);
  deadline = Date.now() + duration * 1000;
  advance.disabled = true;
  clock = setInterval(updateClock, 200);
  updateClock();
});
function loadRecord(id, values) {
  $("include-" + id).checked = true;
  for (const [key, setting] of Object.entries(values)) {
    if (typeof setting === "boolean") $(key).checked = setting;
    else $(key).value = setting;
  }
}
$("use-score").addEventListener("click", () => {
  loadRecord(task.value, labs[task.value].results[Number(trial.value)].values);
  labStatus.textContent = "Result added to the scorecard.";
  points.value = "";
});
trial.addEventListener("change", showResult);
task.addEventListener("change", resetLab);
speed.addEventListener("change", resetLab);
$("reset").addEventListener("click", resetLab);

function readNumber(id, allowZero = true) {
  const field = $(id);
  const number = field.valueAsNumber;
  if (!Number.isFinite(number) || number < 0 || (!allowZero && number === 0) || !field.validity.valid) {
    const label = field.labels[0].textContent.trim();
    throw new Error("Enter a " + (allowZero ? "valid" : "positive") + " value for " + label + ".");
  }
  return number;
}

score.addEventListener("submit", event => {
  event.preventDefault();
  try {
    if (!Object.keys(labs).some(id => $("include-" + id).checked)) throw new Error("Select the lab tasks assigned.");
    const totals = [["Notebook",readNumber("notebook")]];
    if ($("include-ice").checked) totals.push(["Ice cream", $("pass").checked ? Math.round(readNumber("height")) * .1 : 0]);
    for (const id of ["curd","butter"]) {
      if ($("include-" + id).checked) totals.push([labs[id].title, Math.min(10, 10 * readNumber(id+"-team") / readNumber(id+"-ref",false))]);
    }
    totals.push(["Written",readNumber("exam")/2],["Cleanup",-readNumber("cleanup")]);
    const total = totals.reduce((sum, [,value]) => sum + value,0);
    const lines = totals.map(([label,value]) => label + " " + value.toFixed(2));
    const detail = $("include-ice").checked && !$("pass").checked ? "\nIce cream: no qualifying height." : "";
    points.value = "Total " + total.toFixed(2) + "\n" + lines.join(" · ") + detail;
  } catch (error) {
    points.value = error.message;
  }
});
score.addEventListener("reset", () => { points.value = ""; });
$("sample").addEventListener("click", () => {
  score.reset();
  loadRecord("ice", {height:125,pass:true});
  loadRecord("curd", {"curd-team":2.4,"curd-ref":2.5});
  score.requestSubmit();
});

list(task, Object.keys(labs), id => option(id, labs[id].title));
resetLab();
