/* Analysis page interactive filters and risk chart rendering */

document.addEventListener('DOMContentLoaded', () => {
  // Scope tabs on dependency_analysis.html
  const scopeButtons = document.querySelectorAll('[data-dep-scope]');
  const depTable = document.getElementById('dependenciesTable');
  if (scopeButtons.length && depTable) {
    scopeButtons.forEach((btn) => {
      btn.addEventListener('click', () => {
        scopeButtons.forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        const mode = btn.getAttribute('data-dep-scope');
        depTable.querySelectorAll('tbody tr').forEach((row) => {
          const rowKind = row.getAttribute('data-kind') || '';
          if (mode === 'all') {
            row.style.display = '';
          } else if (mode === 'circular') {
            row.style.display = row.getAttribute('data-circular') === '1' ? '' : 'none';
          } else {
            row.style.display = rowKind === mode ? '' : 'none';
          }
        });
      });
    });
  }

  // Risk distribution breakdown
  const riskPayloadEl = document.getElementById('riskDistributionData');
  if (riskPayloadEl && window.ImpactCharts) {
    try {
      const counts = JSON.parse(riskPayloadEl.textContent);
      window.ImpactCharts.renderRiskDonut('riskDistributionChart', counts);
    } catch (err) {
      console.warn('Risk distribution chart error:', err);
    }
  }
});
