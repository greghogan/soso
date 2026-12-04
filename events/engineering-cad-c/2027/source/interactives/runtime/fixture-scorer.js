(() => {
  const fixture = document.querySelector('#fixture');
  const form = document.querySelector('#score-form');
  const volumes = document.querySelector('#volume-fields');
  const coordinates = [...document.querySelectorAll('#center-fields input')];
  const result = document.querySelector('#result');
  const errors = document.querySelector('#errors');
  const key = document.querySelector('#key');
  const targets = document.querySelector('#targets');
  const format = (value, places) => value.toLocaleString('en-US', {
    minimumFractionDigits: places, maximumFractionDigits: places,
  });

  function table(headings, rows) {
    const output = document.createElement('table');
    const head = output.createTHead().insertRow();
    for (const title of headings) {
      const heading = document.createElement('th');
      heading.scope = 'col';
      heading.textContent = title;
      head.append(heading);
    }
    const body = output.createTBody();
    for (const [label, ...values] of rows) {
      const row = body.insertRow();
      const heading = document.createElement('th');
      heading.scope = 'row';
      heading.textContent = label;
      row.append(heading);
      for (const value of values) row.insertCell().textContent = value;
    }
    return output;
  }

  function clearFeedback() {
    result.textContent = 'Record the part volumes and all three coordinates to score this attempt.';
    errors.replaceChildren();
    key.open = false;
  }

  function showFixture() {
    form.reset();
    const reference = fixtureAnswers[fixture.value];
    volumes.replaceChildren();
    for (const [name] of reference.parts) {
      const label = document.createElement('label');
      label.textContent = name;
      const input = document.createElement('input');
      input.type = 'number';
      input.step = 'any';
      input.min = '0';
      input.required = true;
      label.append(input);
      volumes.append(label);
    }
    const rows = [
      ...reference.parts.map(([name, value]) => [name, format(value, 3) + ' mm³']),
      ...reference.center.map((value, index) => ['XYZ'[index], format(value, 4) + ' mm']),
    ];
    targets.replaceChildren(table(['Quantity', 'Target'], rows));
  }

  const relativeError = (value, target) => Math.abs((value - target) / target);
  const score = (error) => Math.max(0, 100 * (1 - error));
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const reference = fixtureAnswers[fixture.value];
    const volumeInputs = volumes.querySelectorAll('input');
    const partErrors = reference.parts.map(([, volume], index) => relativeError(volumeInputs[index].valueAsNumber, volume));
    const axisErrors = reference.center.map((component, index) => relativeError(coordinates[index].valueAsNumber, component));
    const assembly = score(axisErrors.reduce((sum, error) => sum + error, 0) / 3);
    const total = partErrors.reduce((sum, error) => sum + score(error), assembly);
    const max = (reference.parts.length + 1) * 100;
    result.textContent = format(total, 2) + ' / ' + max + ' practice points.';
    errors.replaceChildren(
      table(['Part', 'Error', 'Points'], reference.parts.map(([name], index) => {
        const error = partErrors[index];
        return [name, format(100 * error, 2) + '%', format(score(error), 2)];
      })),
      table(['Assembly', 'Error or points'], [
        ...axisErrors.map((error, index) => ['XYZ'[index] + ' component', format(100 * error, 2) + '%']),
        ['Assembly score', format(assembly, 2) + ' / 100'],
      ]),
    );
  });
  form.addEventListener('input', clearFeedback);
  form.addEventListener('reset', clearFeedback);
  fixture.addEventListener('change', showFixture);
  showFixture();
})();
