'use strict';

const form = document.getElementById('parameters');
const solar = 1361 / 4;
const sigma = 5.670374419e-8;
const field = name => document.getElementById(name);

function update() {
    const albedo = field('albedo').valueAsNumber;
    const opacity = field('opacity').valueAsNumber;
    const absorbed = solar * (1 - albedo);
    const surfaceFlux = absorbed / (1 - opacity / 2);
    const direct = (1 - opacity) * surfaceFlux;
    const layer = opacity * surfaceFlux / 2;
    const temperature = (surfaceFlux / sigma) ** .25;

    field('albedo-value').value = albedo.toFixed(2);
    field('opacity-value').value = opacity.toFixed(2);
    for (const [id, value] of Object.entries({reflected:solar * albedo, absorbed, direct, layer})) {
        field(id).textContent = value.toFixed(1);
        field(id + '-bar').value = value;
    }
    field('surface').textContent = temperature.toFixed(1) + ' K';
    field('net').textContent = (Math.abs(absorbed - direct - layer) < .05 ?
        '0.0' : (absorbed - direct - layer).toFixed(1)) + ' W/m²';
}

form.addEventListener('input', update);
form.addEventListener('reset', () => requestAnimationFrame(update));
update();
