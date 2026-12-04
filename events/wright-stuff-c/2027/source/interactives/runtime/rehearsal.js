"use strict";

const { flightScore, median, flightSetup } = WrightStuff;
const get = id => document.getElementById(id);
const number = id => get(id).valueAsNumber;
const checked = id => get(id).checked;
const fmt = (num, digits = 2) => Number(num.toFixed(digits)).toLocaleString("en-US", {maximumFractionDigits: digits});

function output(id, lines) {
  const spans = lines.map(line => {
    const span = document.createElement("span");
    span.textContent = line;
    return span;
  });
  get(id + "-result").replaceChildren(...spans);
}

function setup() {
  const settings = { ratio: number("ratio"), wind: number("wind"), backoff: number("backoff"),
    airframe: number("airframe"), motor: number("motor"), areaCm: number("area") };
  if (settings.backoff > settings.wind) {
    output("setup", ["Backoff must be no greater than the winding count."]);
    return;
  }
  const result = flightSetup(settings);
  const lines = [`Launch with ${fmt(result.turns)} motor turns · Wing loading ${fmt(result.loading)} g/dm².`];
  if (settings.airframe < 8) lines.push("The measured airframe is below 8.0 g.");
  if (settings.motor > 1.5) lines.push("The measured motor and attachments exceed 1.5 g.");
  output("setup", lines);
}

function mass() {
  const lines = ["A", "B"].map(id => {
    const budget = WrightStuff.massBudget(number("stick-" + id.toLowerCase()), number("other"));
    return "Stick " + id + " · " + fmt(budget.total, 3) + " g estimated airplane mass · " +
      (budget.shortfall > 0 ? fmt(budget.shortfall, 3) + " g below 8.0 g" : "meets the minimum on paper");
  });
  output("mass", lines);
}

function timing() {
  const ids = ["timer1", "timer2", "timer3"];
  const precision = Math.min(8, Math.max(...ids.map(id => get(id).value.split(".")[1]?.length ?? 0)));
  output("timing", [`Middle reading ${median(ids.map(number)).toFixed(precision)} s.`]);
}

function score() {
  const flights = ["first", "second"].map(which => ({
    seconds: get(which).value === "" ? null : number(which),
    construction: checked("build-" + which)
  }));
  const result = flightScore(flights, get("log").value, checked("competition"));
  if (result.status === "no-flight") {
    output("score", ["Enter at least one official time to calculate a score."]);
    return;
  }
  output("score", [
    `Tier ${result.tier} · Final score ${fmt(result.best, 6)} points.`,
    `Log factor ×${result.multiplier.toFixed(2)} · Other official score ${fmt(result.second, 6)} points for a tie.`
  ]);
}

for (const [id, review] of [["setup", setup], ["mass", mass], ["timing", timing], ["score", score]]) {
  const form = get(id);
  form.addEventListener("submit", event => { event.preventDefault(); review(); });
  form.addEventListener("input", () => output(id, []));
  form.addEventListener("reset", () => setTimeout(review));
  form.hidden = false;
  review();
}
