// Draws the meerkats. mk('wave scarf') returns an <svg> string.
// Poses: stand, wave, alarm, ledge. Extras: scarf, leaf, cap, glass, left, right.
let mkCount = 0;

function mk(opts = '', attrs = ''){
  const has = w => opts.split(' ').includes(w);
  const delay = -((mkCount++ * 1.7) % 9).toFixed(1);
  const dx = has('left') ? -4 : has('right') ? 4 : 0;
  const alarm = has('alarm');
  const dirt = [[-30, -22], [-44, -40], [-20, -50], [-56, -16]].map(([x, y], i) =>
    `<circle class="dirt" cx="30" cy="124" r="${5 - i * .7}" fill="var(--dust)" style="--x:${x}px;--y:${y}px;--w:${i * .08}s"/>`).join('');

  const arm = d => `<path d="${d}" fill="none" stroke="var(--fur-d)" stroke-width="8" stroke-linecap="round"/>`;
  let arms = arm('M35 82C32 92 37 99 44 98') + arm('M65 82C68 92 63 99 56 98');
  if(alarm) arms = arm('M35 82C22 78 18 68 22 58') + arm('M65 82C78 78 82 68 78 58');
  if(has('wave')) arms = arm('M35 82C32 92 37 99 44 98') + `<g class="mk-arm">${arm('M65 82C78 80 86 70 87 60')}</g>`;
  if(has('glass')) arms = arm('M35 82C32 92 37 99 44 98') + arm('M65 82C74 88 80 84 80 78') +
    `<circle cx="82" cy="66" r="10" fill="#cfe8ee" fill-opacity=".45" stroke="var(--mask)" stroke-width="3.5"/><path d="M81 77L79 88" stroke="var(--mask)" stroke-width="4" stroke-linecap="round"/>`;
  if(has('ledge')) arms = '<ellipse cx="33" cy="75" rx="8" ry="5" fill="var(--fur-d)"/><ellipse cx="67" cy="75" rx="8" ry="5" fill="var(--fur-d)"/>';

  const eye = x => `<circle cx="${x}" cy="35" r="${alarm ? 7.5 : 6.6}" fill="#1c0f0a"/>
    <circle cx="${x + 2.2}" cy="32.5" r="2.5" fill="#fff"/><circle cx="${x - 2}" cy="37.5" r="1.2" fill="#fff"/>`;
  const mouth = alarm
    ? '<ellipse cx="50" cy="52.5" rx="3" ry="3.6" fill="#6b2a22"/>'
    : '<path d="M44.5 49Q47.2 52.8 50 49.5Q52.8 52.8 55.5 49" fill="none" stroke="var(--mask)" stroke-width="1.8" stroke-linecap="round"/>';

  return `<svg class="mk ${opts}" viewBox="0 0 100 130" aria-hidden="true" ${attrs} style="--d:${delay}s">${has('hopping') || has('digging') ? dirt : ''}<g class="mk-all">
    <g class="mk-tail"><path d="M64 114C84 116 92 102 86 88" fill="none" stroke="var(--fur-d)" stroke-width="7" stroke-linecap="round"/><path d="M87.5 93L86 87" stroke="var(--mask)" stroke-width="7" stroke-linecap="round"/></g>
    <g class="mk-body"><path d="M50 56C34 58 27 80 27 98C27 116 35 123 50 123C65 123 73 116 73 98C73 80 66 58 50 56Z" fill="var(--fur)"/>
      <ellipse cx="50" cy="98" rx="14.5" ry="20" fill="var(--fur-l)"/>
      <ellipse cx="39" cy="123" rx="10.5" ry="5" fill="var(--fur-d)"/><ellipse cx="61" cy="123" rx="10.5" ry="5" fill="var(--fur-d)"/>${has('ledge') ? '' : arms}</g>
    ${has('scarf') ? '<path d="M33 62Q50 74 67 62L69 69Q50 82 31 69Z" fill="var(--scarf)"/><path d="M60 71L68 90L58 91L54 74Z" fill="var(--scarf-d)"/>' : ''}
    <g class="mk-head">
      <g class="mk-ear"><circle cx="24" cy="27" r="7.5" fill="var(--mask)"/><circle cx="25" cy="28" r="3.8" fill="var(--cheek)"/></g><g class="mk-ear r"><circle cx="76" cy="27" r="7.5" fill="var(--mask)"/><circle cx="75" cy="28" r="3.8" fill="var(--cheek)"/></g>
      <path d="M50 9C30 9 20 22 20 37C20 54 34 64 50 64C66 64 80 54 80 37C80 22 70 9 50 9Z" fill="var(--fur)"/>
      <path d="M45 11Q46 4 51 3Q49 7 54 5Q52 8 55 11Z" fill="var(--fur-d)"/>
      <g transform="translate(${dx} 0)">
        <ellipse cx="50" cy="48" rx="14.5" ry="11" fill="var(--fur-l)"/>
        <ellipse cx="36" cy="35" rx="10" ry="11" transform="rotate(16 36 35)" fill="var(--patch)"/><ellipse cx="64" cy="35" rx="10" ry="11" transform="rotate(-16 64 35)" fill="var(--patch)"/>
        <g class="mk-gaze"><g class="mk-eyes">${eye(37)}${eye(63)}</g></g>
        <ellipse cx="28" cy="48" rx="5" ry="3.2" fill="var(--cheek)" opacity=".75"/><ellipse cx="72" cy="48" rx="5" ry="3.2" fill="var(--cheek)" opacity=".75"/>
        <path class="mk-nose" d="M46 42.5Q50 40.5 54 42.5Q53.5 46.5 50 47Q46.5 46.5 46 42.5Z" fill="var(--mask)"/>${mouth}
      </g>
      ${has('leaf') ? '<g transform="translate(56 8) rotate(24) scale(1.25)"><path d="M0-9C2-6 5-6 7-7C6-3 8 0 9 1C6 2 3 3 1 6L0 10L-1 6C-3 3-6 2-9 1C-8 0-6-3-7-7C-5-6-2-6 0-9Z" fill="var(--leaf2)"/></g>' : ''}
      ${has('cap') ? '<path d="M50 0L80 11L50 22L20 11Z" fill="#241a2e"/><path d="M36 16V23Q50 30 64 23V16L50 21Z" fill="#3a2a48"/><path d="M74 13V25" stroke="var(--susp)" stroke-width="2"/><circle cx="74" cy="26" r="2.6" fill="var(--susp)"/>' : ''}
    </g>
    ${has('ledge') ? arms : ''}
    ${alarm ? '<g class="mk-bang"><path d="M91 14V30" stroke="var(--danger)" stroke-width="6" stroke-linecap="round"/><circle cx="91" cy="39" r="3.5" fill="var(--danger)"/></g>' : ''}
  </g></svg>`;
}

