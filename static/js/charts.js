/* Warm-palette SVG chart helpers using safe DOM APIs (Zero innerHTML, Strictly Zero Blue) */

window.ImpactCharts = {
  _svgEl(tag, attrs = {}, text = '') {
    const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, String(v)));
    if (text) node.textContent = text;
    return node;
  },

  _emptyMsg(el, text) {
    const p = document.createElement('p');
    p.className = 'text-muted small mb-0';
    p.textContent = text;
    el.replaceChildren(p);
  },

  renderProjectMetricsBarChart(containerId, items) {
    const el = document.getElementById(containerId);
    if (!el) return;
    if (!items || !items.length) {
      this._emptyMsg(el, 'Scan a project to populate coupling & risk bars.');
      return;
    }

    const maxVal = Math.max(10, ...items.map((d) => Math.max(d.files || 0, d.deps || 0, 1)));
    const width = 560;
    const rowH = 38;
    const height = Math.max(140, items.length * rowH + 34);
    const labelW = 165;
    const barAreaW = width - labelW - 70;

    const svg = this._svgEl('svg', {
      viewBox: `0 0 ${width} ${height}`,
      width: '100%',
      role: 'img',
      'aria-label': 'Project coupling overview',
    });

    const legend = this._svgEl('g', { transform: `translate(${labelW}, 6)` });
    legend.appendChild(this._svgEl('rect', { x: 0, y: 0, width: 10, height: 10, rx: 2, fill: '#2c5e44' }));
    legend.appendChild(this._svgEl('text', { x: 15, y: 9, fill: '#4b453d', 'font-size': 10.5 }, 'Python Files'));
    legend.appendChild(this._svgEl('rect', { x: 105, y: 0, width: 10, height: 10, rx: 2, fill: '#b84a27' }));
    legend.appendChild(this._svgEl('text', { x: 120, y: 9, fill: '#4b453d', 'font-size': 10.5 }, 'Local Dependencies'));
    svg.appendChild(legend);

    items.forEach((item, idx) => {
      const y = 26 + idx * rowH;
      const fileW = Math.max(4, Math.round(((item.files || 0) / maxVal) * barAreaW));
      const depW = Math.max(4, Math.round(((item.deps || 0) / maxVal) * barAreaW));
      const name = String(item.name || '').slice(0, 22);

      const g = this._svgEl('g', { transform: `translate(0, ${y})` });
      g.appendChild(this._svgEl('text', {
        x: 0, y: 12, fill: '#1b1917', 'font-size': 11.5, 'font-weight': 600,
        'font-family': 'Plus Jakarta Sans, sans-serif',
      }, name));
      g.appendChild(this._svgEl('rect', { x: labelW, y: 0, width: fileW, height: 10, rx: 3, fill: '#2c5e44' }));
      g.appendChild(this._svgEl('text', { x: labelW + fileW + 6, y: 9, fill: '#4b453d', 'font-size': 10 }, `${item.files} files`));
      g.appendChild(this._svgEl('rect', { x: labelW, y: 13, width: depW, height: 10, rx: 3, fill: '#b84a27' }));
      g.appendChild(this._svgEl('text', { x: labelW + depW + 6, y: 22, fill: '#4b453d', 'font-size': 10 }, `${item.deps} deps · risk ${item.max_risk}`));
      svg.appendChild(g);
    });

    el.replaceChildren(svg);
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
      this._emptyMsg(el, 'No risk distribution data yet.');
      return;
    }

    const wrap = document.createElement('div');
    wrap.className = 'w-100';
    entries.forEach((entry) => {
      const pct = Math.round((entry.count / total) * 100);
      const itemDiv = document.createElement('div');
      itemDiv.className = 'mb-2';

      const hdr = document.createElement('div');
      hdr.className = 'd-flex justify-content-between small mb-1';
      const lbl = document.createElement('span');
      lbl.className = 'fw-semibold';
      lbl.textContent = entry.label;
      const val = document.createElement('span');
      val.className = 'text-muted';
      val.textContent = `${entry.count} module(s) · ${pct}%`;
      hdr.append(lbl, val);

      const track = document.createElement('div');
      track.className = 'is-risk-bar-track';
      const fill = document.createElement('div');
      fill.className = 'is-risk-bar-fill';
      fill.style.width = `${pct}%`;
      fill.style.background = entry.color;
      track.appendChild(fill);

      itemDiv.append(hdr, track);
      wrap.appendChild(itemDiv);
    });

    el.replaceChildren(wrap);
  },
};
