// Values are always visible. Selection links the evenly spaced labels to the time scale.
for (const chart of document.querySelectorAll('[data-chart]')) {
  const svg = chart.querySelector('.chart-svg');
  const buttons = [...chart.querySelectorAll('[data-chart-point]')];
  const points = [...chart.querySelectorAll('[data-chart-dot]')];
  if (!svg || !buttons.length || buttons.length !== points.length) continue;
  const positions = points.map(point => parseFloat(point.querySelector('.chart-halo').getAttribute('cx')));
  let active = -1;

  function select(index) {
    if (active === index) return;
    active = index;
    buttons.forEach((button, i) => {
      button.setAttribute('aria-pressed', String(i === index));
      points[i].classList.toggle('is-active', i === index);
    });
  }

  function locate(event) {
    const rect = svg.getBoundingClientRect();
    if (!rect.width) return;
    const x = 100 * (event.clientX - rect.left) / rect.width;
    select(positions.reduce((best, value, i) => Math.abs(value - x) < Math.abs(positions[best] - x) ? i : best, 0));
  }
  svg.addEventListener('pointermove', locate);
  svg.addEventListener('pointerdown', locate);
  buttons.forEach((button, index) => {
    button.disabled = false;
    button.addEventListener('click', () => select(index));
    button.addEventListener('focus', () => select(index));
    button.addEventListener('pointerenter', () => select(index));
    button.addEventListener('keydown', event => {
      const count = buttons.length;
      let next;
      if (event.key === 'ArrowRight') next = (index + 1) % count;
      if (event.key === 'ArrowLeft') next = (index + count - 1) % count;
      if (event.key === 'Home') next = 0;
      if (event.key === 'End') next = count - 1;
      if (next !== undefined) {
        event.preventDefault();
        buttons[next].focus();
      }
    });
  });
  select(buttons.length - 1);
}
