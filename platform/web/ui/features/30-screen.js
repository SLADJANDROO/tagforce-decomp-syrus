// Fullscreen for the game screen.
TF.add({ id: 'fullscreen', kind: 'button', quick: true, order: 30, icon: '⛶', label: 'Fullscreen', needs: 'running',
  hint: 'Show the game full screen', run() { $('stage').requestFullscreen(); } });
