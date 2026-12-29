/* ImpactScope global UI behaviors: mobile rail, project switcher, search filters */

document.addEventListener('DOMContentLoaded', () => {
  const sidebar = document.getElementById('isSidebar');
  const toggleBtn = document.getElementById('isMobileToggle');
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });
  }

  // Project context switcher dropdowns
  document.querySelectorAll('[data-project-switcher]').forEach((select) => {
    select.addEventListener('change', (e) => {
      const targetUrl = new URL(window.location.href);
      targetUrl.searchParams.set('project_id', e.target.value);
      targetUrl.searchParams.delete('file');
      window.location.href = targetUrl.toString();
    });
  });

  // Generic client-side table search filter (`data-table-filter="tableId"`)
  document.querySelectorAll('[data-table-filter]').forEach((input) => {
    const tableId = input.getAttribute('data-table-filter');
    const table = document.getElementById(tableId);
    if (!table) return;
    input.addEventListener('input', () => {
      const term = input.value.trim().toLowerCase();
      table.querySelectorAll('tbody tr').forEach((row) => {
        const text = row.textContent.toLowerCase();
        row.style.display = text.includes(term) ? '' : 'none';
      });
    });
  });
});
