/* Blast-radius Cytoscape preview on Change Impact Analysis page (Zero innerHTML) */

document.addEventListener('DOMContentLoaded', () => {
  const canvas = document.getElementById('impactCyCanvas');
  const payloadEl = document.getElementById('impactCytoscapePayload');
  if (canvas && payloadEl && typeof cytoscape !== 'undefined') {
    try {
      const payload = JSON.parse(payloadEl.textContent);
      const nodes = (payload.elements && payload.elements.nodes) || [];
      const edges = (payload.elements && payload.elements.edges) || [];
      if (nodes.length) {
        const cy = cytoscape({
          container: canvas,
          elements: { nodes, edges },
          style: window.ImpactGraphStyle,
          layout: { name: 'breadthfirst', directed: true, padding: 30, spacingFactor: 1.2 },
        });
        const fitBtn = document.getElementById('impactFitBtn');
        if (fitBtn) fitBtn.addEventListener('click', () => cy.fit(undefined, 30));
      } else {
        const msg = document.createElement('div');
        msg.className = 'd-flex h-100 align-items-center justify-content-center text-muted';
        msg.textContent = 'Select one or more modified Python modules to visualize downstream propagation.';
        canvas.replaceChildren(msg);
      }
    } catch (err) {
      console.warn('Impact graph render skipped:', err);
    }
  }
});
