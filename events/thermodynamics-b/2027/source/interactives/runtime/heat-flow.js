(function (root) {
  'use strict';
  const model = typeof module !== 'undefined' && module.exports ? require('./model.js') : root.ThermoModels;

  function sample(o, saved, minute) {
    if (!Number.isFinite(minute) || minute < 0 || minute > o.minutes) throw new RangeError('Outside heating time');
    const temperature = model.temperature(o, minute * 60);
    const lamp = Number(o.power);
    const room = Number(o.loss) * (o.room - temperature);
    const net = lamp + room;
    const rate = 60 * net / (418 + Number(o.extra));
    const difference = saved && minute <= saved.minutes ? temperature - model.temperature(saved, minute * 60) : null;
    return {minute, temperature, lamp, room, net, rate, difference};
  }

  function svg(o, saved, minute = Number(o.minutes)) {
    const h = model.heat(o), comp = saved ? model.heat(saved) : null;
    const temperatures = h.points.concat(comp ? comp.points : []).map(p => p.T);
    const high = Math.max(...temperatures, Number(o.room)), low = Math.min(...temperatures, Number(o.room));
    const step = high - low <= 8 ? 2 : high - low <= 20 ? 5 : high - low <= 40 ? 10 : 20;
    const maxT = Math.ceil((high + 0.5) / step) * step, minT = Math.floor((low - 0.5) / step) * step;
    const maxM = Math.max(Number(o.minutes), saved ? Number(saved.minutes) : 0);
    const x = m => 42 + m / maxM * 390, y = t => 195 - (t - minT) / (maxT - minT) * 155;
    const point = sample(o, saved, minute), cx = x(minute);
    const path = arr => arr.map((p,i) => (i ? 'L' : 'M') + x(p.t / 60).toFixed(2) + ' ' + y(p.T).toFixed(2)).join(' ');
    let a = `<svg xmlns="http://www.w3.org/2000/svg" class="diagram heat-chart" viewBox="0 0 455 246" role="img" aria-labelledby="h-title h-desc">
      <title id="h-title">Modeled temperature over time</title>
      <desc id="h-desc">Current curve starts at ${o.start} Celsius and reaches ${h.end.toFixed(2)} Celsius after ${o.minutes}\u00a0minutes.</desc>
      <g font-family="system-ui,sans-serif" font-size="14" fill="#102d3d">
      <text x="42" y="19">Temperature (°C)</text>
      <text x="237" y="241" text-anchor="middle">Heating time (min)</text>`;
    for (let t = minT; t <= maxT; t += step) {
      a += `<path d="M42 ${y(t)}H432" stroke="#cddedd"/><text x="34" y="${y(t)+5}" text-anchor="end">${t}</text>`;
    }
    for (let m = 0; m <= maxM; m++) {
      if (m === maxM || (m % 2 === 0 && m < maxM - 1)) a += `<text x="${x(m)}" y="216" text-anchor="middle">${m}</text>`;
    }
    a += `<path d="M42 40V195H432" fill="none" stroke="#526874"/>
      <path d="M42 ${y(o.room)}H432" stroke="#526874" stroke-width="1.8" stroke-dasharray="2 4"/>
      <path d="${path(h.points)}" fill="none" stroke="#006d70" stroke-width="3"/>
      <path d="M${cx} 40V195" stroke="#102d3d" stroke-width="1.4"/>`;
    if (comp) {
      a += `<path d="${path(comp.points)}" fill="none" stroke="#975914" stroke-width="2.5" stroke-dasharray="6 5"/>`;
      if (point.difference !== null) {
        a += `<rect x="${cx-5}" y="${y(point.temperature - point.difference)-5}" width="10" height="10" fill="white" stroke="#975914" stroke-width="2"/>`;
      }
    }
    return a + `<circle cx="${cx}" cy="${y(point.temperature)}" r="4.8" fill="#006d70" stroke="white" stroke-width="1.5"/></g></svg>`;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {svg, sample};
    return;
  }
  const $ = id => document.getElementById(id);
  const units = {power:' W', loss:' W/°C', extra:' J/°C', start:' °C', room:' °C', minutes:' min'};
  const values = () => Object.fromEntries(Object.keys(units).map(id => [id, Number($(id).value)]));
  const signed = (n, places) => {
    const value = Math.abs(n).toFixed(places);
    return (Number(value) === 0 ? '' : n < 0 ? '−' : '+') + value;
  };
  let saved = null;

  function inspect() {
    const o = values(), minute = Number($('probe').value);
    const p = sample(o, saved, minute);
    $('probe-out').textContent = minute + '\u00a0min · ' + p.temperature.toFixed(2) + '\u00a0°C';
    $('drawing').innerHTML = svg(o, saved, minute);
    // Common symmetric scale, at most 20 W from lamp and 20 W from room.
    for (const key of ['lamp', 'room', 'net']) {
      const bar = $(key + '-bar'), percent = p[key] * 50 / 40;
      bar.style.left = (50 + Math.min(0, percent)) + '%';
      bar.style.width = Math.abs(percent) + '%';
      bar.classList.toggle('out', p[key] < 0);
      $(key + '-w').textContent = signed(p[key], 2) + '\u00a0W';
    }
    let reading = 'At ' + minute + '\u00a0min the water is at ' + p.temperature.toFixed(2) +
      ' °C. Lamp ' + signed(p.lamp, 2) + '\u00a0W and room ' + signed(p.room, 2) +
      ' W give ' + signed(p.net, 2) + '\u00a0W net. The temperature changes at ' + signed(p.rate, 2) + '\u00a0°C/min.';
    if (saved) reading += p.difference === null ? ' The saved run has ended.' :
      ' Current minus saved at the same time is ' + signed(p.difference, 2) + '\u00a0°C.';
    if (Math.abs(p.room) >= .005) reading += p.room > 0
      ? ' The colder collector gains heat from the room.'
      : ' The warmer collector loses heat to the room.';
    $('reading').textContent = reading;
  }

  function update() {
    const o = values(), h = model.heat(o);
    for (const id of Object.keys(units)) $(id + '-out').textContent = o[id] + units[id];
    $('room-key').textContent = 'Room ' + o.room + '\u00a0°C';
    $('saved-key').hidden = !saved;
    $('key').hidden = $('balance').hidden = false;
    $('probe').max = o.minutes;
    inspect();
    $('end').textContent = h.end.toFixed(1) + '\u00a0°C';
    $('gain').textContent = signed(h.gain, 1) + '\u00a0°C';
    $('net').textContent = signed(h.netAtEnd, 1) + '\u00a0W';
    $('status').textContent = h.end >= 60
      ? 'This setting reaches at least 60°C in the model. Real evaporation, material limits and changing losses become important. Do not treat this as a safe test target.'
      : `At lamp-off, the model has put ${Math.round(h.waterEnergy)}\u00a0J of net energy into the water and ${Math.round(h.deviceEnergy)}\u00a0J into the extra heat capacity. These values can be negative during cooling.`;
    $('status').className = 'status' + (h.end >= 60 ? ' bad' : '');
    $('comparison').textContent = saved
      ? `Saved curve: ${saved.power}\u00a0W absorbed, ${saved.loss}\u00a0W/°C loss, ${saved.extra}\u00a0J/°C extra capacity, start ${saved.start}°C, room ${saved.room}°C, ${saved.minutes}\u00a0min.`
      : 'Save one curve, then change a single assumption.';
    $('clear').disabled = !saved;
  }
  $('probe').addEventListener('input', inspect);
  $('controls').addEventListener('input', update);
  $('reset-model').addEventListener('click', () => {
    $('controls').reset();
    $('probe').value = '5';
    saved = null;
    update();
  });
  $('save').addEventListener('click', () => { saved = values(); update(); });
  $('clear').addEventListener('click', () => { saved = null; update(); });
  update();
})(typeof globalThis !== 'undefined' ? globalThis : this);
