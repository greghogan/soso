// Classic script. Templates keep unselected pairs inert and preserve offline asset URLs.
(() => {
  const byId = id => document.getElementById(id);
  const station = byId('field-comparison');
  const menu = byId('field-pair');
  const stage = byId('field-stage');
  const result = byId('field-result');
  const buttons = station.querySelectorAll('[data-choice]');
  let answer, reason;

  function showPair() {
    const pair = byId('field-case-' + menu.value);
    answer = pair.dataset.answer;
    byId('field-question').textContent = pair.dataset.question;
    const content = pair.content.cloneNode(true);
    reason = content.querySelector('.field-reason');
    reason.remove();
    stage.replaceChildren(content);
    result.replaceChildren();
    buttons.forEach(button => button.setAttribute('aria-pressed', 'false'));
  }

  buttons.forEach(button => button.addEventListener('click', () => {
    const selected = button.dataset.choice;
    buttons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    const heading = document.createElement('strong');
    const finding = answer === 'unknown' ? 'The photos alone can’t decide.' : 'Photo ' + answer + '.';
    heading.textContent = (answer === selected ? 'Correct. ' : 'Look again. ') + finding;
    reason.hidden = false;
    result.replaceChildren(heading, reason);
  }));

  byId('field-next').addEventListener('click', () => {
    menu.selectedIndex = (menu.selectedIndex + 1) % menu.options.length;
    showPair();
    byId('field-question').focus();
  });
  menu.addEventListener('change', showPair);
  function restart() {
    menu.selectedIndex = 0;
    showPair();
  }
  byId('hide-answers').addEventListener('click', showPair);
  byId('reset-guide').addEventListener('click', restart);
  restart();
  station.hidden = false;
  byId('field-jump').hidden = false;
})();