// a meerkat popping up from behind the edge of a card
const mkPeek = (opts = '') => `<span class="mk-peek">${mk('ledge ' + opts)}</span>`;

function mkScene(){
  const leaf = 'M0-9C2-6 5-6 7-7C6-3 8 0 9 1C6 2 3 3 1 6L0 10L-1 6C-3 3-6 2-9 1C-8 0-6-3-7-7C-5-6-2-6 0-9Z';
  // h is the height; base is where the feet go
  const at = (opts, x, h, base) =>
    mk(opts, `x="${x}" y="${(base - h * .97).toFixed(1)}" width="${(h / 1.3).toFixed(1)}" height="${h}"`);
  const burrow = (opts, x, y) => `<svg x="${x}" y="${y - 34}" width="44" height="34" viewBox="0 0 100 78">${mk('pop ' + opts, 'x="0" y="0" width="100" height="130"')}</svg>
    <ellipse cx="${x + 22}" cy="${y + 2}" rx="27" ry="6" fill="var(--hill2)"/>`;
  const crown = [[668,60,36,3],[712,38,40,1],[756,62,36,3],[694,80,30,1],[734,84,28,2],[686,32,22,2],[748,30,20,1]];
  const falling = [...Array(16)].map((_, i) => {
    const x = 330 + (i * 97) % 450, c = i % 3 + 1;
    return `<g transform="translate(${x} 0)"><path class="fall" d="${leaf}" fill="var(--leaf${c})" style="--d:${-(i * 1.3).toFixed(1)}s;--t:${8 + i % 5}s"/></g>`;
  }).join('');
  const stars = [...Array(26)].map((_, i) =>
    `<circle class="star" cx="${(i * 173) % 800}" cy="${4 + (i * 37) % 62}" r="${.7 + i % 3 * .4}" fill="#fff1de" style="--d:${-(i * .7).toFixed(1)}s"/>`).join('');
  const rays = [...Array(16)].map((_, i) =>
    `<path d="M512 38L520-14L528 38Z" fill="var(--sun)" transform="rotate(${i * 22.5} 520 84)"/>`).join('');
  const cloud = (y, k, t, d) => `<g class="cloud" style="--t:${t}s;--d:${d}s"><path transform="translate(0 ${y}) scale(${k})" d="M0 14C6 4 18 6 22 9C28-2 46-1 50 8C58 3 70 6 74 14Z" fill="#ffd9b0" opacity=".28"/></g>`;
  const flock = [[0, 0], [14, 7], [-14, 8], [28, 14], [-27, 17]].map(([x, y]) =>
    `<g transform="translate(${x} ${y})"><path class="wing" d="M-6-3Q-3-4 0 0Q3-4 6-3" fill="none" stroke="#2a1420" stroke-width="1.6" stroke-linecap="round"/></g>`).join('');
  const grass = [...Array(34)].map((_, i) => {
    const x = 250 + i * 16.5, h = 9 + (i * 7) % 10;
    return `<g transform="translate(${x} 210)"><path class="blade" d="M-3 0Q-2-${h * .6} -5-${h}Q0-${h * .6} 0 0Q1-${h} 5-${h * 1.2}Q4-${h * .5} 4 0Z" fill="#120a06" style="--d:${-(i * .23).toFixed(2)}s"/></g>`;
  }).join('');
  const glow = [...Array(10)].map((_, i) =>
    `<g transform="translate(${290 + (i * 131) % 480} ${140 + (i * 29) % 56})"><circle class="firefly" r="1.9" fill="#ffe58a" style="--d:${-(i * 1.1).toFixed(1)}s"/></g>`).join('');
  const kite = `<g class="kite"><path d="M421 161Q412 100 418 50" fill="none" stroke="#fff1de" stroke-width=".8" opacity=".7"/>
    <path d="M418 12L434 32L418 54L402 32Z" fill="#e8452f"/><path d="M418 12L434 32H402Z" fill="#ffb84d"/><path d="M418 12V54M402 32H434" stroke="#5a1d16" stroke-width="1"/>
    <path class="kite-tail" d="M418 54Q410 62 418 69T417 84" fill="none" stroke="#ffb84d" stroke-width="2.2" stroke-linecap="round"/></g>`;
  const hawk = `<ellipse class="hawk-shadow" cx="0" cy="190" rx="30" ry="4" fill="#000" opacity=".3"/>
    <g class="hawk"><g transform="translate(0 38)"><g class="hawk-wings"><path d="M0 0C-12-15-30-18-46-8C-32-8-18-2-6 8Z" fill="#1d0f14"/><path d="M0 0C12-15 30-18 46-8C32-8 18-2 6 8Z" fill="#1d0f14"/></g>
      <path d="M-15-1Q-9-6 0-4Q9-3 13 2L22 6L12 7Q0 10-9 4L-17 3Z" fill="#2c171c"/><path d="M-15-1L-21 2L-15 3Z" fill="var(--susp)"/><circle cx="-11" cy="-1" r="1" fill="#fff"/></g></g>`;
  return `<svg class="scene" viewBox="0 0 800 210" preserveAspectRatio="xMaxYMax meet" aria-hidden="true">
    ${stars}
    <g class="rays" opacity=".22">${rays}</g>
    <circle class="halo" cx="520" cy="84" r="60" fill="var(--sun)" opacity=".2"/><circle cx="520" cy="84" r="46" fill="var(--sun)"/>
    ${cloud(20, 1.1, 70, -20)}${cloud(48, .8, 95, -60)}${cloud(74, 1, 120, -95)}
    <g class="flock">${flock}</g>
    <path d="M702 200C708 160 708 120 702 70H722C720 120 724 160 732 200Z" fill="var(--hill2)"/>
    <g class="crown">${crown.map(([x, y, q, c]) => `<circle cx="${x}" cy="${y}" r="${q}" fill="var(--leaf${c})"/>`).join('')}</g>
    <path d="M0 210C150 172 290 184 420 170C560 156 680 176 800 166V210Z" fill="var(--hill1)"/>
    <path d="M300 210C360 178 470 168 540 174C620 180 660 196 690 210Z" fill="var(--hill2)"/>
    ${kite}
    ${at('left', 352, 62, 188)}${at('left scarf', 398, 84, 184)}${at('wave leaf', 456, 112, 182)}${at('right scarf', 534, 88, 184)}${at('right', 594, 66, 192)}
    ${at('leaf', 440, 40, 194)}${at('', 520, 38, 195)}${at('wave', 742, 58, 182)}
    ${burrow('left', 268, 200)}${burrow('right', 640, 196)}
    ${hawk}${falling}${grass}${glow}</svg>`;
}

