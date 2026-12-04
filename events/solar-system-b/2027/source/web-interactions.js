(function(){'use strict';
const toggle=document.getElementById('navtoggle');if(toggle)toggle.addEventListener('click',()=>{const on=document.body.classList.toggle('navopen');toggle.setAttribute('aria-expanded',String(on));});
const search=document.getElementById('lesson-search'),status=document.getElementById('search-status');if(search)search.addEventListener('input',()=>{const q=search.value.toLowerCase().trim();let n=0;document.querySelectorAll('.sidebar .lesson-link').forEach(a=>{const article=document.getElementById(a.hash.slice(1));const match=!q||(article&&article.textContent.toLowerCase().includes(q));a.hidden=!match;if(match)n++;});document.querySelectorAll('.sidebar details').forEach(d=>{d.hidden=!Array.from(d.querySelectorAll('a')).some(a=>!a.hidden);if(q)d.open=true;});status.textContent=q?n+' matching lessons':'All lessons';});
document.querySelectorAll('.sidebar a').forEach(a=>a.addEventListener('click',()=>{document.body.classList.remove('navopen');if(toggle)toggle.setAttribute('aria-expanded','false');}));
function setText(id,t){const e=document.getElementById(id);if(e)e.textContent=t;}
function transit(){const input=document.getElementById('radius-ratio');if(!input)return;const r=Number(input.value),depth=r*r;setText('ratio-value',r.toFixed(2));setText('depth-value',(100*depth).toFixed(2)+'%');setText('radius-explain','A radius ratio of '+r.toFixed(2)+' blocks about '+(100*depth).toFixed(2)+'% of the star’s light in this simplified model.');document.getElementById('transit-planet').setAttribute('r',String(60*r));const y=160+depth*2200;document.getElementById('transit-curve').setAttribute('d','M 15 160 H 155 L 175 '+y+' H 325 L 345 160 H 485');setText('transit-bottom',(1-depth).toFixed(4));}
const ri=document.getElementById('radius-ratio');if(ri){ri.addEventListener('input',transit);transit();}
function flux(){const input=document.getElementById('distance-ratio');if(!input)return;const r=Number(input.value);setText('distance-value',r.toFixed(1)+' ×');setText('flux-value',(1/(r*r)).toFixed(3)+' ×');setText('temperature-value',(1/Math.sqrt(r)).toFixed(3)+' ×');document.getElementById('flux-planet').setAttribute('cx',String(70+r*70));setText('flux-explain','At '+r.toFixed(1)+' times the distance, flux is '+(1/(r*r)).toFixed(3)+' times as large. With unchanged albedo and emissivity, equilibrium temperature in kelvin is '+(1/Math.sqrt(r)).toFixed(3)+' times as large.');}
const di=document.getElementById('distance-ratio');if(di){di.addEventListener('input',flux);flux();}
function thermal(){const input=document.getElementById('temperature-ratio');if(!input)return;const k=Number(input.value);setText('thermal-value',k.toFixed(0)+' K');setText('power-value',Math.pow(k/300,4).toFixed(2)+' ×');setText('peak-value',(2898/k).toFixed(2)+' μm');}
const ti=document.getElementById('temperature-ratio');if(ti){ti.addEventListener('input',thermal);thermal();}
document.querySelectorAll('.reset-model').forEach(b=>b.addEventListener('click',()=>{b.closest('.lab').querySelectorAll('input').forEach(i=>{i.value=i.defaultValue;i.dispatchEvent(new Event('input'));});}));
const hide=document.getElementById('hide-answers');if(hide)hide.addEventListener('click',()=>document.querySelectorAll('.self-check details').forEach(d=>d.open=false));
})();

// The mean anomaly advances uniformly. Solve E - e sin E = M, then
// parameterize the ellipse about its center. Coordinates are in units of a.
// https://ssd.jpl.nasa.gov/planets/approx_pos.html (in-plane, here in radians)
function orbitPoint(e, phase) {
  const M = 2 * Math.PI * phase;
  let E = M;
  for (let i = 0; i < 10; i++) {
    const step = (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
    E -= step;
    if (Math.abs(step) < 1e-12) break;
  }
  const b = Math.sqrt(1 - e * e);
  const x = Math.cos(E), y = b * Math.sin(E);
  const distance = Math.hypot(x - e, y);
  // dE/dM = 1/(1 - e cos E). Differentiate (x,y) relative to circular speed.
  const speed = Math.hypot(Math.sin(E), b * Math.cos(E)) / (1 - e * x);
  return {x, y, distance, speed};
}

(function () {
  'use strict';
  const get = id => document.getElementById(id);
  const lab = get('orbit-lab');
  if (!lab) return;
  const shape = get('orbit-shape'), time = get('orbit-time');
  const radius = 157;
  const point = p => [200 + radius * p.x, 183 - radius * p.y];
  function drawOrbit() {
    const e = Number(shape.value);
    const star = 200 + radius * e;
    const sector = center => {
      const arc = Array.from({length: 101}, (_, i) => point(orbitPoint(e, center - .05 + i / 1000)));
      return 'M' + star + ' 183L' + arc.join(' ') + 'Z';
    };
    get('shape-value').value = e.toFixed(2);
    get('orbit-star').setAttribute('cx', star);
    get('orbit-path').setAttribute('ry', radius * Math.sqrt(1 - e * e));
    get('orbit-near').setAttribute('d', sector(0));
    get('orbit-far').setAttribute('d', sector(.5));
    get('near-label').textContent = e ? 'Near arc' : 'Right arc';
    get('far-label').textContent = e ? 'Far arc' : 'Left arc';
    get('orbit-ticks').innerHTML = Array.from({length: 20}, (_, i) => {
      const [x,y] = point(orbitPoint(e, i / 20));
      return '<circle cx="' + x + '" cy="' + y + '" r="2.4"/>';
    }).join('');
    drawPosition();
  }
  function drawPosition() {
    const e = Number(shape.value);
    const position = orbitPoint(e, Number(time.value) / 100);
    const [x, y] = point(position);
    get('time-value').value = time.value + '%';
    get('orbit-body').setAttribute('cx', x);
    get('orbit-body').setAttribute('cy', y);
    get('orbit-radius').setAttribute('d', 'M' + (200 + radius * e) + ' 183L' + x + ' ' + y);
    get('orbit-distance').textContent = position.distance.toFixed(2) + ' a';
    get('orbit-speed').textContent = position.speed.toFixed(2) + ' ×';
    const reading = e === 0
      ? 'The star is at the center. The two arcs have equal length and the speed stays constant.'
      : 'The star is at the right focus. The planet covers a longer arc on the near side because a shorter radius must sweep out the same area in the same time.';
    const summary = 'At ' + time.value + '% of the period, the distance is ' +
      position.distance.toFixed(2) + ' times the semimajor axis and the speed is ' +
      position.speed.toFixed(2) + ' times circular speed.';
    get('orbit-desc').textContent = reading + ' ' + summary;
    get('orbit-reading').textContent = reading;
  }
  get('orbit-step').addEventListener('click', () => {
    time.value = (Number(time.value) + 5) % 100;
    drawPosition();
  });
  time.addEventListener('input', drawPosition);
  shape.addEventListener('input', drawOrbit);
  drawOrbit();
  lab.hidden = false;
})();
