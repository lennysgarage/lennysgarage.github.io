// Runs inline right after the prerendered page, before it is painted. It fills in what
// depends on the visitor, so React finds the same page it is about to render.
import { garageScene } from './utils/garageSeason';

const root = document.getElementById('root');
const path = window.location.pathname.replace(/\/$/, '') || '/';

if (path !== root.dataset.path) {
  // 404.html sent us here for a different address. React draws that page from scratch.
  root.textContent = '';
} else {
  const night = document.documentElement.classList.contains('after-hours');
  root.querySelector('.switch').setAttribute('aria-pressed', night);

  const day = root.querySelector('.scene .day');
  if (day) {
    const dark = root.querySelector('.scene .night');
    const scene = garageScene();
    day.alt = scene.alt;
    day.fetchPriority = night ? 'low' : 'high';
    dark.fetchPriority = night ? 'high' : 'low';
    day.src = scene.day;
    dark.src = scene.night;
  }
}
