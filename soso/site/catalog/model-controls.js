/* Offline model controls share keyboard focus, numeric bounds and reset behavior. */
(() => {
  for (const field of document.querySelectorAll('input[type="range"],input[type="number"]')) {
    const label = field.labels?.[0];
    if (!field.hasAttribute('aria-label') && !field.hasAttribute('aria-labelledby') && !label && field.title)
      field.setAttribute('aria-label', field.title);
    if (field.type === 'number') field.addEventListener('change', () => {
      if (!field.validity.rangeOverflow && !field.validity.rangeUnderflow) return;
      field.value = field.validity.rangeOverflow ? field.max : field.min;
      field.dispatchEvent(new Event('input', {bubbles:true}));
    }, true);
  }
  document.addEventListener('reset', event => {
    if (event.target instanceof HTMLFormElement)
      requestAnimationFrame(() => {
        if (!event.defaultPrevented)
          for (const field of event.target.querySelectorAll('input[type="range"],input[type="number"]'))
            field.dispatchEvent(new Event('input', {bubbles:true}));
      });
  });
})();
