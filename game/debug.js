/* The debug menu: a few sliders that change the game while you play. Open it with the ` key or the Debug button. */
window.AfterglowDebug = function ({settings, report, where}) {
  const box = document.querySelector('#debug'), open = document.querySelector('#debug-open'), game = document.querySelector('#view');
  const show = v => { box.hidden = !v; open.setAttribute('aria-expanded', v); };
  const toggle = () => { show(box.hidden); game.focus(); };
  open.onclick = toggle;
  addEventListener('keydown', e => { if (e.code === 'Backquote' && !e.repeat) { e.preventDefault(); toggle(); } });
  const shown = {zoom: v => `${v} by ${Math.round(v * 9 / 16)}`, walkingSpeed: v => String(v)};
  for (const name of ['zoom', 'walkingSpeed']) {
    const input = box.querySelector('#' + name), out = box.querySelector(`output[for=${name}]`), [min, max, step] = settings.debug[name];
    Object.assign(input, {min, max, step}); input.value = settings[name]; out.textContent = shown[name](settings[name]);
    input.oninput = () => { settings[name] = +input.value; out.textContent = shown[name](settings[name]); };
    input.onchange = () => game.focus();                            // give the arrow keys back to walking
  }
  const copy = box.querySelector('#copy');
  copy.onclick = async () => {
    const text = `zoom ${settings.zoom}, walking speed ${settings.walkingSpeed}, standing at ${where()}, ${report()}`;
    try { await navigator.clipboard.writeText(text); copy.textContent = 'Copied'; } catch { box.querySelector('#numbers').textContent = text; }
    setTimeout(() => copy.textContent = 'Copy my numbers', 1500); game.focus();
  };
  setInterval(() => { if (!box.hidden) box.querySelector('#smooth').textContent = report(); }, 500);
};
