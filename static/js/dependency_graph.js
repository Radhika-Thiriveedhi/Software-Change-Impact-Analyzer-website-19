/* Interactive Cytoscape.js Dependency Graph (Strictly Zero Blue Palette) */

window.ImpactGraphStyle = [
  {
    selector: 'node',
    style: {
      'background-color': '#5e574e',
      'border-color': '#1b1917',
      'border-width': 1.5,
      label: 'data(label)',
      color: '#1b1917',
      'font-family': 'Plus Jakarta Sans, sans-serif',
      'font-size': 11,
      'font-weight': 600,
      'text-valign': 'bottom',
      'text-margin-y': 6,
      'text-background-color': '#fbfaf7',
      'text-background-opacity': 0.85,
      'text-background-padding': 2,
      width: 'data(size)',
      height: 'data(size)',
    },
  },
  {
    selector: 'node.role-selected',
    style: {
      'background-color': '#b84a27',
      'border-color': '#6e230d',
      'border-width': 3.5,
      color: '#97391c',
      'font-weight': 700,
    },
  },
  {
    selector: 'node.role-direct',
    style: {
      'background-color': '#9d2b2b',
      'border-color': '#5e1414',
      'border-width': 2.5,
    },
  },
  {
    selector: 'node.role-indirect',
    style: {
      'background-color': '#a86414',
      'border-color': '#683c07',
      'border-width': 2,
    },
  },
  {
    selector: 'node.role-circular',
    style: {
      'background-color': '#9d2b2b',
      'border-color': '#1b1917',
      'border-width': 2.5,
      'border-style': 'dashed',
    },
  },
  {
    selector: 'node.role-hub',
    style: {
      'background-color': '#b84a27',
      'border-color': '#1b1917',
      'border-width': 2,
    },
  },
  {
    selector: 'node.role-dependency',
    style: {
      'background-color': '#2c5e44',
      'border-color': '#1a3b2a',
      'border-width': 2,
    },
  },
  {
    selector: 'node:selected',
    style: {
      'border-color': '#1b1917',
      'border-width': 4,
    },
  },
  {
    selector: 'edge',
    style: {
      width: 1.8,
      'line-color': '#8f8678',
      'target-arrow-color': '#8f8678',
      'target-arrow-shape': 'triangle',
      'curve-style': 'bezier',
      'arrow-scale': 0.9,
    },
  },
  {
    selector: 'edge.edge-direct',
    style: {
      width: 2.8,
      'line-color': '#9d2b2b',
      'target-arrow-color': '#9d2b2b',
    },
  },
  {
    selector: 'edge.edge-indirect',
    style: {
      width: 2.2,
      'line-color': '#a86414',
      'target-arrow-color': '#a86414',
      'line-style': 'dotted',
    },
  },
  {
    selector: 'edge.edge-circular',
    style: {
      width: 2.8,
      'line-color': '#9d2b2b',
      'target-arrow-color': '#9d2b2b',
      'line-style': 'dashed',
    },
  },
  {
    selector: '.faded',
    style: {
      opacity: 0.22,
    },
  },
];

