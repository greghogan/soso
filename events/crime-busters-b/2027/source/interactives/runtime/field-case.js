"use strict";

const duration = document.querySelector("#duration");
const clock = document.querySelector("#clock");
const toggle = document.querySelector("#clock-toggle");
const status = document.querySelector("#status");
const reveal = document.querySelector("#reveal");
const keys = document.querySelector("#keys");
const score = document.querySelector("#score");
const form = document.querySelector("#case");
const fields = [...document.querySelectorAll("[data-points]")];

let deadline = null;
let remaining = Number(duration.value);
let tick = null;

function renderTime() {
  const seconds = deadline === null ? remaining : Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
  clock.value = Number(duration.value) ? `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}` : "Untimed";
  if (seconds === 0 && deadline !== null) {
    remaining = 0;
    stopTimer();
    toggle.textContent = "Reset timer";
    status.textContent = "Time is up. Your responses are still available for scoring.";
  }
  return seconds;
}

function stopTimer() {
  clearInterval(tick);
  deadline = null;
}

duration.addEventListener("change", () => {
  stopTimer();
  remaining = Number(duration.value);
  toggle.disabled = !remaining;
  toggle.textContent = "Start timer";
  renderTime();
  status.textContent = remaining ? "Timer ready. Your responses are still available." : "Untimed case.";
});

toggle.addEventListener("click", () => {
  if (deadline !== null) {
    remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
    stopTimer();
    toggle.textContent = remaining ? "Resume timer" : "Reset timer";
    status.textContent = "Timer paused.";
  } else if (remaining === 0) {
    remaining = Number(duration.value);
    toggle.textContent = "Start timer";
    status.textContent = "Timer ready.";
  } else {
    deadline = Date.now() + remaining * 1000;
    tick = setInterval(renderTime, 250);
    toggle.textContent = "Pause timer";
    status.textContent = "Timer running.";
  }
  renderTime();
});

reveal.addEventListener("click", () => {
  if (deadline !== null) remaining = renderTime();
  stopTimer();
  toggle.textContent = remaining ? "Resume timer" : "Reset timer";
  keys.hidden = false;
  reveal.disabled = true;
  keys.querySelector("h3").focus();
  status.textContent = "Scoring key opened. Mark each section against the stated criteria.";
});

form.addEventListener("submit", event => event.preventDefault());
form.addEventListener("input", event => {
  if (!event.target.matches("[data-points]")) return;
  const total = fields.reduce((sum, field) => {
    const value = Number.isFinite(field.valueAsNumber) ? Math.trunc(field.valueAsNumber) : 0;
    return sum + Math.max(0, Math.min(Number(field.max), value));
  }, 0);
  score.value = total;
});
