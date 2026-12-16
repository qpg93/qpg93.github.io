// A visit is one column across the growth plots. All readings are visible without JS.
for (const record of document.querySelectorAll('[data-record]')) {
  const rows = [...record.querySelectorAll('.plot')].map(plot => [...plot.querySelectorAll('.sample')]);
  const headings = record.querySelectorAll('.visit-head span');
  let active = -1;
  function select(index) {
    if (active === index) return;
    active = index;
    rows.forEach(row => row.forEach((button, i) => button.setAttribute('aria-pressed', String(i === index))));
    headings.forEach((label, i) => label.classList.toggle('selected', i === index));
  }
  rows.forEach((row, r) => row.forEach((button, i) => {
    button.disabled = false;
    button.addEventListener('focus', () => select(i));
    button.addEventListener('click', () => select(i));
    button.addEventListener('pointerenter', () => select(i));
    button.addEventListener('keydown', event => {
      let target;
      switch (event.key) {
        case 'ArrowLeft': target = row[(i + row.length - 1) % row.length]; break;
        case 'ArrowRight': target = row[(i + 1) % row.length]; break;
        case 'ArrowUp': target = rows[r - 1]?.[i]; break;
        case 'ArrowDown': target = rows[r + 1]?.[i]; break;
        case 'Home': target = row[0]; break;
        case 'End': target = row[row.length - 1]; break;
        default: return;
      }
      if (target) {
        event.preventDefault();
        target.focus();
      }
    });
  }));
}
