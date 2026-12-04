(function () {
  'use strict';

  // Lengths in mm unless stated. See the guide's two-rail-loop derivation.
  const ball = 8, track = 80;
  function solve(spacing, release) {
    if (!Number.isFinite(spacing) || spacing < 0 || spacing > 12 ||
        !Number.isFinite(release) || release < 130 || release > 250) {
      throw new RangeError('Outside the loop model range');
    }
    const rho = Math.sqrt(ball ** 2 - (spacing / 2) ** 2);
    const R = track - rho;
    const kinetic = 0.5 + 0.2 * (ball / rho) ** 2; // K = kinetic * m * v^2
    const threshold = (2 + kinetic) * R;
    // Angle measured up from bottom. v^2/g = (release - R(1 - cos θ)) / kinetic.
    // The radial contact force reaches zero at v^2/(gR) + cos θ = 0.
    // Every allowed release is above R, so the ball always reaches the side.
    const reachesTop = release >= threshold;
    const angle = reachesTop ? Math.PI : Math.acos((1 - release / R) / (1 + kinetic));
    const rise = R * (1 - Math.cos(angle));
    const speed = Math.sqrt(9.81 * (release - rise) / (1000 * kinetic));
    return {spacing, release, rho, R, threshold, reachesTop, angle, rise, speed};
  }

  function section({spacing, rho}) {
    const center = 119 - rho * 6, half = spacing * 3;
    const supports = spacing === 0
      ? '<path d="M46 119H204" stroke="#102d3d" stroke-width="4"/><circle cx="125" cy="119" r="4" fill="#9b5916"/>'
      : [-half, half].map(dx => {
          const x = 125 + dx;
          return `<path d="M${x} 119v25" stroke="#102d3d" stroke-width="3"/>
            <circle cx="${x}" cy="119" r="3.5" fill="#9b5916"/>`;
        }).join('');
    return `<svg viewBox="0 0 250 154" aria-hidden="true">
      <circle cx="125" cy="${center}" r="48" stroke="#006d70" stroke-width="2" fill="#d2eae5"/>
      <path d="M125 ${center}V119M${125-half} 119H${125+half}" fill="none" stroke="#006d70" stroke-width="2" stroke-dasharray="4 2"/>
      <path d="M125 ${center}H185" stroke="#102d3d"/>
      <circle cx="125" cy="${center}" r="3" fill="#102d3d"/>
      <text x="190" y="${center+4}" font-size="12" fill="#102d3d">Center</text>
      <text x="118" y="${(center+119)/2+4}" text-anchor="end" fill="#00575b" font-size="12">ρ</text>
      ${supports}
    </svg>`;
  }

  function profile({R, release, threshold, angle, rise, speed, reachesTop}) {
    const baseline = 278, cx = 259, cy = baseline - R;
    const x = cx + R * Math.sin(angle), y = baseline - rise;
    function bar(center, height, name, color) {
      return `<rect x="${center-15}" y="${baseline-height}" width="30" height="${height}" fill="${color}"/>
        <text x="${center}" y="${baseline-height-8}" font-weight="700">${height.toFixed(2)}</text>
        <text x="${center}" y="300">${name}</text>`;
    }
    return `<svg viewBox="0 0 360 310" text-anchor="middle" font-size="13" fill="#102d3d" aria-hidden="true">
      <path d="M12 278H345" stroke="#6b858c" stroke-dasharray="3 3"/>
      ${bar(41,release,'Release','#102d3d')}
      ${bar(115,threshold,'Minimum','#006d70')}
      <circle cx="${cx}" cy="${cy}" r="${R}" fill="#eff6f5" stroke="#73868e" stroke-dasharray="4 4" stroke-width="2"/>
      <path d="M${cx} 278 A${R} ${R} 0 0 0 ${x} ${y}" stroke="#006d70" fill="none" stroke-width="5"/>
      <circle cx="${x}" cy="${y}" r="${ball}" fill="#d58c2c" stroke="#102d3d" stroke-width="1.75"/>
      <circle cx="${x}" cy="${y}" r="2" fill="#102d3d"/>
      <text x="${cx}" y="${cy - 7}">${reachesTop ? 'Top speed' : 'At separation'}</text>
      <text x="${cx}" y="${cy + 15}" font-weight="700" font-size="17">${speed.toFixed(3)} m/s</text>
      <text x="${cx}" y="300">Bottom</text>
      <text x="${cx}" y="109">Top</text>
      <text x="${cx}" y="42" font-size="12">Center path radius</text>
      <text x="${cx}" y="64" font-size="17" font-weight="700">${R.toFixed(2)} mm</text>
    </svg>`;
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = {solve, section, profile};
    return;
  }
  const el = id => document.getElementById(id);
  function update() {
    const m = solve(Number(el('spacing').value), Number(el('release').value));
    el('spacing-value').textContent = m.spacing + ' mm';
    el('release-value').textContent = m.release + ' mm';
    el('section').innerHTML = section(m);
    el('profile').innerHTML = profile(m);
    el('geometry').textContent = (m.spacing ? 'Two rails' : 'Smooth channel') +
      '. Rolling radius ρ is ' + m.rho.toFixed(2) + '\u00a0mm. The ball center follows a circle of radius ' + m.R.toFixed(2) + '\u00a0mm.';
    el('feedback').classList.toggle('short', !m.reachesTop);
    const result = m.reachesTop ? 'Reaches the top' :
      'Loses contact ' + (180 - m.angle * 180 / Math.PI).toFixed(1) + '° before the top';
    el('feedback').textContent = result + ' at ' + m.speed.toFixed(3) +
      ' m/s. The ideal minimum release height is ' + m.threshold.toFixed(2) + '\u00a0mm.';
  }
  el('lab').addEventListener('input', update);
  el('pair').addEventListener('click', () => { el('spacing').value = '10'; update(); });
  el('reset').addEventListener('click', () => {
    el('spacing').value = '0';
    el('release').value = '200';
    update();
  });
  update();
  el('lab').hidden = false;
})();
