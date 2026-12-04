'use strict';

const score = document.getElementById('score');
const route = document.getElementById('route');
const brake = document.getElementById('brake');
const container = document.getElementById('runs');
const broken = document.getElementById('broken');
const plot = document.getElementById('route-plot');
const plotLimit = document.getElementById('plot-limit');
const template = document.getElementById('run');
const defaults = [
  { distance: '5.4', time: '7.20', gap: '' },
  { distance: '6.0', time: '7.90', gap: '52' },
];

const runs = defaults.map((values, index) => {
  const fragment = template.content.cloneNode(true);
  const fieldset = fragment.querySelector('fieldset');
  fieldset.querySelector('legend').textContent = 'Run ' + (index + 1);
  const fields = Object.fromEntries(['status', 'distance', 'time', 'gap', 'competition', 'construction'].map(name =>
    [name, fieldset.querySelector('[data-' + name + ']')]
  ));
  for (const [name, value] of Object.entries(values)) fields[name].defaultValue = value;
  container.append(fragment);
  return { fieldset, fields };
});

function output(form) {
  return document.getElementById(form.id + '-result');
}
function value(id) {
  return document.getElementById(id).valueAsNumber;
}
function checked(id) {
  return document.getElementById(id).checked;
}
function points(n) {
  return n.toFixed(2);
}
function show(form, lines) {
  output(form).replaceChildren(...lines.map(text => {
    const element = document.createElement('span');
    element.textContent = text;
    return element;
  }));
}

function sync() {
  runs.forEach(({ fieldset, fields }, index) => {
    fieldset.disabled = index === 1 && broken.checked;
    const failed = fieldset.disabled || fields.status.value === 'failed';
    for (const name of ['distance', 'time', 'gap']) fields[name].disabled = failed;
  });
}

for (const form of [score, route, brake]) {
  form.hidden = false;
  const clear = () => {
    output(form).textContent = '';
    if (form === route) {
      plot.setAttribute('hidden', '');
      plotLimit.hidden = true;
    }
  };
  form.addEventListener('input', clear);
  form.addEventListener('reset', () => {
    clear();
    if (form === score) setTimeout(sync, 0);
  });
}
score.addEventListener('input', sync);
sync();

score.addEventListener('submit', event => {
  event.preventDefault();
  const entries = runs.map(({ fields }) => ({
    failed: fields.status.value === 'failed',
    distance: fields.distance.valueAsNumber,
    time: fields.time.valueAsNumber,
    gap: fields.gap.value === '' ? null : fields.gap.valueAsNumber,
    competition: fields.competition.checked,
    construction: fields.construction.checked,
  }));
  const result = scoreMeet(entries, { kitIssue: checked('kit'), impounded: checked('impounded'), firstEggBroken: broken.checked });
  const runsText = result.runs.map((run, index) =>
    'Run ' + (index + 1) + ' ' + points(run.total) + ' · Distance ' + points(run.distancePoints) +
    ' · Time ' + points(run.time) + ' · Can ' + points(run.bonus) + ' · Penalties ' + run.penalties
  );
  const headline = 'Final score ' + points(result.finalScore) + ' · Run ' + (result.scored.index + 1) + ' selected' +
    (result.finalPenalty ? ' · Impound +' + result.finalPenalty : '');
  const extra = broken.checked ? ['Run 2 is failed because the egg broke during run 1.'] : [];
  show(score, [headline, ...runsText, ...extra]);
});

route.addEventListener('submit', event => {
  event.preventDefault();
  const length = value('target');
  const gap = value('gap');
  const ideal = canRoute(length, gap, value('wheelbase') / 1000, value('tip-offset') / 1000, value('track') / 1000);
  show(route, [
    'Egg tip at midfield ' + (100 * ideal.excursion).toFixed(1) + ' cm left · Radius ' + ideal.radius.toFixed(3) + ' m · Path ' + ideal.length.toFixed(3) + ' m',
    'Tip tangent ' + ideal.tangent.toFixed(2) + '° left + ' + ideal.correction.toFixed(2) + '° for the offset',
    'Aim chassis ' + ideal.launch.toFixed(2) + '° left · Steer front ' + ideal.steer.toFixed(2) + '° right',
    'Rear axle center radius ' + ideal.rearRadius.toFixed(3) + ' m · Travel ' + ideal.rearLength.toFixed(3) + ' m before allowing for braking',
    'Ideal rear wheel paths differ by ' + (100 * ideal.wheelDifference).toFixed(1) + ' cm. A locked axle can scrub.',
    'Ignoring the offset shifts the tip about ' + (100 * ideal.chordShift).toFixed(1) + ' cm sideways for the same turn.'
  ]);
  const y = metres => 151 - 116 * metres;
  const horizontal = 509;
  const positions = [...Array(41)].map((_, index) => {
    const fraction = index / 40;
    const fromCenter = (fraction - 0.5) * length;
    const elevation = ideal.excursion - ideal.radius + Math.sqrt(ideal.radius ** 2 - fromCenter ** 2);
    return (45 + horizontal * fraction).toFixed(1) + ',' + y(elevation).toFixed(1);
  });
  document.getElementById('trace').setAttribute('d', 'M' + positions.join(' L'));
  document.getElementById('inside-can').setAttribute('cy', y(1 - gap / 100 - 0.0375));
  plot.removeAttribute('hidden');
  plotLimit.hidden = false;
});

brake.addEventListener('submit', event => {
  event.preventDefault();
  const setting = brakeClearance(value('engage'), value('circumference'), value('pitch'));
  show(brake, ['About ' + setting.turns.toFixed(2) + ' wheel turns · ' + setting.travel.toFixed(2) + ' mm nut travel to engagement.']);
});
