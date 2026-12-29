/* Dashboard chart initialization */

document.addEventListener('DOMContentLoaded', () => {
  const dataEl = document.getElementById('dashboardChartData');
  if (!dataEl || !window.ImpactCharts) return;
  try {
    const parsed = JSON.parse(dataEl.textContent);
    window.ImpactCharts.renderProjectMetricsBarChart('dashboardCouplingChart', parsed);
  } catch (err) {
    console.warn('Could not parse dashboard chart payload:', err);
  }
});