const butterfly = `<svg class="bfly" viewBox="-14 -12 28 24" aria-hidden="true"><g class="bfly-wings"><path d="M0 0C-4-12-14-10-12-3C-11 2-4 2 0 0C-5 2-9 9-4 9C-1 9 0 4 0 0Z" fill="#ffb84d"/><path d="M0 0C4-12 14-10 12-3C11 2 4 2 0 0C5 2 9 9 4 9C1 9 0 4 0 0Z" fill="#f0762e"/></g><path d="M0-5V6" stroke="#1c0f0a" stroke-width="1.6" stroke-linecap="round"/></svg>`;

// a family chasing a butterfly along the bottom of the page
function mkParade(){
  const family = ['scarf', '', 'leaf', '', '', 'wave'].map(o => mk('hopping ' + o)).join('');
  return `<div class="parade"><div class="parade-run">${family}<i class="lure">${butterfly}</i></div></div>`;
}

// fill in the <span data-mk="..."> placeholders in the page
document.querySelectorAll('[data-mk]').forEach(el => {
  const o = el.dataset.mk;
  el.innerHTML = o === 'scene' ? mkScene() : o === 'parade' ? mkParade() : o.startsWith('peek') ? mkPeek(o.slice(5)) : mk(o);
});

const motionOff = () => document.body.classList.contains('still') ||
  matchMedia('(prefers-reduced-motion: reduce)').matches;

