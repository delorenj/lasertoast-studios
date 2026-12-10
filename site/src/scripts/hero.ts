// The station ident: laser, toast, alien, doneness. Vanilla, no framework.

type Pt = { x: number; y: number };

const THRESHOLDS = [0, 160, 560, 1150]; // scorch length (toast-svg units) where each step starts
const PEG = 1700; // scorch length that pegs the gauge at the far end of the last step
const BREAD = ['var(--butter)', 'var(--toast)', 'var(--toast-dark)', 'var(--charcoal)'];

export function initHero() {
  const hero = document.querySelector<HTMLElement>('[data-hero]');
  if (!hero) return;
  const $ = <T extends Element>(sel: string) => hero.querySelector<T>(sel)!;

  const reduce =
    window.matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.dataset.motion === 'off';
  const beam = $<SVGSVGElement>('[data-beam]');
  const outer = $<SVGLineElement>('[data-beam-outer]');
  const core = $<SVGLineElement>('[data-beam-core]');
  const hit = $<SVGCircleElement>('[data-beam-hit]');
  const muzzle = $<SVGCircleElement>('[data-muzzle]');
  const wordmark = $<HTMLElement>('[data-wordmark]');
  const toastSvg = $<SVGSVGElement>('[data-toast-svg]');
  const scorch = $<SVGPathElement>('[data-scorch]');
  const bread = $<SVGRectElement>('[data-bread]');
  const meter = $<HTMLElement>('[data-meter]');
  const scale = [...meter.querySelectorAll<HTMLLIElement>('.meter-scale li')];
  const hint = $<HTMLElement>('[data-hint]');
  const cooked = $<HTMLElement>('[data-cooked]');
  const cut = $<HTMLElement>('[data-cut]');

  hero.classList.add('is-live');

  // ---------- clock ----------
  const clock = hero.querySelector<HTMLElement>('[data-clock]');
  const tick = () => {
    if (!clock) return;
    const d = new Date();
    clock.textContent = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
  };
  tick();
  setInterval(tick, 15_000);

  // ---------- geometry ----------
  const heroPt = (clientX: number, clientY: number): Pt => {
    const r = hero.getBoundingClientRect();
    return { x: clientX - r.left, y: clientY - r.top };
  };
  const muzzlePt = (): Pt => {
    const r = muzzle.getBoundingClientRect();
    return heroPt(r.left + r.width / 2, r.top + r.height / 2);
  };
  const toToast = (clientX: number, clientY: number): Pt | null => {
    const m = toastSvg.getScreenCTM();
    if (!m) return null;
    const p = new DOMPoint(clientX, clientY).matrixTransform(m.inverse());
    return { x: p.x, y: p.y };
  };
  const onToast = (p: Pt) => {
    // inside the slice silhouette (crown circles + body)
    const inCircle = (cx: number) => (p.x - cx) ** 2 + (p.y - 34) ** 2 <= 25 ** 2;
    return inCircle(31) || inCircle(69) || (p.x >= 14 && p.x <= 86 && p.y >= 34 && p.y <= 106);
  };

  // ---------- beam ----------
  let firing = false;
  let target: Pt = { x: 0, y: 0 };
  let targetClient: Pt = { x: 0, y: 0 };
  let last: Pt | null = null;
  let burnt = 0;
  let level = 0;
  let d = '';

  const drawBeam = () => {
    const m = muzzlePt();
    for (const l of [outer, core]) {
      l.setAttribute('x1', String(m.x));
      l.setAttribute('y1', String(m.y));
      l.setAttribute('x2', String(target.x));
      l.setAttribute('y2', String(target.y));
    }
    hit.setAttribute('cx', String(target.x));
    hit.setAttribute('cy', String(target.y));
    hit.setAttribute('r', firing ? String(6 + Math.random() * 4) : '0');
  };

  const sparkColors = ['var(--butter)', 'var(--laser)', 'var(--ink)', 'var(--slime)'];
  let sparkBudget = 0;
  const spark = () => {
    if (reduce || sparkBudget > 24) return;
    sparkBudget++;
    const s = document.createElement('span');
    s.className = 'spark';
    s.style.left = `${target.x - 4}px`;
    s.style.top = `${target.y - 4}px`;
    s.style.background = sparkColors[(Math.random() * sparkColors.length) | 0];
    s.style.setProperty('--dx', `${(Math.random() - 0.5) * 80}px`);
    s.style.setProperty('--dy', `${-Math.random() * 60 - 10}px`);
    hero.appendChild(s);
    setTimeout(() => {
      s.remove();
      sparkBudget--;
    }, 400);
  };

  // the gauge: each step is a quarter of the track, filled by scorch length within it
  const gauge = (b: number) => {
    const ends = [...THRESHOLDS, PEG];
    let i = 0;
    while (i < THRESHOLDS.length - 1 && b >= ends[i + 1]) i++;
    const k = Math.min(1, Math.max(0, (b - ends[i]) / (ends[i + 1] - ends[i])));
    return (i + k) / THRESHOLDS.length;
  };
  const setGauge = (b: number) => {
    const v = gauge(b);
    meter.style.setProperty('--meter', v.toFixed(4));
    meter.setAttribute('aria-valuenow', String(Math.round(v * 100)));
    meter.classList.toggle('is-pegged', v >= 1);
  };

  const setLevel = (n: number) => {
    if (n === level) return;
    level = n;
    scale.forEach((li, i) => li.classList.toggle('is-on', i === n));
    meter.setAttribute('aria-valuetext', scale[n]?.textContent?.trim() ?? '');
    bread.style.fill = BREAD[n];
    if (n === 3) {
      cooked.classList.add('is-on');
      hint.textContent = 'Well. You did that.';
    }
  };

  const burnAt = (clientX: number, clientY: number) => {
    const p = toToast(clientX, clientY);
    if (!p || !onToast(p)) {
      last = null;
      return;
    }
    if (last) {
      const seg = Math.hypot(p.x - last.x, p.y - last.y);
      if (seg < 1.2) return;
      d += ` L${p.x.toFixed(1)} ${p.y.toFixed(1)}`;
      burnt += seg;
    } else {
      d += ` M${p.x.toFixed(1)} ${p.y.toFixed(1)}`;
    }
    last = p;
    scorch.setAttribute('d', d);
    let n = 0;
    for (let i = 0; i < THRESHOLDS.length; i++) if (burnt >= THRESHOLDS[i]) n = i;
    setLevel(n);
    setGauge(burnt);
  };

  let raf = 0;
  const loop = () => {
    drawBeam();
    if (firing) {
      burnAt(targetClient.x, targetClient.y);
      spark();
      raf = requestAnimationFrame(loop);
    }
  };

  const fire = (on: boolean) => {
    firing = on;
    hero.classList.toggle('is-firing', on);
    if (!on) last = null;
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(loop);
  };

  const aim = (clientX: number, clientY: number) => {
    targetClient = { x: clientX, y: clientY };
    target = heroPt(clientX, clientY);
  };

  // ---------- eyes follow the pointer ----------
  const eyes = [...hero.querySelectorAll<SVGGElement>('[data-eye]')].map((g) => {
    const white = g.querySelector('circle')!;
    return {
      pupil: g.querySelector<SVGGElement>('[data-pupil]')!,
      lid: g.querySelector<SVGRectElement>('[data-lid]')!,
      r: Number(white.getAttribute('r')),
      white,
    };
  });
  const look = (clientX: number, clientY: number) => {
    for (const e of eyes) {
      const r = e.white.getBoundingClientRect();
      const dx = clientX - (r.left + r.width / 2);
      const dy = clientY - (r.top + r.height / 2);
      const mag = Math.hypot(dx, dy) || 1;
      const lim = e.r * 0.45;
      const k = Math.min(1, mag / 200);
      e.pupil.setAttribute('transform', `translate(${((dx / mag) * lim * k).toFixed(2)} ${((dy / mag) * lim * k).toFixed(2)})`);
    }
  };
  const blink = () => {
    for (const e of eyes) {
      e.lid.setAttribute('height', String(e.r * 2 + 2));
      setTimeout(() => e.lid.setAttribute('height', '0'), 110);
    }
  };
  if (!reduce) setInterval(() => Math.random() < 0.5 && blink(), 2600);

  // the bumper's zigzag across the slice, in client coordinates
  const scribble = (): Pt[] => {
    const box = toastSvg.getBoundingClientRect();
    return Array.from({ length: 8 }, (_, i) => ({
      x: box.left + box.width * (i % 2 ? 0.8 : 0.2),
      y: box.top + box.height * (0.28 + i * 0.085),
    }));
  };

  // ---------- input ----------
  const interactive = (t: EventTarget | null) => t instanceof Element && t.closest('a, button, dialog, .crawl');
  if (window.matchMedia('(pointer: coarse)').matches) hint.textContent = 'Touch the toast. Hold to fire.';
  hero.addEventListener('pointermove', (e) => {
    look(e.clientX, e.clientY);
    if (firing) aim(e.clientX, e.clientY);
  });
  hero.addEventListener('pointerdown', (e) => {
    if (interactive(e.target) || e.button !== 0) return;
    // on touch, only the wordmark fires (the rest of the hero scrolls)
    if (e.pointerType !== 'mouse' && !wordmark.contains(e.target as Node)) return;
    demo.cancel();
    aim(e.clientX, e.clientY);
    look(e.clientX, e.clientY);
    fire(true);
    hint.textContent = level === 3 ? hint.textContent : 'Keep going.';
  });
  const stop = () => firing && fire(false);
  window.addEventListener('pointerup', stop);
  window.addEventListener('pointercancel', stop);
  hero.addEventListener('pointerleave', (e) => e.pointerType === 'mouse' && stop());

  // keyboard (and anyone who would rather not aim): hold the button and the
  // beam walks the zigzag back and forth over the slice
  const burnKey = $<HTMLButtonElement>('[data-burn]');
  let walk = 0;
  let walkRaf = 0;
  const hold = (on: boolean) => {
    if (on === Boolean(walkRaf)) return;
    burnKey.classList.toggle('is-on', on);
    if (!on) {
      cancelAnimationFrame(walkRaf);
      walkRaf = 0;
      fire(false);
      return;
    }
    demo.cancel();
    const pts = scribble();
    const span = pts.length - 1;
    const at = (w: number): Pt => {
      const m = w % (2 * span);
      const pos = m <= span ? m : 2 * span - m;
      const i = Math.min(span - 1, Math.floor(pos));
      const k = pos - i;
      return { x: pts[i].x + (pts[i + 1].x - pts[i].x) * k, y: pts[i].y + (pts[i + 1].y - pts[i].y) * k };
    };
    let prev = performance.now();
    const p0 = at(walk);
    aim(p0.x, p0.y);
    fire(true);
    if (level !== 3) hint.textContent = 'Keep going.';
    const step = (now: number) => {
      walk += (now - prev) / 150;
      prev = now;
      const p = at(walk);
      aim(p.x, p.y);
      look(p.x, p.y);
      walkRaf = requestAnimationFrame(step);
    };
    walkRaf = requestAnimationFrame(step);
  };
  burnKey.addEventListener('keydown', (e) => {
    if (e.key !== ' ' && e.key !== 'Enter') return;
    e.preventDefault();
    hold(true);
  });
  burnKey.addEventListener('keyup', (e) => (e.key === ' ' || e.key === 'Enter') && hold(false));
  burnKey.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    burnKey.setPointerCapture(e.pointerId);
    hold(true);
  });
  for (const ev of ['pointerup', 'pointercancel', 'blur'] as const) burnKey.addEventListener(ev, () => hold(false));

  $<HTMLButtonElement>('[data-new-slice]').addEventListener('click', () => {
    d = '';
    burnt = 0;
    scorch.setAttribute('d', '');
    setLevel(0);
    setGauge(0);
    cooked.classList.remove('is-on');
    hint.textContent = 'Fresh slice. Go easy.';
  });

  // ---------- the scripted open: miss shot, slice, scribble ----------
  const demo = (() => {
    let cancelled = false;
    const timers: number[] = [];
    const at = (ms: number, fn: () => void) => timers.push(window.setTimeout(() => !cancelled && fn(), ms));
    const cancel = () => {
      if (cancelled) return;
      cancelled = true;
      timers.forEach(clearTimeout);
      cut.parentElement?.classList.add('is-cut');
      if (firing) fire(false);
    };
    const sweep = (from: Pt, to: Pt, ms: number, burn: boolean, done?: () => void) => {
      const t0 = performance.now();
      const step = (now: number) => {
        if (cancelled) return;
        const k = Math.min(1, (now - t0) / ms);
        const x = from.x + (to.x - from.x) * k;
        const y = from.y + (to.y - from.y) * k;
        aim(x, y);
        look(x, y);
        if (burn) burnAt(x, y);
        if (k < 1) requestAnimationFrame(step);
        else done?.();
      };
      requestAnimationFrame(step);
    };
    const run = () => {
      // miss shot through the A of LASER
      at(850, () => {
        const r = cut.getBoundingClientRect();
        const a = { x: r.left + r.width * 0.0, y: r.top + r.height * 0.05 };
        const b = { x: r.left + r.width * 0.42, y: r.top + r.height * 1.05 };
        aim(a.x, a.y);
        fire(true);
        sweep(a, b, 220, false, () => {
          fire(false);
          cut.parentElement?.classList.add('is-cut');
        });
      });
      // main beam: scribble the toast like the bumper does
      at(1500, () => {
        const pts = scribble();
        aim(pts[0].x, pts[0].y);
        fire(true);
        let i = 0;
        const next = () => {
          if (i >= pts.length - 1) {
            fire(false);
            hint.textContent = window.matchMedia('(pointer: coarse)').matches
              ? 'Your turn. Touch the toast. Hold to fire.'
              : 'Your turn. Aim at the toast. Hold to fire.';
            cancelled = true;
            return;
          }
          const a = pts[i++];
          sweep(a, pts[i], 150, true, next);
        };
        next();
      });
    };
    return { run, cancel };
  })();

  if (reduce) {
    cut.parentElement?.classList.add('is-cut');
  } else {
    demo.run();
  }

  // ---------- station ID ----------
  const ident = $<HTMLDialogElement>('[data-ident]');
  const video = $<HTMLVideoElement>('[data-ident-video]');
  hero.querySelector<HTMLButtonElement>('[data-play-ident]')?.addEventListener('click', () => {
    if (!video.poster && video.dataset.poster) video.poster = video.dataset.poster;
    ident.showModal();
    video.currentTime = 0;
    video.play().catch(() => {});
  });
  ident.addEventListener('close', () => video.pause());
  ident.addEventListener('click', (e) => e.target === ident && ident.close());
}
