/**
 * GautamTheAnalyst.io - Interactive 3D Card Dynamics, Border Beam & Cinematic Focus Blur
 * Inspired by Lightswind Glowing Cards, 3D Perspective Card & Border Beam.
 * Adds tactile 3D perspective tilt, cursor spotlight, and depth-of-field focus blur.
 */
(function() {
  'use strict';

  function isFine() {
    return window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  }

  function isReduced() {
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function isPaused() {
    return document.documentElement.classList.contains('is-anim-paused');
  }

  function canAnimate() {
    return isFine() && !isReduced() && !isPaused();
  }

  var selector = [
    '.card',
    '.card-3d',
    '.scard',
    '.pcard',
    '.step-card',
    '.peek-card',
    '.kit',
    '.rbody',
    '.role',
    '.form-card',
    '.contact-fallback-card',
    '.resume-side-card',
    '.what-card',
    '.principle-card',
    '.about-console',
    '.proof-card',
    '.proof > div',
    '.notfound-links-card',
    '.feature',
    '.featured-paytrack',
    '.hero-slider',
    '.term-card',
    '.schema-preview',
    '.wf-kpi-card',
    '.us-story-card',
    '.faq details',
    '.faq-item',
    '.cta-panel',
    '.magic-card'
  ].join(', ');

  var IGNORE_FOCUS_CLICK = 'a[href], button, input, textarea, select, summary, label, tr[data-links], .tk-tile, .peek-card, .form-group, pre, code, #globeCanvas, canvas';

  function clearAllActiveCards() {
    document.querySelectorAll('.is-focused-card').forEach(function(el) {
      el.classList.remove('is-focused-card');
    });
    document.querySelectorAll('.has-card-focused').forEach(function(sec) {
      sec.classList.remove('has-card-focused');
    });
    document.body.classList.remove('has-card-focused-mode');
  }

  var noTiltSelector = '#heroSlider, .about-console, .featured-paytrack, .rbody, .role, .form-card, .resume-side-card, .contact-fallback-card, .faq details, .faq-item, .feature, .notfound-links-card';

  function initCards() {
    var cards = document.querySelectorAll(selector);

    cards.forEach(function(card) {
      var raf = null;
      var rect = null;

      function onPointerEnter(e) {
        if (!canAnimate()) return;
        if (e.target.closest(selector) !== card) return;
        rect = card.getBoundingClientRect();
      }

      function onPointerMove(e) {
        if (!canAnimate()) return;
        if (e.target.closest(selector) !== card) return;
        if (raf) return;

        raf = requestAnimationFrame(function() {
          raf = null;
          rect = card.getBoundingClientRect();
          if (!rect || rect.width < 1 || rect.height < 1) return;
          var x = e.clientX - rect.left;
          var y = e.clientY - rect.top;

          // Spotlight coordinates
          card.style.setProperty('--mx', x + 'px');
          card.style.setProperty('--my', y + 'px');

          // Large reading blocks, forms, and scroll-leveled stage panels remain distortion-free
          if (card.matches && card.matches(noTiltSelector)) {
            return;
          }

          // Subtle 3D tilt angles (max ~5 degrees for compact cards)
          var px = (x / rect.width) - 0.5;
          var py = (y / rect.height) - 0.5;
          var tiltX = Math.max(-5, Math.min(5, -py * 5)).toFixed(2);
          var tiltY = Math.max(-5, Math.min(5, px * 5)).toFixed(2);

          card.style.transform = 'perspective(900px) rotateX(' + tiltX + 'deg) rotateY(' + tiltY + 'deg) translateY(-3px)';
        });
      }

      function onPointerLeave() {
        if (raf) {
          cancelAnimationFrame(raf);
          raf = null;
        }
        rect = null;
        if (!card.matches || !card.matches('#heroSlider, .about-console, .featured-paytrack')) {
          card.style.transform = '';
        }
      }

      card.addEventListener('pointerenter', onPointerEnter, { passive: true });
      card.addEventListener('pointermove', onPointerMove, { passive: true });
      card.addEventListener('pointerleave', onPointerLeave, { passive: true });

      // Highlight focused card cleanly without blurring/blocking neighboring sections
      card.addEventListener('click', function(e) {
        if (isPaused() || isReduced()) return;
        if (e.target.closest(IGNORE_FOCUS_CLICK)) return;
        if (e.target.closest(selector) !== card) return;

        var isAlreadyFocused = card.classList.contains('is-focused-card');
        clearAllActiveCards();

        if (!isAlreadyFocused && !(card.matches && card.matches('.form-card, .rbody, .role, .resume-side-card'))) {
          card.classList.add('is-focused-card');
        }
      });
    });

    // Dismiss focus blur when tapping outside or pressing Escape
    document.addEventListener('pointerdown', function(e) {
      if (!e.target.closest(selector)) {
        clearAllActiveCards();
      }
    }, { passive: true });

    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape') {
        clearAllActiveCards();
      }
    });

    // Motion state change listener
    function onMotionStateChange() {
      if (!canAnimate()) {
        clearAllActiveCards();
        document.querySelectorAll(selector).forEach(function(c) {
          c.style.transform = '';
        });
      }
    }
    window.addEventListener('site-motion-toggle', onMotionStateChange);
    try {
      window.matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', onMotionStateChange);
      window.matchMedia('(hover: hover) and (pointer: fine)').addEventListener('change', onMotionStateChange);
    } catch (_) {}
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initCards);
  } else {
    initCards();
  }
})();
