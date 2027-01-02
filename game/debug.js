/* The debug menu: sliders and buttons that change the game while you play. Open it with the ` key or the Debug button. */
window.AfterglowDebug = function ({settings, day, places, teleport, report, where}) {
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
  // Time of day: drag to any moment, hold it still, or hurry it along.
  const time = box.querySelector('#timeOfDay'), timeText = box.querySelector('output[for=timeOfDay]'), pause = box.querySelector('#pause'), fast = box.querySelector('#fast');
  const minutes = m => `${Math.floor(m)}:${String(Math.floor(m % 1 * 60)).padStart(2, '0')}`;
  const showTime = () => { timeText.textContent = `${day.part}, ${minutes(day.minute)} of ${minutes(day.length)}`; time.value = day.minute; pause.setAttribute('aria-pressed', day.paused); fast.setAttribute('aria-pressed', day.fast); };
  Object.assign(time, {min: 0, max: day.length - .01, step: .01}); showTime();
  time.oninput = () => { day.set(+time.value); showTime(); }; time.onchange = () => game.focus();
  pause.onclick = () => { day.paused = !day.paused; showTime(); game.focus(); };
  fast.onclick = () => { day.fast = !day.fast; if (day.fast) day.paused = false; showTime(); game.focus(); };
  setInterval(() => { if (!box.hidden) showTime(); }, 100);
  // Jump to a place. The list is "teleports" in map/valley.json.
  for (const [name, x, y] of places) { const b = document.createElement('button'); b.textContent = name; b.onclick = () => { teleport(x, y); game.focus(); }; box.querySelector('#places').append(b); }
  const copy = box.querySelector('#copy');
  copy.onclick = async () => {
    const text = `zoom ${settings.zoom}, walking speed ${settings.walkingSpeed}, standing at ${where()}, ${day.part} at ${minutes(day.minute)}, ${report()}`;
    try { await navigator.clipboard.writeText(text); copy.textContent = 'Copied'; } catch { box.querySelector('#numbers').textContent = text; }
    setTimeout(() => copy.textContent = 'Copy my numbers', 1500); game.focus();
  };
  setInterval(() => { if (!box.hidden) box.querySelector('#smooth').textContent = report(); }, 500);
};
