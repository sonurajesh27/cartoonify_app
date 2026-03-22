/* result.js — Comparison slider logic */

const slider  = document.getElementById('compSlider');
const overlay = document.getElementById('compOverlay');
const handle  = document.getElementById('compHandle');

if (slider) {
  let dragging = false;

  function setPosition(clientX) {
    const rect  = slider.getBoundingClientRect();
    let   pct   = (clientX - rect.left) / rect.width;
    pct = Math.min(Math.max(pct, 0.02), 0.98);

    overlay.style.width        = `${pct * 100}%`;
    handle.style.left          = `${pct * 100}%`;

    // Shift the cartoon image so it stays aligned
    const cartoon = overlay.querySelector('.comp-cartoon');
    if (cartoon) {
      cartoon.style.marginLeft = `-${pct * 100}%`;
      cartoon.style.width      = `${100 / pct}%`;
    }
  }

  // Mouse
  slider.addEventListener('mousedown', e => { dragging = true; setPosition(e.clientX); });
  window.addEventListener('mousemove', e => { if (dragging) setPosition(e.clientX); });
  window.addEventListener('mouseup',   () => { dragging = false; });

  // Touch
  slider.addEventListener('touchstart', e => { dragging = true; setPosition(e.touches[0].clientX); }, { passive: true });
  window.addEventListener('touchmove',  e => { if (dragging) setPosition(e.touches[0].clientX); }, { passive: true });
  window.addEventListener('touchend',   () => { dragging = false; });

  // Init at 50%
  window.addEventListener('load', () => setPosition(slider.getBoundingClientRect().left + slider.offsetWidth * 0.5));
}
