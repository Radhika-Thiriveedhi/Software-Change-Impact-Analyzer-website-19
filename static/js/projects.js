/* Project directory explorer interactions */

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.is-tree-folder').forEach((toggle) => {
    toggle.addEventListener('click', () => {
      const targetList = toggle.parentElement.querySelector(':scope > ul');
      if (targetList) {
        const hidden = targetList.style.display === 'none';
        targetList.style.display = hidden ? 'block' : 'none';
        const marker = toggle.querySelector('.tree-caret');
        if (marker) marker.textContent = hidden ? '▾' : '▸';
      }
    });
  });
});
