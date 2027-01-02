/* The game's clock. It counts minutes of play, from 0 up to one full day and night, then starts over.
   It only moves when the game tells it to, so time stands still while nobody is playing. To continue a saved game,
   give the saved minute to set(). */
(function () {
'use strict';
const soft = v => v * v * (3 - 2 * v);                              // starts and ends gently instead of all at once
class Clock {
  constructor(T) { this.T = T; this.length = T.dayMinutes + T.nightMinutes; this.paused = false; this.fast = false; this.set(T.startAtMinute); }
  set(minute) { this.minute = ((minute % this.length) + this.length) % this.length; }
  run(seconds) { if (!this.paused) this.set(this.minute + seconds / 60 * (this.fast ? this.T.fastForwardTimes : 1)); }
  get part() {
    const T = this.T, m = this.minute;
    return m < T.dayMinutes - T.duskMinutes ? 'day' : m < T.dayMinutes ? 'dusk' : m >= this.length - T.dawnMinutes ? 'dawn' : m < this.length - T.deepNightMinutesBeforeEnd ? 'night' : 'deep night';
  }
  /* How dark it is: 0 is full day, 1 is full night. */
  get night() {
    const T = this.T, m = this.minute, p = this.part;
    return p === 'day' ? 0 : p === 'night' || p === 'deep night' ? 1 : p === 'dusk' ? soft((m - T.dayMinutes + T.duskMinutes) / T.duskMinutes) : 1 - soft((m - this.length + T.dawnMinutes) / T.dawnMinutes);
  }
  /* How far into the darkest stretch: 0 is ordinary night, 1 is deep night. It stays 1 through dawn, which fades it away. */
  get deep() { const T = this.T; return soft(Math.max(0, Math.min(1, (this.minute - this.length + T.deepNightMinutesBeforeEnd) / T.deepNightFadeMinutes))); }
}
window.AfterglowClock = Clock;
})();
