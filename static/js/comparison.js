/* Version comparison diff filters */

document.addEventListener('DOMContentLoaded', () => {
  const tabs = document.querySelectorAll('[data-diff-filter]');
  const cards = document.querySelectorAll('.is-diff-card[data-change-type]');
  if (!tabs.length || !cards.length) return;

  tabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      tabs.forEach((t) => t.classList.remove('active'));
      tab.classList.add('active');
      const kind = tab.getAttribute('data-diff-filter');
      cards.forEach((card) => {
        card.style.display = kind === 'all' || card.getAttribute('data-change-type') === kind ? '' : 'none';
      });
    });
  });
});
