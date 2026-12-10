// Site-wide "Pause motion": stops CSS animation and every looping video, and
// remembers the choice for this viewer.
export function initMotionToggle() {
  const root = document.documentElement;
  const btn = document.querySelector<HTMLButtonElement>('[data-motion-toggle]');
  const apply = (off: boolean) => {
    root.dataset.motion = off ? 'off' : 'on';
    btn?.setAttribute('aria-pressed', String(off));
    if (btn) btn.textContent = off ? 'Motion paused' : 'Pause motion';
    if (off) document.querySelectorAll<HTMLVideoElement>('video[data-autoplay]').forEach((v) => v.pause());
  };
  apply(root.dataset.motion === 'off');
  btn?.addEventListener('click', () => {
    const off = root.dataset.motion !== 'off';
    apply(off);
    try {
      localStorage.setItem('lt-motion', off ? 'off' : 'on');
    } catch {}
  });
}
