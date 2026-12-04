'use strict';

const limits = {writer: 25 * 60, builder: 20 * 60};
const headings = {
  prepare: 'Facilitator setup',
  writer: 'Writer directions',
  builder: 'Builder handoff',
  score: 'Scoring key',
};
const sheet = document.querySelector('#sheet');
const selector = document.querySelector('#station');
const roleButtons = [...document.querySelectorAll('[data-role]')];
const sessions = new Map();
let role = 'prepare';

function newClock() {
  return {started: null, elapsed: 0, finished: false};
}

for (const station of stations) {
  selector.add(new Option(station.title + ' · ' + station.material, station.id));
  sessions.set(station.id, {
    clocks: {writer: newClock(), builder: newClock()},
    marks: new Set(),
    seconds: null,
    rank: '',
  });
}

function clone(id) {
  return document.getElementById(id).content.cloneNode(true);
}

function node(tag, text) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  return element;
}

function timeText(seconds) {
  return Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
}

function elapsed(clock, limit) {
  const currentRun = clock.started === null ? 0 : Date.now() - clock.started;
  return Math.min(limit * 1000, Math.max(0, clock.elapsed + currentRun));
}

function stopClock(clock, limit, finished) {
  clock.elapsed = elapsed(clock, limit);
  clock.started = null;
  clock.finished = finished;
}

function drawClock() {
  const container = sheet.querySelector('.clock');
  if (!container) return;
  const clock = sessions.get(selector.value).clocks[role];
  const limit = limits[role];
  const remaining = limit * 1000 - elapsed(clock, limit);
  if (remaining === 0 && !clock.finished) stopClock(clock, limit, true);

  const running = clock.started !== null;
  const spent = clock.elapsed > 0;
  const status = remaining === 0 ? 'Time called' :
    clock.finished ? 'Finished' : running ? 'Running' : spent ? 'Paused' : 'Ready';
  const output = container.querySelector('output');
  const display = clock.finished ? timeText(Math.ceil(elapsed(clock, limit) / 1000)) : timeText(Math.ceil(remaining / 1000));
  if (output.value !== display) output.value = display;
  output.setAttribute('aria-label', clock.finished ? 'Elapsed time' : 'Time remaining');
  const statusNode = container.querySelector('[data-clock-status]');
  if (statusNode.textContent !== status) statusNode.textContent = status;
  const toggle = container.querySelector('[data-clock-toggle]');
  toggle.textContent = running ? 'Pause' : spent ? 'Resume' : 'Start';
  toggle.disabled = clock.finished;
  container.querySelector('[data-clock-stop]').disabled = clock.finished || (!running && !spent);
  container.querySelector('[data-clock-reset]').disabled = !running && !spent && !clock.finished;
}

function attachClock(content, session) {
  const clockSlot = content.querySelector('[data-clock]');
  clockSlot.append(clone('phase-clock'));
  const phase = role;
  const clock = session.clocks[phase];
  const limit = limits[phase];
  clockSlot.querySelector('[data-clock-toggle]').addEventListener('click', () => {
    if (clock.started === null) clock.started = Date.now();
    else stopClock(clock, limit, false);
    drawClock();
  });
  clockSlot.querySelector('[data-clock-stop]').addEventListener('click', () => {
    stopClock(clock, limit, true);
    drawClock();
  });
  clockSlot.querySelector('[data-clock-reset]').addEventListener('click', () => {
    Object.assign(clock, newClock());
    if (phase === 'builder') session.seconds = null;
    drawClock();
  });
}

function renderRubric(content, station, session) {
  content.querySelector('[data-rubric-intro]').textContent = station.rubricIntro;
  const rubric = content.querySelector('[data-rubric]');
  const points = content.querySelector('#points');
  const time = content.querySelector('#build-seconds');
  const rank = content.querySelector('#rank');
  const printRecord = content.querySelector('[data-print-record]');
  const builder = session.clocks.builder;
  const timeLimit = limits.builder;
  const buildMs = elapsed(builder, timeLimit);
  if (buildMs === timeLimit * 1000 && !builder.finished) stopClock(builder, timeLimit, true);
  if (session.seconds === null && builder.finished) time.value = Math.ceil(buildMs / 1000);
  else time.value = session.seconds ?? '';
  rank.value = session.rank;
  let total = 0;

  function updateScore() {
    points.value = session.marks.size + ' / ' + total + ' checks';
    const validTime = time.value !== '' && time.validity.valid;
    printRecord.textContent = 'Points ' + (session.marks.size || '___') + ' / ' + total +
      '     Build time ' + (validTime ? time.value + ' s' : '________ s') +
      '     Directions ' + (rank.value === '' ? '____________________' : rank.selectedOptions[0].textContent);
  }

  function markRow(criterion) {
    const id = total++;
    const label = node('label');
    const input = node('input');
    input.type = 'checkbox';
    input.checked = session.marks.has(id);
    input.addEventListener('change', () => {
      if (input.checked) session.marks.add(id);
      else session.marks.delete(id);
      updateScore();
    });
    label.append(input, criterion);
    return label;
  }

  for (const [part, criteria] of station.rubric) {
    const group = node('fieldset');
    group.append(node('legend', part), ...criteria.map(markRow));
    rubric.append(group);
  }

  time.addEventListener('input', () => {
    session.seconds = time.value !== '' && time.validity.valid ? time.value : null;
    updateScore();
  });
  rank.addEventListener('change', () => {
    session.rank = rank.value;
    updateScore();
  });
  content.querySelector('#clear-score').addEventListener('click', () => {
    session.marks.clear();
    for (const input of rubric.querySelectorAll('input')) input.checked = false;
    updateScore();
  });
  updateScore();
}

function show(advanceFocus = false) {
  const station = stations.find(item => item.id === selector.value);
  const session = sessions.get(station.id);
  const header = node('header');
  const title = node('h2', headings[role]);
  title.id = 'sheet-title';
  title.tabIndex = -1;
  header.append(title);
  if (role === 'prepare' || role === 'score') {
    header.append(node('p', station.title + ' · ' + (role === 'prepare' ? station.summary : station.material)));
  }
  const content = clone(role + '-sheet');
  const figure = content.querySelector('[data-figure]');
  if (figure) figure.append(clone(station.id + '-figure'));
  if (role === 'prepare') {
    content.querySelector('[data-kit]').append(...station.kit.map(item => node('li', item)));
    content.querySelector('[data-setup]').append(...station.setup.map(item => node('li', item)));
  }
  if (role === 'writer') {
    const lines = content.querySelector('.writing-lines');
    for (let row = 0; row < 26; row++) lines.append(node('div'));
  }
  if (role in limits) attachClock(content, session);
  if (role === 'score') renderRubric(content, station, session);
  selector.closest('label').hidden = role === 'builder' || role === 'writer';
  for (const control of roleButtons) control.setAttribute('aria-pressed', control.dataset.role === role);
  sheet.replaceChildren(header, content);
  drawClock();
  if (advanceFocus) title.focus();
}

selector.addEventListener('change', () => show());
for (const button of roleButtons) {
  button.addEventListener('click', () => {
    role = button.dataset.role;
    show(true);
  });
}
document.querySelector('#print').addEventListener('click', () => window.print());
show();
window.setInterval(drawClock, 250);
