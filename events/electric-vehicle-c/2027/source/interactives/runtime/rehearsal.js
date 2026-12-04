"use strict";

const { levels, planRoute, compareRuns, points } = ElectricVehicle;
const find = id => document.getElementById(id);
const number = id => find(id).valueAsNumber;
const check = id => find(id).checked;
const routeForm = find("route");
const scoreForm = find("score");
const example = [
  { vehicle: 17.6, time: 12.27, bottle: 10.6, beyond: false },
  { vehicle: 22.5, time: 16.37, bottle: 12.1, beyond: true }
];

function setEnabled(node, enabled) {
  node.hidden = !enabled;
  node.querySelector("input").disabled = !enabled;
}

const runs = example.map((sample, index) => {
  const row = find("run").content.firstElementChild.cloneNode(true);
  const control = name => row.querySelector(`[data-${name}]`);
  row.querySelector("legend").textContent = `Run ${index + 1}`;
  for (const field of ["vehicle", "time", "bottle"]) control(field).defaultValue = sample[field];
  control("beyond").defaultChecked = sample.beyond;

  function refresh() {
    const successful = control("status").value === "success";
    const bottleGate = successful && control("gate").checked;
    for (const field of ["vehicle", "time", "gate"]) setEnabled(control(field + "-field"), successful);
    for (const field of ["bottle", "beyond"]) setEnabled(control(field + "-field"), bottleGate);
  }

  function read() {
    return {
      status: control("status").value,
      vehicle: control("vehicle").valueAsNumber,
      time: control("time").valueAsNumber,
      bottle: control("bottle").valueAsNumber,
      bottleGate: control("gate").checked,
      fullyBeyond: control("beyond").checked,
      competition: control("competition").checked,
      construction: control("construction").checked
    };
  }

  row.addEventListener("change", refresh);
  find("runs").append(row);
  refresh();
  return { read, refresh };
});

function applyLevel() {
  const level = find("level").value;
  for (const id of ["target", "offset"]) find(id).step = levels[level].step;
  setEnabled(find("time-used-label"), level === "national");
}

function show(id, lines) {
  const text = lines.map(line => {
    const span = document.createElement("span");
    span.textContent = line;
    return span;
  });
  find(id).replaceChildren(...text);
}

function drawRoute(route, target) {
  const x = metres => 29 + 450 * metres / Math.max(route.line, route.reverse);
  const set = (name, prop, value) => find(name).setAttribute(prop, value);
  set("forward", "x2", x(route.reverse));
  set("back", "x1", x(route.reverse));
  set("back", "x2", x(target));
  set("back-label", "x", x(route.reverse));
  set("launch-marker", "cx", x(route.launch));
  set("launch-label", "x", x(route.launch));
  set("target-marker", "cx", x(target));
  set("target-label", "x", x(target));
  set("bottle-label", "x", x(route.line));
  for (const id of ["bottle-marker", "bottle-guide"]) {
    set(id, "x1", x(route.line));
    set(id, "x2", x(route.line));
  }
  set("target-guide", "x1", x(target));
  set("target-guide", "x2", x(target));
  find("plot-description").textContent =
    `The rear measurement point moves from zero to ${route.reverse.toFixed(3)} metres and returns to the ${target.toFixed(2)} metre target.`;
  find("route-plot").removeAttribute("hidden");
}

function reviewRoute() {
  if (!routeForm.checkValidity()) {
    find("route-plot").setAttribute("hidden", "");
    show("route-result", ["Use distances on the selected tournament’s grid."]);
    return;
  }
  const course = { level: find("level").value, target: number("target"),
    offset: number("offset"), time: number("target-time") };
  let route;
  try {
    route = planRoute(course, { reach: number("reach") / 100, diameter: number("diameter") / 100,
      clearance: number("clearance") / 100, slowTime: number("slow-time"), slowTravel: number("slow-travel") });
  } catch (error) {
    find("route-plot").setAttribute("hidden", "");
    show("route-result", [error.message]);
    return;
  }
  drawRoute(route, course.target);
  show("route-result", [
    `Bottle launch ${route.launch.toFixed(2)} m · First contact near rear point ${route.contact.toFixed(4)} m · Bottle Line ${route.line.toFixed(2)} m`,
    `Reverse at rear point ${route.reverse.toFixed(3)} m · Return ${route.returnTravel.toFixed(3)} m · Total ${route.totalTravel.toFixed(3)} m`,
    `Average speed needed ${route.meanSpeed.toFixed(3)} m/s across the whole timed run.`,
    `Outside the slow phases, average ${(Math.round(route.remainingSpeed * 1000 + 1e-9)/1000).toFixed(3)} m/s. Allow for ramps and pack sag.`
  ]);
}

function reviewScore() {
  if (!find("target-time").checkValidity()) {
    show("score-result", ["Enter a valid Target Time in the course form."]);
    return;
  }
  const meet = { level: find("level").value, targetTime: number("target-time"),
    opening: find("opening").value === "" ? 35 : number("opening"),
    timeUsed: number("time-used"), impounded: check("impounded"), kitPenalty: check("kit") };
  const result = compareRuns(runs[0].read(), runs[1].read(), meet);
  const details = result.scores.map((run, i) => {
    const gate = !Number.isFinite(run.vehicle) ? " · Failed or absent" :
      (!run.bottleGate ? " · 400 cm bottle substitute" : "");
    return `Run ${i + 1} · ${points(run.score)} points${gate}. Distance ${points(run.distance)} · Time ${points(run.time)} · Bottle bonus ${points(run.bottleBonus)} · Pusher bonus ${points(run.pusherBonus)} · Run penalties ${points(run.penalties)}.`;
  });
  const selection = result.decidingField ? `Scored run ${result.winner + 1}` : "Run scores and selection fields tied";
  const adjustments = meet.level === "national" ? ` · National time ${points(result.nationalBonus)}` : "";
  show("score-result", [...details, `${selection}${adjustments} · Impound penalty ${points(result.impoundPenalty)} · Final score ${points(result.final)}.`]);
}

routeForm.addEventListener("input", () => {
  find("route-plot").setAttribute("hidden", "");
  show("route-result", []);
});
routeForm.addEventListener("submit", event => { event.preventDefault(); reviewRoute(); });
scoreForm.addEventListener("submit", event => { event.preventDefault(); reviewScore(); });
find("level").addEventListener("change", () => {
  applyLevel();
  reviewRoute();
  if (scoreForm.checkValidity()) reviewScore();
});
find("target-time").addEventListener("change", () => {
  if (scoreForm.checkValidity()) reviewScore();
});
routeForm.addEventListener("reset", () => setTimeout(() => {
  applyLevel();
  reviewRoute();
  if (scoreForm.checkValidity()) reviewScore();
}));
scoreForm.addEventListener("reset", () => setTimeout(() => {
  runs.forEach(run => run.refresh());
  if (scoreForm.checkValidity()) reviewScore();
}));
applyLevel();
routeForm.hidden = false;
scoreForm.hidden = false;
reviewRoute();
reviewScore();
