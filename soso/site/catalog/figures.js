// Use the guide's images and credited captions in place. Native links still
// work without dialog support, for modified clicks, and for original files.
(() => {
  'use strict';
  const toggle = document.getElementById('navtoggle');
  const contents = document.getElementById('contents');
  const header = document.querySelector('.topbar');
  if (toggle && contents && header) {
    function measureHeader() {
      document.body.style.setProperty('--header-height', header.offsetHeight + 'px');
    }
    measureHeader();
    if (window.ResizeObserver) new ResizeObserver(measureHeader).observe(header);
    function closeMenu() {
      document.body.classList.remove('navopen');
      toggle.setAttribute('aria-expanded', 'false');
    }
    toggle.addEventListener('click', () => {
      if (document.body.classList.contains('navopen')) {
        measureHeader();
        contents.querySelector('input')?.focus({preventScroll: true});
      }
    });
    document.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || !document.body.classList.contains('navopen')) return;
      if (!document.querySelector('dialog[open]')) {
        closeMenu();
        toggle.focus({preventScroll: true});
      }
      event.stopPropagation();
    }, true);
    document.addEventListener('focusin', event => {
      if (event.target !== toggle && !contents.contains(event.target) && !event.target.closest('dialog')) closeMenu();
    });
    document.addEventListener('pointerdown', event => {
      if (!toggle.contains(event.target) && !contents.contains(event.target) && !event.target.closest('dialog')) closeMenu();
    });
  }

  const figures = [...document.querySelectorAll('article.lesson figure')]
    .filter(figure => figure.querySelector('a.figure-enlarge img') && figure.querySelector('figcaption'));
  const tools = document.querySelector('.guide-tools');
  if (!figures.length || !tools || !window.HTMLDialogElement) return;
  const dialog = document.createElement('dialog');
  dialog.className = 'figure-viewer';
  dialog.setAttribute('aria-labelledby', 'figure-title');
  dialog.innerHTML = `
    <div class="viewer-bar">
      <h2 id="figure-title">Guide figures</h2>
      <button type="button" class="compare-toggle" aria-pressed="false">Compare</button>
      <button type="button" class="viewer-close" autofocus>Close</button>
    </div>
    <div class="viewer-panes"></div>`;
  document.body.append(dialog);
  const grid = dialog.querySelector('.viewer-panes');
  const compare = dialog.querySelector('.compare-toggle');
  dialog.querySelector('.viewer-close').onclick = () => dialog.close();

  function label(figure) {
    return figure.closest('.lesson')?.querySelector('h3').textContent ||
      figure.querySelector('figcaption strong').textContent;
  }

  function lessonLink(figure) {
    const id = figure.closest('.lesson').id;
    // The offline compiler attaches route information to existing links.
    const original = document.querySelector('.sidebar a[href="#' + CSS.escape(id) + '"]');
    const link = original ? original.cloneNode(false) : document.createElement('a');
    link.href = '#' + id;
    link.className = 'figure-lesson';
    link.hidden = false;
    link.textContent = 'View in lesson';
    link.addEventListener('click', () => {
      if (dialog.open) dialog.close();
      document.body.classList.remove('navopen');
      document.getElementById('navtoggle')?.setAttribute('aria-expanded','false');
      const target = document.getElementById(id);
      target.tabIndex = -1;
      target.focus({preventScroll:true});
    });
    return link;
  }

  function paint(figure, frame, caption) {
    const plate = (figure.querySelector('.annotated-image') || figure.querySelector('img')).cloneNode(true);
    for (const image of plate.matches('img') ? [plate] : plate.querySelectorAll('img')) {
      image.removeAttribute('style'); // Full field, including any lesson viewport margins.
      image.loading = 'eager';
    }
    frame.replaceChildren(plate);
    caption.replaceChildren(...figure.querySelector('figcaption').cloneNode(true).childNodes);
  }

  // Selection and zoom state belong to the pane, independent of layout.
  function selection(length) {
    let current = 0;
    let zoomed = false;
    return {
      select(n) {
        current = ((n % length) + length) % length;
        zoomed = false;
        return current;
      },
      get current() { return current; },
      get zoomed() { return zoomed; },
      zoom(active) { zoomed = active; }
    };
  }
  let collection;
  function pane(index, side) {
    const state = selection(collection.length);
    const panel = document.createElement('div');
    panel.className = 'figure-pane';
    panel.innerHTML = `
      <div class="figure-steps">
        <button type="button" aria-label="Previous figure">‹</button>
        <select></select>
        <button type="button" aria-label="Next figure">›</button>
      </div>
      <figure>
        <div class="figure-window" tabindex="0"></div>
        <figcaption aria-live="polite"></figcaption>
      </figure>
      <div class="figure-actions"><button type="button" aria-pressed="false">Zoom 2×</button>
        <a target="_blank" rel="noopener">Original image</a></div>`;
    const select = panel.querySelector('select');
    if (collection !== figures) {
      // Do not reveal the identification or let a student substitute one of
      // the two fixed photos mid-question.
      select.parentElement.hidden = true;
      const label = document.createElement('strong');
      side = collection[index % collection.length].querySelector('figcaption strong').textContent;
      label.textContent = 'Photo ' + side;
      panel.prepend(label);
    }
    const [prev,next,zoom] = panel.querySelectorAll('button');
    const windowFrame = panel.querySelector('.figure-window');
    const actions = panel.querySelector('.figure-actions');
    const original = actions.querySelector('a');
    select.setAttribute('aria-label','Choose figure ' + side);
    windowFrame.setAttribute('aria-label','Image ' + side + '. When enlarged, scroll to inspect details.');
    collection.forEach((figure, n) => select.add(new Option((n+1) + ' · ' + label(figure), n)));
    function enlarge(active) {
      state.zoom(active);
      windowFrame.classList.toggle('zoomed',state.zoomed);
      zoom.setAttribute('aria-pressed', String(active));
      zoom.textContent = active ? 'Fit image' : 'Zoom 2×';
      windowFrame.scrollTo(active ? windowFrame.clientWidth / 2 : 0,
                           active ? windowFrame.clientHeight / 2 : 0);
    }
    function show(n) {
      // A shorter figure must not pull the controls up when the reader has
      // scrolled down to the second pane. Keep only the space already in view.
      grid.style.minHeight = dialog.scrollTop > 0 && grid.children.length === 2
        ? Math.ceil(dialog.getBoundingClientRect().bottom - grid.getBoundingClientRect().top) + 'px'
        : '';
      select.selectedIndex = state.select(n);
      const item = collection[select.selectedIndex];
      enlarge(false);
      paint(item, windowFrame, panel.querySelector('figcaption'));
      original.href = item.querySelector('a').href;
      actions.querySelector('.figure-lesson')?.remove();
      if (item.closest('.lesson')) actions.append(lessonLink(item));
    }
    prev.onclick = () => show(state.current - 1);
    next.onclick = () => show(state.current + 1);
    select.onchange = () => show(select.selectedIndex);
    zoom.onclick = () => enlarge(!state.zoomed);
    grid.append(panel);
    show(index);
  }
  function setComparison(active) {
    grid.style.minHeight = '';
    compare.setAttribute('aria-pressed',String(active));
    compare.textContent = active ? 'Single view' : 'Compare';
    if (active) pane(grid.querySelector('select').selectedIndex + 1, 'B');
    else grid.lastElementChild.remove();
  }
  compare.onclick = () => setComparison(grid.children.length === 1);
  function open(index, items = figures) {
    collection = items;
    grid.replaceChildren();
    pane(index, 'A');
    compare.hidden = collection.length === 1 || items !== figures;
    compare.setAttribute('aria-pressed','false');
    compare.textContent = 'Compare';
    if (items !== figures) setComparison(true);
    dialog.showModal();
    dialog.scrollTop = 0;
  }
  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.ctrlKey || event.shiftKey || event.altKey || event.metaKey) return;
    const link = event.target.closest('a.figure-enlarge, a.diagram-link, a.field-view');
    if (!link) return;
    const items = link.matches('.field-view') ? [...link.closest('.field-views').querySelectorAll('figure')] : figures;
    const n = items.indexOf(link.closest('figure'));
    if (n < 0) return;
    event.preventDefault();
    open(n, items);
  });
  for (const link of tools.querySelectorAll('a[data-activity]')) {
    const section = document.getElementById(link.dataset.activity);
    if (section && !section.hidden) link.hidden = false;
  }
  const browse = document.createElement('button');
  browse.className = 'figure-button';
  browse.type = 'button';
  browse.textContent = 'Browse ' + figures.length + (figures.length === 1 ? ' figure' : ' figures');
  browse.setAttribute('aria-haspopup', 'dialog');
  browse.onclick = () => open(0);
  tools.append(browse);
  const sidebar = document.querySelector('.sidebar nav');
  if (sidebar) {
    const quick = browse.cloneNode(true);
    quick.onclick = browse.onclick;
    sidebar.prepend(quick);
  }

  // The opening is a visual index. Unlike a second lesson illustration it
  // lets readers page through the complete set and jump to the source lesson.
  const heading = tools.closest('.guide-heading');
  if (!heading) return;
  const index = document.createElement('div');
  index.className = 'figure-index';
  index.innerHTML = `
    <div class="figure-steps">
      <button type="button" aria-label="Previous preview">‹</button>
      <span aria-live="polite"></span>
      <button type="button" aria-label="Next preview">›</button>
    </div>
    <figure><button type="button" aria-label="Inspect this figure" aria-haspopup="dialog"></button>
    <figcaption></figcaption></figure>`;
  const [prev,next,inspect] = index.querySelectorAll('button');
  const previews = selection(figures.length);
  function preview(n) {
    const current = previews.select(n);
    const item = figures[current];
    index.querySelector('span').textContent = 'Figure ' + (current + 1) + ' of ' + figures.length;
    prev.hidden = next.hidden = figures.length < 2;
    paint(item, inspect, index.querySelector('figcaption'));
    index.querySelector('.figure-lesson')?.remove();
    index.append(lessonLink(item));
    browse.onclick = () => open(current);
  }
  prev.onclick = () => preview(previews.current - 1);
  next.onclick = () => preview(previews.current + 1);
  inspect.onclick = () => open(previews.current);
  document.getElementById('reset-guide')?.addEventListener('click', () => preview(0));
  preview(0);
  if (heading.querySelector('.opening-plate')) {
    const library = document.createElement('details');
    library.className = 'plate-library';
    const summary = document.createElement('summary');
    summary.textContent = 'Preview lesson figures';
    library.append(summary, index);
    tools.after(library);
  } else {
    tools.after(index);
  }
})();