document.addEventListener('DOMContentLoaded', () => {
  const container = document.getElementById('dependencyCyCanvas');
  if (!container || typeof cytoscape === 'undefined') return;

  const projectId = container.getAttribute('data-project-id');
  const neighborhoodMode = container.getAttribute('data-neighborhood') === '1';
  const defaultFocus = container.getAttribute('data-focus-file') || '';

  const filterSelect = document.getElementById('graphFilterSelect');
  const focusSelect = document.getElementById('graphFocusSelect');
  const layoutSelect = document.getElementById('graphLayoutSelect');
  const searchInput = document.getElementById('graphSearchInput');
  const fitBtn = document.getElementById('graphFitBtn');
  const pngBtn = document.getElementById('graphPngBtn');
  const inspectorEl = document.getElementById('graphNodeInspector');

  let cyInstance = null;

  const makeMetricCell = (label, value, colClass = 'col-6') => {
    const col = document.createElement('div');
    col.className = colClass;
    const box = document.createElement('div');
    box.className = 'p-2 border rounded bg-light';
    const strong = document.createElement('strong');
    strong.textContent = `${label}: `;
    box.append(strong, document.createTextNode(String(value)));
    col.appendChild(box);
    return col;
  };

  const renderInspector = (nodeData) => {
    if (!inspectorEl || !nodeData) return;
    const inspectUrl = `/analysis/file?project_id=${encodeURIComponent(projectId)}&file=${encodeURIComponent(nodeData.full_path)}`;
    const impactUrl = `/impact?project_id=${encodeURIComponent(projectId)}&file=${encodeURIComponent(nodeData.full_path)}`;

    const hdr = document.createElement('div');
    const badge = document.createElement('span');
    badge.className = 'is-badge badge-neutral mb-2';
    badge.textContent = nodeData.role || 'module';
    const title = document.createElement('h6');
    title.className = 'fw-bold mb-1 is-mono';
    title.style.wordBreak = 'break-all';
    title.textContent = nodeData.full_path || '';
    const sub = document.createElement('div');
    sub.className = 'small text-muted mb-3';
    const code = document.createElement('code');
    code.textContent = nodeData.module_name || '-';
    sub.append(document.createTextNode('Module: '), code);
    hdr.append(badge, title, sub);

    const grid = document.createElement('div');
    grid.className = 'row g-2 small';
    grid.append(
      makeMetricCell('Fan-In', nodeData.fan_in),
      makeMetricCell('Fan-Out', nodeData.fan_out),
      makeMetricCell('Functions', nodeData.function_count),
      makeMetricCell('Complexity', nodeData.complexity),
      makeMetricCell('Risk', `${nodeData.risk_score} (${nodeData.risk_level})`, 'col-12'),
    );

    const actions = document.createElement('div');
    actions.className = 'd-grid gap-2 mt-3';
    const aImpact = document.createElement('a');
    aImpact.href = impactUrl;
    aImpact.className = 'btn btn-sm btn-primary';
    aImpact.textContent = 'Simulate Impact From Here';
    const aInspect = document.createElement('a');
    aInspect.href = inspectUrl;
    aInspect.className = 'btn btn-sm btn-outline-stone';
    aInspect.textContent = 'Inspect File AST & Source';
    actions.append(aImpact, aInspect);

    inspectorEl.replaceChildren(hdr, grid, actions);
  };

  const runLayout = (name) => {
    if (!cyInstance) return;
    const opts = { name: name || 'cose', animate: true, animationDuration: 350, padding: 36 };
    if (name === 'breadthfirst') {
      opts.directed = true;
      opts.spacingFactor = 1.25;
    }
    cyInstance.layout(opts).run();
  };

  const loadGraph = async () => {
    const params = new URLSearchParams();
    if (filterSelect) params.set('filter', filterSelect.value);
    const focusVal = focusSelect ? focusSelect.value : defaultFocus;
    if (focusVal) params.set('focus_file', focusVal);
    if (neighborhoodMode && focusVal) params.set('neighborhood', '1');

    const res = await fetch(`/api/graph/${projectId}?${params.toString()}`);
    const payload = await res.json();

    if (cyInstance) cyInstance.destroy();

    const nodes = (payload.elements && payload.elements.nodes) || [];
    const edges = (payload.elements && payload.elements.edges) || [];

    if (!nodes.length) {
      const msg = document.createElement('div');
      msg.className = 'd-flex h-100 align-items-center justify-content-center text-muted p-4';
      msg.textContent = 'No modules match the active graph filter.';
      container.replaceChildren(msg);
      return;
    }
    container.replaceChildren();

    cyInstance = cytoscape({
      container,
      elements: { nodes, edges },
      style: window.ImpactGraphStyle,
      layout: { name: layoutSelect ? layoutSelect.value : 'cose', padding: 36, animate: false },
    });

    cyInstance.on('tap', 'node', (evt) => {
      const node = evt.target;
      cyInstance.elements().removeClass('faded');
      const neighborhood = node.closedNeighborhood();
      cyInstance.elements().not(neighborhood).addClass('faded');
      renderInspector(node.data());
    });

    cyInstance.on('tap', (evt) => {
      if (evt.target === cyInstance) {
        cyInstance.elements().removeClass('faded');
      }
    });

    // If focus file is selected, immediately show its metrics in inspector
    if (focusVal) {
      const targetNode = cyInstance.getElementById(focusVal);
      if (targetNode && targetNode.length) {
        renderInspector(targetNode.data());
      }
    }
  };

  if (filterSelect) filterSelect.addEventListener('change', loadGraph);
  if (focusSelect) focusSelect.addEventListener('change', loadGraph);
  if (layoutSelect) layoutSelect.addEventListener('change', () => runLayout(layoutSelect.value));
  if (fitBtn) fitBtn.addEventListener('click', () => cyInstance && cyInstance.fit(undefined, 36));
  if (pngBtn) {
    pngBtn.addEventListener('click', () => {
      if (!cyInstance) return;
      const uri = cyInstance.png({ full: true, bg: '#fbfaf7', scale: 2 });
      const link = document.createElement('a');
      link.href = uri;
      link.download = `impactscope_graph_${projectId}.png`;
      link.click();
    });
  }
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      if (!cyInstance) return;
      const q = searchInput.value.trim().toLowerCase();
      if (!q) {
        cyInstance.elements().removeClass('faded');
        return;
      }
      const matched = cyInstance.nodes().filter((n) => n.data('full_path').toLowerCase().includes(q));
      cyInstance.elements().addClass('faded');
      matched.closedNeighborhood().removeClass('faded');
    });
  }

  loadGraph();
});
