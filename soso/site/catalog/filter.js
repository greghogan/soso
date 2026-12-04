(() => {
  const filters = document.querySelector('.catalog-filters');
  const groups = Array.from(document.querySelectorAll('[data-catalog-division]'));
  const buttons = Array.from(filters.querySelectorAll('button[data-division]'));
  const input = document.getElementById('topic-search');
  const count = document.getElementById('event-count');
  const years = Array.from(document.querySelectorAll('[data-season]'));
  const primary = document.querySelector('[data-default-year]')?.dataset.defaultYear || groups[0].dataset.year;
  const sections = Array.from(document.querySelectorAll('.catalog-year'));
  const select = (year, division) => {
    const available = groups.filter(group => group.dataset.year === year);
    return available.find(group => group.dataset.catalogDivision === division) || available[0];
  };
  let active;
  const normalize = sosoSearch.normalize;
  const rows = groups.flatMap(group => {
    group.querySelector('.catalog-division-heading').classList.add('visually-hidden');
    return [...group.querySelectorAll('tbody tr')].map(row => {
      const title = row.querySelector('th a');
      return {row, group, title, topics: JSON.parse(row.dataset.topics), name: normalize(title.textContent)};
    });
  });

  function search() {
    const terms = normalize(input.value).trim().split(/\s+/);
    const matches = text => terms.every(term => text.includes(term));
    let visible = 0;
    for (const {row, group, title, topics, name} of rows) {
      if (group.hidden) continue;
      const match = matches(name) ? null : topics.find(([,topic]) => matches(name + ' ' + normalize(topic)));
      row.hidden = !match && !matches(name);
      if (!row.hidden) visible++;
      row.querySelector('.topic-match')?.remove();
      if (match) {
        const link = document.createElement('a');
        link.href = title.getAttribute('href').replace(/index\.html$/, '') + match[0];
        link.className = 'topic-match';
        link.textContent = match[1];
        title.after(link);
      }
    }
    for (const table of document.querySelectorAll('.event-table')) {
      table.hidden = !table.querySelector('tbody tr:not([hidden])');
      const heading = table.previousElementSibling;
      if (heading?.matches('.catalog-trials')) heading.hidden = table.hidden;
    }
    count.classList.toggle('visually-hidden', visible > 0);
    count.textContent = visible ? visible + (visible === 1 ? ' event' : ' events') :
      'No matching events. Try another word or division.';
  }
  function show(selected) {
    active = selected.dataset;
    for (const section of sections) {
      section.hidden = !section.contains(selected);
      section.querySelector('h2[id^="heading-year-"]')?.classList.add('visually-hidden');
    }
    for (const link of years) {
      if (link.dataset.season === active.year) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    for (const group of groups) group.hidden = group !== selected;
    for (const button of buttons) {
      const division = button.dataset.division;
      button.hidden = !groups.some(group => group.dataset.year === active.year &&
                                           group.dataset.catalogDivision === division);
      button.setAttribute('aria-pressed', String(division === active.catalogDivision));
    }
    search();
  }
  function restore() {
    const hash = location.hash.toLowerCase();
    const year = years.find(link => link.hash === hash)?.dataset.season || primary;
    show(groups.find(group => '#' + group.id === hash) || select(year, 'B'));
  }
  function navigate(selected) {
    const hash = '#' + selected.id;
    show(selected);
    sosoSearch.remember(hash);
  }
  for (const link of years) {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      navigate(select(link.dataset.season, active.catalogDivision));
    });
  }
  for (const button of buttons) {
    button.addEventListener('click', () => navigate(select(active.year, button.dataset.division)));
  }
  input.addEventListener('input', search);
  window.addEventListener('hashchange', restore);
  window.addEventListener('popstate', restore);
  window.addEventListener('pageshow', restore);
  filters.hidden = input.parentElement.hidden = false;
  restore();
})();
