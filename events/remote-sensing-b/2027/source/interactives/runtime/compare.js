'use strict';

(() => {
    const views = document.getElementById('views');
    const controls = document.getElementById('compare-controls');
    const boundary = document.getElementById('boundary');
    const markers = document.getElementById('show-markers');

    function updateComparison() {
        const percentage = Number(boundary.value);
        views.style.setProperty('--december', percentage + '%');
        const description = percentage === 0 ? 'January only' :
            percentage === 100 ? 'December only' : percentage + '% December on the left';
        boundary.setAttribute('aria-valuetext', description);
    }
    function setComparison(percentage) {
        boundary.value = String(percentage);
        updateComparison();
    }

    boundary.addEventListener('input', updateComparison);
    document.getElementById('all-january').addEventListener('click', () => setComparison(0));
    document.getElementById('all-december').addEventListener('click', () => setComparison(100));
    markers.addEventListener('change', () => views.classList.toggle('marked', markers.checked));
    views.classList.add('overlay');
    controls.hidden = false;
    updateComparison();
})();
