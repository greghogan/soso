(function () {
  "use strict";

  function number(input, label) {
    if ((typeof input !== "number" && typeof input !== "string") ||
        (typeof input === "string" && !/^(?:\d+(?:\.\d*)?|\.\d+)$/.test(input.trim()))) {
      throw new RangeError("Enter " + label + ".");
    }
    const n = Number(input);
    if (!Number.isFinite(n)) throw new RangeError("Enter " + label + ".");
    return n;
  }

  function dimension(input, label) {
    const n = number(input, label);
    if (n < 0.1 || Math.abs(n * 10 - Math.round(n * 10)) > 1e-8) {
      throw new RangeError("Enter " + label + " in positive steps of 0.1 cm.");
    }
    return Math.round(n * 10);
  }

  function compute(input) {
    const target = number(input.target, "a target time");
    if (!Number.isInteger(target) || target < 30 || target > 60) {
      throw new RangeError("Target time must be a whole second from 30 through 60.");
    }
    const height = dimension(input.height, "height");
    const width = dimension(input.width, "width");
    const length = dimension(input.length, "length");
    const outcomes = ["crossed", "stopped", "left", "timeout"];
    const loops = ["none", "first", "later"];
    if (!outcomes.includes(input.outcome) || !loops.includes(input.loop)) {
      throw new RangeError("Choose a run ending and a loop outcome.");
    }
    const cutoff = target * 2;
    const elapsed = input.outcome === "timeout" ? cutoff : number(input.elapsed, "elapsed time");
    if (elapsed < 0 || elapsed > cutoff) {
      throw new RangeError("Timing ends by " + cutoff + " s. If the ball was still on the course then, choose timeout.");
    }
    if (typeof input.lift1 !== "boolean" || typeof input.lift2 !== "boolean") {
      throw new RangeError("Specify whether each type of elevator earned credit.");
    }
    const loopHeight = input.loop === "first" ? number(input.loopHeight, "measured loop height") : 0;
    if (input.loop === "first" && (loopHeight <= 0 || loopHeight > height / 10)) {
      throw new RangeError("Loop height must be positive and cannot exceed the measured device height.");
    }
    // Match the workbook's six-place guard before counting whole units.
    const wholeUnits = n => Math.floor(Math.round(n * 1e6) / 1e6);
    const bonus = input.outcome === "crossed" ? 5 * wholeUnits(Math.min(elapsed, target)) : 0;
    const penalty = input.outcome === "crossed" ? 5 * wholeUnits(Math.max(elapsed - target, 0)) : 0;
    const sizeTenths = 1700 - height - width - length;
    const time = bonus - penalty;
    const elevators = 50 * (Number(input.lift1) + Number(input.lift2));
    const loopPoints = input.loop === "first" ? 3 * wholeUnits(loopHeight) : 0;
    const oversized = height > 600 || width > 300 || length > 800;
    return {
      elapsed, size: sizeTenths / 10, bonus, penalty, time, elevators,
      loop: loopPoints, total: (sizeTenths + 10 * (time + elevators + loopPoints)) / 10,
      oversized
    };
  }

  const baseline = Object.freeze({
    target: "45", elapsed: "45.20", height: "54.0", width: "28.0", length: "74.0",
    outcome: "crossed", lift1: false, lift2: false, loop: "none", loopHeight: ""
  });
  const examples = Object.freeze({
    finish: {
      input: {...baseline, elapsed: ""},
      prompt: "At a 45 s target, the front of the ball reaches Finish at 45.80 s. The trailing edge clears it at 46.12 s. Choose which time counts, enter it, and calculate. Then try the other reading to see the difference."
    },
    retry: {
      input: {...baseline, lift1: true, loop: "later", loopHeight: "18.9"},
      prompt: "A Type 1 lift hands off successfully. On its first try at an 18.9 cm loop, the ball loses contact but keeps moving within the device. A later pass succeeds. The ball finishes at 45.20 s. Predict the loop points and the total."
    },
    timeout: {
      input: {...baseline, outcome: "timeout", elapsed: "", lift1: true, loop: "first", loopHeight: "18.9"},
      prompt: "A Type 1 lift and the first attempt at an 18.9 cm loop both complete by 87 s. At 90 s the ball is still on the course. It only reaches Finish at 91 s. Predict which points survive the timeout."
    }
  });

  function pathTime(plan, drop) {
    if (![plan, drop].every(value => Number.isFinite(value) && value > 0)) {
      throw new RangeError("Use a positive path and drop.");
    }
    const speed = Math.sqrt(10 * 9.81 * drop / 7000);
    return {ideal: 2 * Math.hypot(plan, drop) / (1000 * speed),
      at30: plan / 300, at60: plan / 600};
  }

  if (typeof module !== "undefined" && module.exports) module.exports = {compute, baseline, examples, pathTime};

  if (typeof document === "undefined") return;
  const pathForm = document.getElementById("route-time");
  const pathOutput = document.getElementById("path-time");
  pathForm.addEventListener("submit", event => {
    event.preventDefault();
    const route = pathTime(document.getElementById("plan-mm").valueAsNumber,
      document.getElementById("drop-mm").valueAsNumber);
    pathOutput.textContent = `To finish in 30 s, average ${route.at30.toFixed(1)} cm/s along the horizontal path. For 60 s, average ${route.at60.toFixed(1)} cm/s. A uniform ideal slope would take ${route.ideal.toFixed(1)} s.`;
  });
  for (const event of ["input", "reset"]) pathForm.addEventListener(event, () => { pathOutput.textContent = ""; });
  const form = document.getElementById("run-score");
  if (!form) return;
  const field = name => form.elements.namedItem(name);
  const status = document.getElementById("messages");
  const result = document.getElementById("result");
  const row = key => document.getElementById("score-" + key);
  const prompt = document.getElementById("example-text");
  const inputs = Object.keys(baseline);
  function showFields() {
    field("elapsed").disabled = field("outcome").value === "timeout";
    field("loopHeight").disabled = field("loop").value !== "first";
    document.getElementById("cutoff").textContent = field("elapsed").disabled
      ? "Timeout uses twice the target time." : "Use the time when the selected ending occurred.";
  }
  function clearScore() {
    status.textContent = "";
    result.hidden = true;
  }
  function load(input) {
    for (const key of inputs) {
      if (typeof input[key] === "boolean") field(key).checked = input[key];
      else field(key).value = input[key];
    }
    showFields();
    clearScore();
  }
  function setText(id, value) {
    document.getElementById(id).textContent = value;
  }

  form.addEventListener("change", () => { showFields(); clearScore(); });
  form.addEventListener("input", clearScore);
  form.addEventListener("submit", event => {
    event.preventDefault();
    clearScore();
    const input = Object.fromEntries(inputs.map(k => [k, field(k).type === "checkbox" ? field(k).checked : field(k).value]));
    try {
      const score = compute(input);
      for (const key of ["size", "time", "elevators", "loop", "total"]) row(key).textContent = String(score[key]);
      setText("reason-time", input.outcome === "crossed"
        ? score.elapsed + " s to clear Finish: " + score.bonus + " bonus minus " + score.penalty + " penalty."
        : "Timing ended at " + score.elapsed + " s without a full crossing.");
      setText("reason-loop", input.loop === "first"
        ? Math.floor(Number(input.loopHeight)) + " whole centimeters × 3."
        : input.loop === "later" ? "A later pass cannot earn loop points." : "No scored loop.");
      setText("reason-size", score.oversized ? "A measured dimension exceeds the event limit. Do not infer a tier from this figure." : "");
      result.hidden = false;
      status.textContent = "Raw run score: " + score.total + " points.";
    } catch (error) {
      status.textContent = error.message;
    }
  });
  for (const button of document.querySelectorAll("[data-example]")) {
    button.addEventListener("click", () => {
      const example = examples[button.dataset.example];
      load(example.input);
      prompt.textContent = example.prompt;
    });
  }
  document.getElementById("clear-example").addEventListener("click", () => {
    load(baseline);
    prompt.textContent = "Enter your own practice observations, or load an example.";
  });
  load(baseline);
})();
