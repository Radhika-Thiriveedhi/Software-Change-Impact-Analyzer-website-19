/* Interactive Cytoscape.js Function-Level Call Graph */

document.addEventListener('DOMContentLoaded', () => {
  const container = document.getElementById('functionCyCanvas');
  if (!container || typeof cytoscape === 'undefined') return;

  const projectId = container.getAttribute('data-project-id');
  const fileSelect = document.getElementById('fnGraphFileSelect');
  const fitBtn = document.getElementById('fnGraphFitBtn');
  const inspectorEl = document.getElementById('fnInspectorPanel');
  let cyFn = null;

  const loadFunctionGraph = async () => {
    const focusFile = fileSelect ? fileSelect.value : '';
    const params = focusFile ? `?focus_file=${encodeURIComponent(focusFile)}` : '';
    const res = await fetch(`/api/graph/${projectId}/functions${params}`);
    const payload = await res.json();

    const nodes = (payload.elements && payload.elements.nodes) || [];
    const edges = (payload.elements && payload.elements.edges) || [];

    if (cyFn) cyFn.destroy();
    if (!nodes.length) {
      container.innerHTML = '<div class="d-flex h-100 align-items-center justify-content-center text-muted p-4">No cross-function calls discovered for this filter.</div>';
      return;
    }
    container.innerHTML = '';

    cyFn = cytoscape({
      container,
      elements: { nodes, edges },
      style: window.ImpactGraphStyle,
      layout: { name: 'cose', padding: 36, animate: false },
    });

    cyFn.on('tap', 'node', (evt) => {
      const d = evt.target.data();
      if (inspectorEl) {
        inspectorEl.innerHTML = `
          <span class="is-badge badge-high mb-2">Function / Method</span>
          <h6 class="fw-bold is-mono mb-1">${d.label}</h6>
          <div class="small text-muted mb-3">${d.file_path} (line ${d.line_start})</div>
          <div class="row g-2 small">
            <div class="col-6"><div class="p-2 border rounded bg-light"><strong>Callers:</strong> ${d.fan_in}</div></div>
            <div class="col-6"><div class="p-2 border rounded bg-light"><strong>Callees:</strong> ${d.fan_out}</div></div>
            <div class="col-12"><div class="p-2 border rounded bg-light"><strong>Cyclomatic Complexity:</strong> ${d.complexity}</div></div>
          </div>
        `;
      }
    });
  };

  if (fileSelect) fileSelect.addEventListener('change', loadFunctionGraph);
  if (fitBtn) fitBtn.addEventListener('click', () => cyFn && cyFn.fit(undefined, 36));

  loadFunctionGraph();
});
