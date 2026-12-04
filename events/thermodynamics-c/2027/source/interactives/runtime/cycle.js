"use strict";

const form = document.querySelector("#controls");
const pressure = document.querySelector("#pressure");
const volume = document.querySelector("#volume");
const direction = document.querySelector("#direction");
const work = document.querySelector("#work");

function setText(id, value) {
  document.getElementById(id).textContent = value;
}

function setAttributes(id, attributes) {
  const element = document.getElementById(id);
  for (const [name, value] of Object.entries(attributes)) {
    element.setAttribute(name, value);
  }
}

function signedJoules(value) {
  return (value >= 0 ? "+" : "−") + Math.abs(value) + " J";
}

function update() {
  const upperPressure = Number(pressure.value);
  const rightVolume = Number(volume.value);
  const clockwise = direction.getAttribute("aria-pressed") === "false";
  const lowPressure = 100;
  const leftVolume = 2;
  const deltaVolume = rightVolume - leftVolume;

  const left = 136;
  const bottom = 250;
  const right = left + deltaVolume * 51;
  const top = bottom - (upperPressure - lowPressure);
  const width = right - left;
  const height = bottom - top;

  setText("pressure-value", upperPressure + " kPa");
  setText("volume-value", rightVolume + " L");
  setText("top-label", upperPressure);
  setText("right-label", rightVolume);
  setAttributes("top-label", {y: top + 9});
  setAttributes("right-label", {x: right});
  setAttributes("grid", {d: "M85 " + top + "H" + left + "M85 250H136M136 250V302M" + right + " 250V302"});
  setAttributes("work-area", {x: left, y: top, width, height});

  const legs = [
    ["top-leg", left + 0.22 * width, top, right - 0.22 * width, top],
    ["right-leg", right, top + 0.15 * height, right, bottom - 0.15 * height],
    ["bottom-leg", right - 0.22 * width, bottom, left + 0.22 * width, bottom],
    ["left-leg", left, bottom - 0.15 * height, left, top + 0.15 * height]
  ];
  for (const [id, x1, y1, x2, y2] of legs) {
    const path = clockwise ? [x1, y1, x2, y2] : [x2, y2, x1, y1];
    setAttributes(id, {d: "M" + path[0] + " " + path[1] + "L" + path[2] + " " + path[3]});
  }
  const expansionPressure = clockwise ? upperPressure : lowPressure;
  const compressionPressure = clockwise ? lowPressure : upperPressure;
  const expansion = expansionPressure * deltaVolume;
  const compression = -compressionPressure * deltaVolume;
  setText("expansion", signedJoules(expansion));
  setText("compression", signedJoules(compression));
  setText("net", signedJoules(expansion + compression));
  const rotation = clockwise ? "Clockwise" : "Counterclockwise";
  setText("sequence", rotation + ". Expansion at " + expansionPressure + " kPa, compression at " + compressionPressure + " kPa.");
  setText("diagram-description", rotation + ". Expand from " + leftVolume + " to " + rightVolume + " L at " + expansionPressure + " kPa and compress at " + compressionPressure + " kPa.");
}

form.addEventListener("input", update);
direction.addEventListener("click", () => {
  const wasReversed = direction.getAttribute("aria-pressed") === "true";
  direction.setAttribute("aria-pressed", String(!wasReversed));
  update();
});
form.addEventListener("reset", () => {
  direction.setAttribute("aria-pressed", "false");
  work.open = false;
  requestAnimationFrame(update);
});
update();
