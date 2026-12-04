'use strict';

(() => {
    const get = id => document.getElementById(id);
    const views = get('views');
    const boundary = get('boundary');
    const markers = get('show-markers');

    function updateComparison() {
        const percentage = Number(boundary.value);
        views.style.setProperty('--december', percentage + '%');
        const description = percentage === 0 ? 'January only' :
            percentage === 100 ? 'December only' : percentage + '% December on the left';
        boundary.setAttribute('aria-valuetext', description);
        for (const [button, value] of [['all-january', 0], ['both', 50], ['all-december', 100]]) {
            get(button).setAttribute('aria-pressed', String(percentage === value));
        }
    }
    function setComparison(percentage) {
        boundary.value = String(percentage);
        updateComparison();
    }

    // Each square is specified once in percent of the common USGS image width.
    // Position the outline on the overview and translate the original images
    // within equal square windows by the very same offsets.
    const sites = {
        bay: {x: 16, y: 39, width: 28, before: 'A green-blue bay and its eastern channel.',
            after: 'The same bay and channel appear tan.'},
        fields: {x: 56, y: 12, width: 30, before: 'A patchwork of fields west of Sacramento.',
            after: 'A broad pale strip extends south beside the fields.'},
        reservoir: {x: 89, y: 0, width: 11, before: 'A branching reservoir with broad pale margins.',
            after: 'Wider water-filled arms and narrower pale margins.'}
    };
    function inspect(key) {
        const site = sites[key];
        const plate = get('observations');
        plate.style.setProperty('--x', site.x + '%');
        plate.style.setProperty('--y', site.y + '%');
        plate.style.setProperty('--span', site.width + '%');
        plate.style.setProperty('--enlargement', (10000 / site.width) + '%');
        for (const name of Object.keys(sites)) {
            get(name).setAttribute('aria-pressed', String(key === name));
            get(name + '-question').hidden = key !== name;
        }
        get('earlier').alt = 'December. ' + site.before;
        get('later').alt = 'January. ' + site.after;
        get('extent').textContent = get(key).textContent + ' · Each view spans ' + site.width +
            '% of the valley image. North is up.';
    }

    boundary.addEventListener('input', updateComparison);
    get('all-january').addEventListener('click', () => setComparison(0));
    get('all-december').addEventListener('click', () => setComparison(100));
    get('both').addEventListener('click', () => setComparison(50));
    markers.addEventListener('change', () => views.classList.toggle('marked', markers.checked));
    for (const key of Object.keys(sites)) {
        get(key).addEventListener('click', () => inspect(key));
    }
    inspect('bay');
    updateComparison();
    views.classList.add('overlay');
    get('observations').classList.add('enhanced');
    for (const id of ['compare-controls', 'sites', 'marker-label']) get(id).hidden = false;
})();
