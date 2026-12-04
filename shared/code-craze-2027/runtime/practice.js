(() => {
  const get = (name) => document.getElementById(name);
  const round = get('round');
  const start = get('start');
  const form = get('quiz-form');
  const prompt = get('prompt');
  const snippet = get('snippet');
  const review = get('review');
  const status = get('status');
  const timer = get('remaining');
  const options = get('options');

  let questions = [];
  let responses = [];
  let index = 0;
  let cutoff = null;
  let interval;

  function append(parent, tag, text) {
    const item = document.createElement(tag);
    item.textContent = text;
    parent.append(item);
    return item;
  }

  function showQuestion() {
    const question = questions[index];
    status.textContent = 'Question ' + (index + 1) + ' of ' + questions.length + '.';
    prompt.textContent = question.prompt;
    snippet.textContent = question.code;
    snippet.hidden = !question.code;
    options.replaceChildren();
    for (const [i, choice] of question.options.entries()) {
      const label = append(options, 'label', '');
      const input = document.createElement('input');
      input.type = 'radio';
      input.name = 'response';
      input.value = i;
      input.required = true;
      label.append(input);
      append(label, 'span', choice);
    }
    options.querySelector('input').focus();
  }

  function finish(timedOut = false) {
    clearInterval(interval);
    start.disabled = false;
    round.disabled = false;
    get('untimed').disabled = false;
    form.hidden = true;
    timer.hidden = true;
    review.hidden = false;

    const score = questions.filter((question, i) => responses[i] === question.correct).length;
    status.textContent = (timedOut ? 'Time expired. ' : '') + score + ' / ' + questions.length + ' correct.';
    review.replaceChildren();
    append(review, 'h3', 'Review all responses');
    const list = append(review, 'ol', '');
    for (const [i, question] of questions.entries()) {
      const item = append(list, 'li', question.prompt);
      const answer = responses[i];
      const label = Number.isInteger(answer) ? question.options[answer] : 'Skipped';
      append(item, 'p', 'Your response · ' + label + '. Correct · ' + question.options[question.correct] + '.');
      append(item, 'p', question.feedback);
    }
  }

  function tick() {
    const seconds = Math.max(0, Math.ceil((cutoff - performance.now()) / 1000));
    timer.textContent = seconds + ' s remaining';
    if (seconds === 0) finish(true);
  }

  function respond(answer) {
    if (form.hidden) return;
    if (cutoff !== null && performance.now() >= cutoff) {
      finish(true);
      return;
    }
    responses.push(answer);
    index += 1;
    if (index === questions.length) finish();
    else showQuestion();
  }

  start.addEventListener('click', () => {
    questions = codeCrazePractice.rounds[round.value];
    responses = [];
    index = 0;
    review.hidden = true;
    form.hidden = false;
    const untimed = get('untimed').checked;
    start.disabled = true;
    round.disabled = true;
    get('untimed').disabled = true;
    timer.hidden = untimed;
    cutoff = null;
    if (!untimed) {
      cutoff = performance.now() + (round.value === 'rapid' ? 75_000 : 240_000);
      tick();
      interval = setInterval(tick, 250);
    }
    showQuestion();
  });

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const response = new FormData(form).get('response');
    if (response !== null) respond(Number(response));
  });
  get('skip-question').addEventListener('click', () => respond(null));

  const sequence = get('sequence');
  const traceStatus = get('trace-status');
  const traceRows = get('trace-rows');
  let stepIndex = 0;
  let total = 0n;

  function resetTrace() {
    stepIndex = 0;
    total = 0n;
    traceRows.replaceChildren();
    get('step').disabled = false;
    traceStatus.textContent = 'Before the first reading · total is 0.';
  }

  get('step').addEventListener('click', () => {
    const fields = sequence.value.split(',').map(value => value.trim());
    if (fields.length > 12 || fields.some(value => !/^[+-]?\d+$/.test(value))) {
      traceStatus.textContent = 'Enter 1–12 comma-separated integers to trace.';
      return;
    }
    const value = BigInt(fields[stepIndex]);
    const accepted = value >= 0n;
    if (accepted) total += value;
    const row = traceRows.insertRow();
    for (const entry of [String(value), accepted ? 'Add' : 'Skip', String(total)]) {
      append(row, 'td', entry);
    }
    stepIndex += 1;
    const done = stepIndex === fields.length;
    get('step').disabled = done;
    traceStatus.textContent = (done ? 'Trace complete' : 'Reading ' + stepIndex) + ' · total is ' + total + '.';
  });
  sequence.addEventListener('input', resetTrace);
  get('reset-trace').addEventListener('click', resetTrace);

  const threshold = get('threshold');
  const svgNamespace = 'http://www.w3.org/2000/svg';

  function svg(parent, tag, attributes, value = '') {
    const node = document.createElementNS(svgNamespace, tag);
    for (const [key, entry] of Object.entries(attributes)) node.setAttribute(key, entry);
    if (value) node.textContent = value;
    parent.append(node);
    return node;
  }

  function drawIris(value) {
    const plot = get('iris-plot');
    plot.replaceChildren();
    const graph = svg(plot, 'svg', {viewBox: '0 0 440 127'});
    const x = (length) => 108 + (length - 30) * 7.7;
    const y = [53, 88];
    for (const [i, label] of ['versicolor','virginica'].entries()) {
      svg(graph, 'line', {x1: x(30), y1: y[i], x2: x(70), y2: y[i], stroke: '#a6bbba'});
      svg(graph, 'text', {x: 99, y: y[i]+5, 'text-anchor': 'end', fill: '#284554', 'font-size': 15}, label);
    }
    for (const mark of [30,40,50,60,70]) {
      svg(graph, 'text', {x: x(mark), y: 114, 'text-anchor': 'middle', fill: '#284554', 'font-size': 13}, String(mark/10));
    }
    svg(graph, 'line', {x1: x(value), y1: 12, x2: x(value), y2: 99, stroke: '#8d4d20', 'stroke-width': 2, 'stroke-dasharray': '5 4'});

    const stacks = new Map();
    for (const [length, positive] of codeCrazePractice.iris) {
      const key = (positive ? 'v' : 's') + length;
      const level = stacks.get(key) || 0;
      const position = y[positive ? 1 : 0] - level * 11;
      stacks.set(key, level + 1);
      if (positive) {
        svg(graph, 'rect', {x: x(length)-4.5, y: position-4.5, width: 9, height: 9, stroke: '#8d4d20', fill: '#f1dfbc', 'stroke-width': 1.5});
      } else {
        svg(graph, 'circle', {cx: x(length), cy: position, r: 4.5, stroke: '#0f5f63', fill: '#d7ebe6', 'stroke-width': 1.5});
      }
    }
  }

  const percentage = (numerator, denominator) => denominator ? (100 * numerator / denominator).toFixed(1) + '%' : 'undefined';

  function updateIris() {
    const value = Number(threshold.value);
    const counts = {tp: 0, fp: 0, fn: 0, tn: 0};
    for (const [length, positive] of codeCrazePractice.iris) {
      const predicted = length >= value;
      counts[predicted ? (positive ? 'tp' : 'fp') : (positive ? 'fn' : 'tn')] += 1;
    }
    for (const [field, count] of Object.entries(counts)) get(field).textContent = count;
    const {tp, fp, fn, tn} = counts;
    get('threshold-value').textContent = (value / 10).toFixed(1) + ' cm';
    get('metric-status').textContent = 'Accuracy ' + percentage(tp + tn, tp + fp + fn + tn)
      + ' · precision ' + percentage(tp, tp + fp) + ' · recall ' + percentage(tp, tp + fn) + '.';
    drawIris(value);
  }
  threshold.addEventListener('input', updateIris);

  for (const task of codeCrazePractice.tasks) {
    const section = append(get('tasks'), 'section', '');
    append(section, 'h3', task.signature);
    append(section, 'p', task.description);
    const examples = append(section, 'ul', '');
    for (const [input, expected] of task.public) {
      append(examples, 'li', JSON.stringify(input) + ' → ' + JSON.stringify(expected));
    }
  }
  resetTrace();
  updateIris();
})();
