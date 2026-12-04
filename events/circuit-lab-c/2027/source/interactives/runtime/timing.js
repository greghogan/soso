"use strict";

const get = (id) => document.getElementById(id);
const controlIds = ["edge", "direct", "inverted", "sample"];
const svg = get("timeline");
const start = 6;
const end = 29;
const switchTime = 10;
const orDelay = 1;
const clockDelay = 2;
const x = (time) => 116 + (time - start) * 23;
const levelAt = (trace, time) => trace.events.reduce(
  (level, [at, next]) => time >= at ? next : level, trace.initial
);
const transition = (name, initial, time) => ({ name, initial, events: [[time, 1 - initial]] });

function orTrace(direct, inverted) {
  const arrivals = [...new Set([direct.events[0][0], inverted.events[0][0]])].sort((a, b) => a - b);
  const trace = { name: "OR to D", initial: 1, events: [] };
  let previous = trace.initial;
  for (const time of arrivals) {
    const state = levelAt(direct, time) | levelAt(inverted, time);
    if (state !== previous) trace.events.push([time + orDelay, state]);
    previous = state;
  }
  return trace;
}

function shape(tag, attributes, value = "") {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [key, setting] of Object.entries(attributes)) node.setAttribute(key, setting);
  node.textContent = value;
  return node;
}

function chart(traces, edge, left, right) {
  const plot = shape("g", {});
  const guide = (time, className) => shape("line", {x1:x(time), x2:x(time), y1:9, y2:242, class:className});
  plot.append(shape("rect", {x:x(left), y:9, width:x(right)-x(left), height:233, class:"aperture"}));
  for (let time = 8; time <= 28; time += 4) {
    plot.append(guide(time, "gridline"), shape("text", {x:x(time), y:263, "text-anchor":"middle"}, time));
  }
  plot.append(shape("text", {x:652, y:263}, "ns"), guide(edge, "edge"));

  for (const [index, trace] of traces.entries()) {
    const center = 31 + 47 * index;
    const y = (level) => center + (level === 0 ? 11 : -11);
    plot.append(shape("text", {x:7, y:center+5}, trace.name));
    let points = `M${x(start)} ${y(trace.initial)}`;
    for (const [time, level] of trace.events) {
      points += `H${x(time)}`;
      if (level === "?") {
        plot.append(shape("line", {x1:x(time), x2:x(end), y1:center, y2:center, class:"uncertain"}));
        plot.append(shape("text", {x:x(time)+4, y:center-7}, "?"));
      } else {
        points += `V${y(level)}`;
      }
    }
    if (trace.events.at(-1)?.[1] !== "?") points += `H${x(end)}`;
    plot.append(shape("path", {d:points, class:index >= 3 ? "wave main-wave" : "wave"}));
  }
  svg.querySelector("g")?.remove();
  svg.append(plot);
}

function eventRows(traces) {
  const rows = traces.map((trace) => {
    const row = document.createElement("tr");
    const name = document.createElement("th");
    name.scope = "row";
    name.textContent = trace.name;
    row.append(name);
    const transitions = trace.events.map(([time, level]) =>
      `${time} ns → ${level === "?" ? "indeterminate" : level}`
    );
    for (const value of [trace.initial, transitions.join("; ") || "No change"]) {
      row.insertCell().textContent = value;
    }
    return row;
  });
  get("events").replaceChildren(...rows);
}

function render() {
  const initial = Number(get("edge").value === "fall");
  const [directDelay, invertDelay, sample] = controlIds.slice(1).map((id) => Number(get(id).value));
  controlIds.slice(1).forEach((id) => {
    const time = get(id).value + " ns";
    get(id + "-value").textContent = time;
    get(id).setAttribute("aria-valuetext", time);
  });
  const input = transition("A", initial, switchTime);
  const direct = transition("Buffer", initial, switchTime + directDelay);
  const inverted = transition("Inverter", 1 - initial, switchTime + invertDelay);
  const data = orTrace(direct, inverted);
  const left = sample - 2;
  const right = sample + 1;
  const violation = data.events.find(([time]) => left <= time && time <= right);
  const captured = levelAt(data, sample);
  const q = { name: "Q", initial: 1, events: [] };
  if (violation) q.events.push([sample, "?"]);
  else if (captured !== q.initial) q.events.push([sample + clockDelay, captured]);

  const pulse = data.events.length
    ? `D goes low from ${data.events[0][0]} to ${data.events[1][0]} ns.`
    : "D stays high.";
  const outcome = violation
    ? `Q is indeterminate. D changes at ${violation[0]} ns within the ${left}–${right} ns stable window.`
    : `Q is ${captured} by ${sample + clockDelay} ns. D holds ${captured} throughout the ${left}–${right} ns stable window.`;
  get("result").textContent = `${pulse} ${outcome}`;
  get("trace-summary").textContent = `${pulse} ${outcome} A table of all transitions follows.`;
  const traces = [input, direct, inverted, data, q];
  chart(traces, sample, left, right);
  eventRows(traces);
}

for (const id of controlIds) get(id).addEventListener("input", render);
get("reset").addEventListener("click", () => {
  const defaults = ["fall", "2", "7", "16"];
  controlIds.forEach((id, index) => { get(id).value = defaults[index]; });
  render();
});
render();
