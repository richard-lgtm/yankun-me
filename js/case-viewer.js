  const viewer = document.querySelector('dialog');
  document.querySelectorAll('a.zoom').forEach(link => link.addEventListener('click', event => {
    if (!viewer.showModal || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const image = viewer.querySelector('img');
    image.alt = link.querySelector('img')?.alt || link.textContent;
    image.src = link.href;
    viewer.querySelector('.original').href = link.href;
    viewer.showModal();
  }));
  viewer.addEventListener('click', event => { if (event.target === viewer) viewer.close(); });
