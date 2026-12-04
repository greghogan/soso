"use strict";

const pointsLayer = document.getElementById("points");
const plotDescription = document.getElementById("plot-description");
const scatterLabel = document.getElementById("scatter");
const periods = document.querySelectorAll("input[name=period]");
const timeOfMaximum = 430.5; // JD - 2455000, Templeton et al. §3.

function showPeriod(period) {
  const bins = Array.from({length: 10}, () => []);
  const markers = document.createDocumentFragment();
  for (const [day, magnitude] of v1Observations) {
    const cycles = (day - timeOfMaximum) / period;
    const phase = cycles - Math.floor(cycles);
    bins[Math.floor(phase * bins.length)].push(magnitude);
    const marker = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    marker.setAttribute("cx", 60 + phase * 420);
    marker.setAttribute("cy", 24 + (magnitude - 17.5) * 112);
    marker.setAttribute("r", 3);
    markers.append(marker);
  }
  pointsLayer.replaceChildren(markers);

  let squaredError = 0;
  let measurements = 0;
  for (const bin of bins) {
    if (bin.length < 2) continue;
    const mean = bin.reduce((sum, value) => sum + value, 0) / bin.length;
    squaredError += bin.reduce((sum, value) => sum + (value - mean) ** 2, 0);
    measurements += bin.length;
  }
  const scatter = Math.sqrt(squaredError / measurements).toFixed(3);
  plotDescription.textContent = "152 brightness measurements folded on " + period + " days. Smaller magnitudes are brighter.";
  scatterLabel.textContent = period + " days gives " + scatter + " mag of within-bin scatter.";
}

for (const input of periods) {
  input.addEventListener("change", () => showPeriod(Number(input.value)));
}
showPeriod(Number(document.querySelector("input[name=period]:checked").value));
