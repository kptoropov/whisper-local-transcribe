(() => {
  const P = HTMLMediaElement.prototype;
  if (!window.__vtHooked) {
    const op = P.play;
    P.play = function () { this.muted = true; window.__vtLast = this; return op.call(this); };
    window.__vtHooked = true;
  }
  const chat = (document.querySelector('.MiddleHeader .ChatInfo .fullName, .MiddleHeader .title') || {}).innerText || '';
  const msgs = Array.from(document.querySelectorAll('.Message')).filter(m => m.querySelector('.Audio .toggle-play, .RoundVideo'));
  return JSON.stringify({ chat, items: msgs.map(m => ({ id: m.id, own: m.classList.contains('own'),
    kind: m.querySelector('.RoundVideo') ? 'round' : 'voice',
    date: m.closest('.message-date-group')?.querySelector('.sticky-date')?.innerText || '',
    time: (m.querySelector('.message-time')?.innerText || '').trim(),
    dur: (m.querySelector('.voice-duration, .message-media-duration')?.innerText || '').trim() })) });
})()
