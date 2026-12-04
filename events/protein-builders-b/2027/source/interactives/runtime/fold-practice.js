(() => {
  const get = (id) => document.getElementById(id);
  const caseSelect = get('case-select');
  const position = get('position-pick');
  const first = get('first');
  const sequence = get('sequence');
  const properties = get('properties');
  const sideA = get('side-a');
  const sideB = get('side-b');
  const spacingResult = get('spacing-result');
  const contactResult = get('contact-result');

  function item(parent, tag, content, className = '') {
    const element = document.createElement(tag);
    element.className = className;
    element.textContent = content;
    parent.append(element);
    return element;
  }

  function fill(select, entries) {
    select.replaceChildren();
    for (const [value, label] of entries) {
      const option = item(select, 'option', label);
      option.value = value;
    }
  }

  const current = () => foldPractice.cases[Number(caseSelect.value)];

  function showSequence() {
    sequence.replaceChildren();
    for (const [i, code] of current().sequence.entries()) {
      const row = item(sequence, 'li', '');
      item(row, 'span', String(i + 1), 'position');
      item(row, 'strong', code);
      if (properties.checked) item(row, 'span', foldPractice.profiles[code][2], 'property');
    }
  }

  const length = (value) => value.toLocaleString('en-US', {maximumFractionDigits: 3});
  function showSpacing() {
    const start = first.valueAsNumber;
    const count = current().sequence.length;
    const index = Number(position.value);
    const span = (count - 1) * 5;
    const end = start + span;
    spacingResult.textContent = 'Site ' + (index + 1) + ' · ' + length(start + index * 5)
      + ' cm. Center-to-center span ' + span + ' cm. Last site ' + length(end) + ' cm.'
      + (end > 100 ? ' The last center exceeds the 100 cm tie.' : ' The centers fit within the tie.');
  }

  function showCase() {
    const selected = current();
    get('context').textContent = selected.context;
    get('case-key').textContent = selected.key_text;
    get('fold-key').open = false;
    properties.checked = false;
    showSequence();
    const sites = selected.sequence.map((code, i) => [i, (i + 1) + ' · ' + code]);
    for (const chooser of [position, sideA, sideB]) fill(chooser, sites);
    sideB.selectedIndex = 1;
    first.value = selected.start;
    spacingResult.textContent = 'Choose any numbered site and check its position.';
    contactResult.textContent = 'Choose distinct residues and a type of interaction.';
  }

  fill(caseSelect, foldPractice.cases.map((entry, i) => [i, entry.name]));
  caseSelect.addEventListener('change', showCase);
  properties.addEventListener('change', showSequence);
  get('spacing').addEventListener('submit', (event) => {
    event.preventDefault();
    showSpacing();
  });

  get('contact-form').addEventListener('submit', (event) => {
    event.preventDefault();
    const a = Number(sideA.value);
    const b = Number(sideB.value);
    if (a === b) {
      contactResult.textContent = 'Choose two distinct positions.';
      return;
    }
    const codes = [current().sequence[a], current().sequence[b]];
    const families = codes.map((code) => foldPractice.profiles[code][2]);
    const names = codes[0] + (a + 1) + ' and ' + codes[1] + (b + 1);
    const kind = get('kind').value;
    let feedback;
    if (kind === 'ss') {
      feedback = codes.every((code) => code === 'Cys')
        ? 'Both positions have a thiol. Check sulfur-side orientation and an appropriate redox setting.'
        : 'A disulfide needs two Cys side chains. Check their identities.';
    } else if (kind === 'salt') {
      if (families.includes('Acidic') && families.includes('Basic')) {
        feedback = codes.includes('His')
          ? 'A possible opposite-charge pair if His is protonated. Check pH, neighbors and the relative positions.'
          : 'A plausible opposite-charge pair near neutral pH. Orient both charged groups toward one another.';
      } else {
        feedback = 'An opposite-charge pair needs a positive and a negative side chain in the stated setting.';
      }
    } else {
      feedback = families.every((family) => family === 'Nonpolar')
        ? 'Two nonpolar side chains can pack together. Check whether the given face favors nonpolar burial.'
        : 'These codes are outside the two clear nonpolar examples. Check the groups that would face the interface.';
    }
    contactResult.textContent = names + '. ' + feedback;
  });

  const pair = get('pair');
  fill(pair, foldPractice.lysozyme.map(({positions}, i) => [i, 'Cys' + positions.join('–Cys')]));
  function showMeasurement() {
    const {positions, alpha, sulfur, bond} = foldPractice.lysozyme[Number(pair.value)];
    get('measurement').open = false;
    get('steps').textContent = positions[1] - positions[0];
    get('alpha').textContent = alpha.toFixed(2) + ' Å';
    get('sulfur').textContent = sulfur.toFixed(2) + ' Å';
    get('bond').textContent = bond
      ? 'The deposit lists this pair as a covalent disulfide.'
      : 'The deposit assigns these cysteines to different disulfide partners.';
  }
  pair.addEventListener('change', showMeasurement);

  const phase = get('phase');
  const clock = get('clock');
  const run = get('run');
  const timerStatus = get('timer-status');
  let remaining = 30 * 60_000;
  let deadline = null;
  let ticker;

  function drawClock() {
    const seconds = Math.ceil(remaining / 1000);
    clock.textContent = Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
  }

  function stopClock() {
    clearInterval(ticker);
    deadline = null;
    run.textContent = remaining ? 'Start timer' : 'Restart timer';
  }

  function updateClock() {
    remaining = Math.max(0, deadline - performance.now());
    drawClock();
    if (remaining === 0) {
      stopClock();
      timerStatus.textContent = phase.value === '30' ? 'Modeling time ended. Set the model aside.' : 'Written time ended.';
    }
  }

  function resetClock() {
    remaining = Number(phase.value) * 60_000;
    stopClock();
    drawClock();
    timerStatus.textContent = 'Ready';
  }

  run.addEventListener('click', () => {
    if (deadline !== null) {
      updateClock();
      if (remaining) {
        stopClock();
        run.textContent = 'Resume timer';
        timerStatus.textContent = 'Paused';
      }
    } else {
      if (!remaining) resetClock();
      deadline = performance.now() + remaining;
      ticker = setInterval(updateClock, 200);
      run.textContent = 'Pause timer';
      timerStatus.textContent = 'Running';
    }
  });
  get('reset').addEventListener('click', resetClock);
  phase.addEventListener('change', resetClock);

  showCase();
  showMeasurement();
})();
