'use strict';
const form = document.getElementById('filters');
const {q, type, tier, illustrated} = form.elements;
const entries = Array.from(document.querySelectorAll('[data-entry]'));
const count = document.getElementById('count');
const normalize = (value) => value.toLowerCase().normalize('NFKD').replace(/\p{M}/gu, '').replace(/[‐‑–—]/g, '-');
for (const entry of entries) entry.searchText = normalize(entry.dataset.search);
function filter() {
  const terms = normalize(q.value).trim().split(/\s+/).filter(Boolean);
  let visible = 0;
  for (const entry of entries) {
    entry.hidden = (type.value !== '' && entry.dataset.type !== type.value &&
       !(type.value === 'rock' && entry.dataset.rockContext === '1')) ||
      (tier.value !== '' && entry.dataset.tier !== tier.value) ||
      (illustrated.checked && entry.dataset.illustrated !== '1') ||
      terms.some((term) => !entry.searchText.includes(term));
    if (!entry.hidden) visible += 1;
  }
  count.textContent = visible ? visible + ' of ' + entries.length + ' entries' : 'No matches. Try a shorter clue or clear a filter.';
}
form.addEventListener('input', filter);
form.addEventListener('submit', (event) => { event.preventDefault(); filter(); });
form.addEventListener('reset', () => setTimeout(filter, 0));
form.hidden = false;
filter();
