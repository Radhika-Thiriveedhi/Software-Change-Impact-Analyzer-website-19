/* Interactive Cytoscape.js Function-Level Call Graph (Zero innerHTML) */

document.addEventListener('DOMContentLoaded', () => {
  const container = document.getElementById('functionCyCanvas');
  if (!container || typeof cytoscape === 'undefined') return;

  const projectId = container.getAttribute('data-project-id');
  const fileSelect = document.getElementById('fnGraphFileSelect');
  const fitBtn = document.getElementById('fnGraphFitBtn');
  const inspectorEl = document.getElementById('fnInspectorPanel');
  let cyFn = null;

  const makeBox = (label, value, colCls = 'col-6') => {
    const col = document.createElement('div');
    col.className = colCls;
    const box = document.createElement('div');
    box.className = 'p-2 border rounded bg-light';
    const strong = document.createElement('strong');
    strong.textContent = `${label}: `;
    box.append(strong, document.createTextNode(String(value)));
    col.appendChild(box);
    return col;
  };

  const loadFunctionGraph = async () => {
    const focusFile = fileSelect ? fileSelect.value : '';
    const params = focusFile ? `?focus_file=${encodeURIComponent(focusFile)}` : '';
    const res = await fetch(`/api/graph/${projectId}/functions${params}`);
    const payload = await res.json();

    const nodes = (payload.elements && payload.elements.nodes) || [];
    const edges = (payload.elements && payload.elements.edges) || [];

    if (cyFn) cyFn.destroy();
    if (!nodes.length) {
      const msg = document.createElement('div');
      msg.className = 'd-flex h-100 align-items-center justify-content-center text-muted p-4';
      msg.textContent = 'No cross-function calls discovered for this filter.';
      container.replaceChildren(msg);
      return;
    }
    container.replaceChildren();

    cyFn = cytoscape({
      container,
      elements: { nodes, edges },
      style: window.ImpactGraphStyle,
      layout: { name: 'cose', padding: 36, animate: false },
    });

    cyFn.on('tap', 'node', (evt) => {
      const d = evt.target.data();
      if (!inspectorEl) return;
      const badge = document.createElement('span');
      badge.className = 'is-badge badge-high mb-2';
      badge.textContent = 'Function / Method';
      const title = document.createElement('h6');
      title.className = 'fw-bold is-mono mb-1';
      title.textContent = d.label || '';
      const sub = document.createElement('div');
      sub.className = 'small text-muted mb-3';
      sub.textContent = `${d.file_path} (line ${d.line_start})`;
      const row = document.createElement('div');
      row.className = 'row g-2 small';
      row.append(
        makeBox('Callers', d.fan_in),
        makeBox('Callees', d.fan_out),
        makeBox('Cyclomatic Complexity', d.complexity, 'col-12'),
      );
      inspectorEl.replaceChildren(badge, title, sub, row);
    });
  };

  if (fileSelect) fileSelect.addEventListener('change', loadFunctionGraph);
  if (fitBtn) fitBtn.addEventListener('click', () => cyFn && cyFn.fit(undefined, 36));

  loadFunctionGraph();
});
