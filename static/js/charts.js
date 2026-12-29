/* Warm-palette SVG chart helpers (Strictly Zero Blue) */

window.ImpactCharts = {
  renderProjectMetricsBarChart(containerId, items) {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!items || !items.length) {
      el.innerHTML = '<p class="text-muted small mb-0">Scan a project to populate coupling &amp; risk bars.</p>';
      return;
    }

    const maxVal = Math.max(10, ...items.map((d) => Math.max(d.files || 0, d.deps || 0, 1)));
    const width = 560;
    const rowH = 38;
    const height = Math.max(140, items.length * rowH + 34);
    const labelW = 165;
    const barAreaW = width - labelW - 70;

    const rowsSvg = items
      .map((item, idx) => {
        const y = 26 + idx * rowH;
        const fileW = Math.max(4, Math.round(((item.files || 0) / maxVal) * barAreaW));
        const depW = Math.max(4, Math.round(((item.deps || 0) / maxVal) * barAreaW));
        const name = String(item.name || '').slice(0, 22);
        return `
          <g transform="translate(0, ${y})">
            <text x="0" y="12" fill="#1b1917" font-size="11.5" font-weight="600" font-family="Plus Jakarta Sans, sans-serif">${name}</text>
            <rect x="${labelW}" y="0" width="${fileW}" height="10" rx="3" fill="#2c5e44"></rect>
            <text x="${labelW + fileW + 6}" y="9" fill="#4b453d" font-size="10">${item.files} files</text>
            <rect x="${labelW}" y="13" width="${depW}" height="10" rx="3" fill="#b84a27"></rect>
            <text x="${labelW + depW + 6}" y="22" fill="#4b453d" font-size="10">${item.deps} deps · risk ${item.max_risk}</text>
          </g>
        `;
      })
      .join('');

    el.innerHTML = `
      <svg viewBox="0 0 ${width} ${height}" width="100%" role="img" aria-label="Project coupling overview">
        <g transform="translate(${labelW}, 6)">
          <rect x="0" y="0" width="10" height="10" rx="2" fill="#2c5e44"></rect>
          <text x="15" y="9" fill="#4b453d" font-size="10.5">Python Files</text>
          <rect x="105" y="0" width="10" height="10" rx="2" fill="#b84a27"></rect>
          <text x="120" y="9" fill="#4b453d" font-size="10.5">Local Dependencies</text>
        </g>
        ${rowsSvg}
      </svg>
    `;
  },

  renderRiskDonut(containerId, counts) {
    const el = document.getElementById(containerId);
    if (!el) return;
    const entries = [
      { label: 'Critical', count: counts.Critical || 0, color: '#9d2b2b' },
      { label: 'High', count: counts.High || 0, color: '#b84a27' },
      { label: 'Medium', count: counts.Medium || 0, color: '#a86414' },
      { label: 'Low', count: counts.Low || 0, color: '#2c5e44' },
    ];
    const total = entries.reduce((acc, e) => acc + e.count, 0);
    if (!total) {
      el.innerHTML = '<p class="text-muted small mb-0">No risk distribution data yet.</p>';
      return;
    }

    const bars = entries
      .map((entry) => {
        const pct = Math.round((entry.count / total) * 100);
        return `
          <div class="mb-2">
            <div class="d-flex justify-content-between small mb-1">
              <span class="fw-semibold">${entry.label}</span>
              <span class="text-muted">${entry.count} module(s) · ${pct}%</span>
            </div>
            <div class="is-risk-bar-track">
              <div class="is-risk-bar-fill" style="width:${pct}%;background:${entry.color};"></div>
            </div>
          </div>
        `;
      })
      .join('');

    el.innerHTML = `<div class="w-100">${bars}</div>`;
  },
};