function leafBurst(x, y){
  for(let i = 0; i < 14; i++){
    const el = document.createElement('i');
    el.className = 'burst';
    el.style.cssText = `left:${x}px;top:${y}px;background:var(--leaf${i % 3 + 1})`;
    document.body.append(el);
    const a = i / 14 * Math.PI * 2, r = 50 + Math.random() * 60;
    const dx = Math.cos(a) * r, dy = Math.sin(a) * r;
    el.animate([
      {transform: 'translate(-50%,-50%) scale(.3)', opacity: 1},
      {transform: `translate(${dx}px,${dy - 25}px) rotate(200deg) scale(1.1)`, opacity: 1, offset: .5},
      {transform: `translate(${dx * 1.2}px,${dy + 60}px) rotate(420deg) scale(.7)`, opacity: 0},
    ], {duration: 1100, easing: 'ease-out'}).onfinish = () => el.remove();
  }
}

document.addEventListener('click', e => {
  const m = e.target.closest('.mk');
  if(!m || motionOff()) return;
  m.classList.add('jump');
  leafBurst(e.clientX, e.clientY);
  setTimeout(() => m.classList.remove('jump'), 800);
});

// eyes follow the pointer
let gazeQueued = false;
document.addEventListener('pointermove', e => {
  if(gazeQueued || motionOff()) return;
  gazeQueued = true;
  requestAnimationFrame(() => {
    gazeQueued = false;
    const spots = [...document.querySelectorAll('.mk-gaze')].map(g => [g, g.getBoundingClientRect()]);
    for(const [g, b] of spots){
      if(b.bottom < 0 || b.top > innerHeight) continue;
      const dx = e.clientX - b.x - b.width / 2, dy = e.clientY - b.y - b.height / 2;
      const far = Math.max(Math.hypot(dx, dy), 60);
      g.style.transform = `translate(${(dx / far * 2.6).toFixed(2)}px,${(dy / far * 2.2).toFixed(2)}px)`;
    }
  });
});

// count the stat tiles up to their real value
function countUp(el){
  const m = el.textContent.match(/^(\d+)(.*)$/);
  if(!m || motionOff() || document.hidden) return;
  const start = performance.now(), done = el.textContent;
  const tick = now => {
    const t = Math.min(1, (now - start) / 900);
    el.textContent = t < 1 ? Math.round(m[1] * (1 - (1 - t) ** 3)) + m[2] : done;
    if(t < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

// walk a meerkat along the chart line while the line is drawn
function climb(el, points, ms){
  if(!el || motionOff()) return;
  const [ex, ey] = points[points.length - 1];
  const dist = [0];
  for(let i = 1; i < points.length; i++)
    dist.push(dist[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
  el.animate(points.map(([x, y], i) => ({
    transform: `translate(${x - ex}px,${y - ey}px)`, offset: dist[i] / dist[dist.length - 1],
  })), {duration: ms});
}

const motionButton = document.getElementById('motion');
if(motionButton){
  const show = still => {
    document.body.classList.toggle('still', still);
    motionButton.textContent = still ? 'Play animation' : 'Pause animation';
  };
  show(localStorage.getItem('still') === '1');
  motionButton.onclick = () => {
    const still = !document.body.classList.contains('still');
    localStorage.setItem('still', still ? '1' : '');
    show(still);
  };
}
