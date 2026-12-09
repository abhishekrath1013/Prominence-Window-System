/* =========================================================
   Prominance — homepage behaviour
   1. Hero: scale the 1326px stage to the viewport and pan between
      home / uPVC (left) / aluminium (right) on hover.
   2. Showcase carousel, accordion, lead form.
   ========================================================= */
(function () {
  'use strict';

  /* intro animation runs on every load (CSS keyed on html.intro), then the class is dropped */
  setTimeout(function () { document.documentElement.classList.remove('intro'); }, 3400);

  /* ------------------------------------------------------- HERO */
  var hero = document.getElementById('hero');
  var stage = document.getElementById('stage');
  var DESIGN_W = 1326, DESIGN_H = 823;
  var card = hero.querySelector('.hcard');
  var stacked = window.matchMedia('(max-width: 900px), (max-aspect-ratio: 9/10)');   // same query as hero.css
  var state = 'home';
  var heroOnly = document.body.classList.contains('hero-only');   // sections below the hero are hidden

  // Desktop: the 823px-tall stage is scaled to fit; on screens wider than the design it just gets wider,
  // so the card always runs the full width. The navigation uses the same scale so it lines up with the
  // artwork. Phones and upright screens use a stacked CSS layout.
  function layout() {
    var vw = hero.parentElement.clientWidth, vh = window.innerHeight, k, h;
    if (!stacked.matches) {
      k = Math.min(vw / DESIGN_W, vh / DESIGN_H);
      h = heroOnly ? vh : Math.min(vh, Math.ceil(DESIGN_H * k));
      var extra = heroOnly ? Math.max(0, vh / k - DESIGN_H) : 0;     // squarer screens: the stage grows downwards
      // the backgrounds are only enlarged when the card is taller, or (ultra-wide monitors) wider, than they are
      var g = Math.max((697 + extra) / 697, (vw / k - 66) / 2386);
      hero.style.setProperty('--x', extra.toFixed(1) + 'px');
      hero.style.setProperty('--g', g.toFixed(4));
      stage.style.width = (vw / k).toFixed(1) + 'px';
      hero.style.height = h + 'px';
      hero.style.setProperty('--k', k.toFixed(4));
      document.documentElement.style.setProperty('--nk', k.toFixed(4));
    } else {
      h = Math.max(vh, 520);
      stage.style.width = '';
      hero.style.height = h + 'px';
      hero.style.setProperty('--x', '0px');
      hero.style.setProperty('--g', '1');
      var tablet = vw >= 600;                                  // more room: let the lettering and slide columns grow
      hero.style.setProperty('--mh', Math.min(tablet ? 1.25 : 0.82, (vw - 74) / 438).toFixed(3));
      hero.style.setProperty('--ms', Math.max(0.6, Math.min(tablet ? 1.5 : 1, (vw - 44) / 340, (h - 73 - 62 - 28) / 632)).toFixed(3));
      document.documentElement.style.setProperty('--nk', (vw / DESIGN_W).toFixed(4));   // wide upright screens keep the full menu
    }
  }

  var textT;
  function setState(next) {
    if (next === state) return;
    state = next; lastChange = Date.now();
    hero.dataset.state = next;                 // photos and the man move straight away…
    // …text only fades: out first, re-placed while invisible, then back in
    hero.classList.add('txt-out');
    clearTimeout(textT);
    textT = setTimeout(function () {
      hero.dataset.text = next;
      requestAnimationFrame(function () { requestAnimationFrame(function () { hero.classList.remove('txt-out'); }); });
    }, 210);
  }

  var canHover = window.matchMedia('(hover: hover) and (pointer: fine)');
  // Where each side continues to
  var PAGES = { alu: 'https://prominence-aluminium-website.vercel.app/', upvc: 'https://prominence-upvc-windows.vercel.app/' };
  var lastChange = 0;

  // Hover to explore (mouse / trackpad). Moving to the left or right of the home view opens that side.
  // On a side slide, moving back past the text column towards the man returns to the home view at once.
  var hoverT = null, pending = null, armed = true;
  function cancelHover() { clearTimeout(hoverT); pending = null; }
  function queue(next, delay) {
    if (next === state) { cancelHover(); return; }
    if (next === pending) return;                      // keep the running timer: moving the mouse must not restart it
    cancelHover(); pending = next;
    var wait = Math.max(delay, 320 - (Date.now() - lastChange));
    hoverT = setTimeout(function () {
      pending = null;
      if (next === 'home') armed = false;              // so coming home does not flip straight to the other side
      setState(next);
    }, wait);
  }
  function inCard(e) {
    var r = card.getBoundingClientRect();
    return e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom;
  }
  // as soon as the pointer is off the card, drop anything pending and return to the home view
  function leaveCard() { cancelHover(); armed = true; setState('home'); }
  hero.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse' || !canHover.matches) return;
    if (!inCard(e)) { leaveCard(); return; }           // white space around the card: hover is off
    var r = card.getBoundingClientRect(), f = (e.clientX - r.left) / r.width, want = state;
    if (state === 'home') {
      // sides re-open once the pointer has been through the middle, or is pushed on to the far edge
      if (!armed && ((f > 0.3 && f < 0.7) || ((f < 0.12 || f > 0.88) && Date.now() - lastChange > 600))) armed = true;
      want = !armed ? 'home' : (f < 0.3 ? 'upvc' : (f > 0.7 ? 'alu' : 'home'));
    } else {
      var btn = hero.querySelector('.side--' + state + ' .hbtn').getBoundingClientRect(), pad = btn.width * 0.08;
      if (state === 'alu' ? e.clientX < btn.left - pad : e.clientX > btn.right + pad) want = 'home';
    }
    queue(want, want === 'home' ? 40 : 110);
  }, { passive: true });
  // the menu and the window edge are outside the hero, so they need their own event
  hero.addEventListener('pointerleave', function (e) {
    if (e.pointerType === 'mouse' && canHover.matches) leaveCard();
  });

  // First click opens a side; once it is open a click anywhere in the hero continues to that system's page.
  hero.addEventListener('click', function (e) {
    var t = e.target.closest('[data-go]');
    var recent = Date.now() - lastChange < 700;           // ignore clicks while the pan is still running
    if (t) {
      var go = t.getAttribute('data-go');
      if (t.tagName === 'A' && state === go) { if (recent) e.preventDefault(); return; }   // already open → follow the link
      if (t.tagName === 'A') e.preventDefault();
      setState(go);
    } else if (!inCard(e)) {
      return;                                             // clicks on the white space do nothing
    } else if (state === 'home') {
      var r = card.getBoundingClientRect();
      setState(e.clientX - r.left < r.width / 2 ? 'upvc' : 'alu');
    } else if (!recent) {
      window.location.href = PAGES[state];
    }
  });

  document.querySelector('.nav__logo').addEventListener('click', function (e) {
    if (state !== 'home') { e.preventDefault(); setState('home'); window.scrollTo({ top: 0, behavior: 'smooth' }); }
  });

  // Touch: tap the outer thirds to move, swipe left/right
  var sx = null;
  hero.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
  hero.addEventListener('touchend', function (e) {
    if (sx === null) return;
    var dx = e.changedTouches[0].clientX - sx; sx = null;
    if (Math.abs(dx) < 50) return;
    if (dx < 0) setState(state === 'upvc' ? 'home' : 'alu');     // swipe left  → scene moves left
    else        setState(state === 'alu'  ? 'home' : 'upvc');    // swipe right → scene moves right
  }, { passive: true });

  window.addEventListener('resize', layout);
  if (window.ResizeObserver) new ResizeObserver(layout).observe(document.body);   // scrollbar appearing/disappearing
  layout();
  // allow QA / deep links:  index.html#state=alu
  var m = /state=(home|alu|upvc)/.exec(location.hash);
  if (m) { hero.style.setProperty('--dur', '1ms'); setState(m[1]); hero.dataset.text = m[1]; hero.classList.remove('txt-out'); clearTimeout(textT); requestAnimationFrame(function () { hero.style.removeProperty('--dur'); }); }

  /* pictures and links cannot be dragged, so no see-through thumbnail follows the mouse */
  document.addEventListener('dragstart', function (e) {
    var el = e.target.nodeType === 1 ? e.target : e.target.parentElement;
    if (el && el.closest('.nav, #top, .places, .footer')) e.preventDefault();
  });

  /* ------------------------------------------------- SMOOTH SCROLL (Lenis) */
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var lenis = null;
  if (window.Lenis && !reduce && !heroOnly) {
    lenis = new Lenis({ duration: 1.15, easing: function (t) { return Math.min(1, 1.001 - Math.pow(2, -10 * t)); }, smoothWheel: true });
    (function raf(t) { lenis.raf(t); requestAnimationFrame(raf); })(0);
    // in-page links glide too
    document.addEventListener('click', function (e) {
      var a = e.target.closest('a[href^="#"]');
      if (!a || a.hasAttribute('data-go')) return;
      var id = a.getAttribute('href');
      var el = id.length > 1 && document.querySelector(id);
      if (id === '#top') { e.preventDefault(); lenis.scrollTo(0); }
      else if (el) { e.preventDefault(); lenis.scrollTo(el, { offset: 0 }); }
    });
  }

  /* ------------------------------------------------- NAVBAR + hero cover */
  var explore = document.querySelector('.explore');
  var readyT;
  function exploreProgress() {
    if (!explore) return;
    if (reduce) { explore.classList.add('is-ready'); return; }
    var r = explore.getBoundingClientRect(), total = Math.max(1, r.height - window.innerHeight);
    var t = Math.max(0, Math.min(1, -r.top / total));
    var sv = Math.max(0, Math.min(1, t / 0.5));                 // the picture zooms out / shrinks / blurs
    explore.style.setProperty('--s', sv.toFixed(3));
    if (sv >= 0.985) {                                          // once it has settled, all pointers pop together after a short beat
      if (!explore.classList.contains('is-ready') && !readyT) readyT = setTimeout(function () { explore.classList.add('is-ready'); readyT = null; }, 260);
    } else if (sv < 0.9) {
      clearTimeout(readyT); readyT = null; explore.classList.remove('is-ready');
    }
  }
  window.addEventListener('resize', exploreProgress);
  var nav = document.getElementById('nav'), lastY = window.scrollY, navTick = false;
  function navScroll() {
    var y = window.scrollY, dy = y - lastY;
    nav.classList.toggle('is-solid', y > 40);
    if (y < 80) nav.classList.remove('is-hidden');
    else if (dy > 6) nav.classList.add('is-hidden');
    else if (dy < -6) nav.classList.remove('is-hidden');
    if (Math.abs(dy) > 6 || y < 80) lastY = y;
    // the hero stays pinned; the next section slides over it, so dim / ease it back as it is covered
    var p = Math.max(0, Math.min(1, y / Math.max(1, hero.offsetHeight)));
    hero.style.setProperty('--p', p.toFixed(3));
    exploreProgress();
    navTick = false;
  }
  window.addEventListener('scroll', function () { if (!navTick) { navTick = true; requestAnimationFrame(navScroll); } }, { passive: true });
  navScroll();

  /* ------------------------------------------------- REVEAL ON SCROLL */
  (function () {
    var groups = [
      ['.showcase__track', 0], ['.showcase__tabs', 120], ['.explore__bg', 0],
      ['.factory img', 0],
      ['.faq__item', 90], ['.faq__more', 0],
      ['.infra__intro > *', 80], ['.infra__card', 110], ['.infra__note', 0],
      ['.cta__copy > *', 70], ['.card', 150],
      ['.footer__brand, .footer__col', 100], ['.footer__legal', 0]
    ];
    var els = [];
    groups.forEach(function (g) {
      Array.prototype.forEach.call(document.querySelectorAll(g[0]), function (el, i) {
        el.classList.add('reveal'); el.style.setProperty('--d', (i * g[1]) + 'ms'); els.push(el);
      });
    });
    if (!('IntersectionObserver' in window) || reduce) { els.forEach(function (el) { el.classList.add('in'); }); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    els.forEach(function (el) { io.observe(el); });
  })();

  /* ------------------------------------------------- SHOWCASE */
  // Stock photography Section photos live in assets/showcase/.
  var SETS = {
    alu: [
      { t: 'Slim sightlines', d: 'Ultra-thin frames for unobstructed panoramic views.', img: 'assets/showcase/alu-1.jpg', tone: '#6b5a58' },
      { t: 'Extreme durability', d: 'High-grade aluminium resists warping, cracking, and bending for decades.', img: 'assets/showcase/alu-2.jpg', tone: '#3d4a68' },
      { t: 'Zero maintenance', d: 'Powder-coated finishes don’t need repainting, and can be cleaned easily.', img: 'assets/showcase/alu-3.jpg', tone: '#7a4a48' },
      { t: 'Superior weatherproofing', d: 'Precision-engineered seals offer protection from rain, dust and extreme heat.', img: 'assets/showcase/alu-4.jpg', tone: '#b79a7a' },
      { t: 'Corrosion resistant', d: 'Rust-proof metal resists moisture and oxidation, looking fresh for a lifetime.', img: 'assets/showcase/alu-5.jpg', tone: '#6f7a62' },
      { t: 'Eco-friendly', d: '100% recyclable material retains structural integrity without compromising on quality.', img: 'assets/showcase/alu-6.jpg', tone: '#4b4f52' }
    ],
    upvc: [
      { t: 'Casement windows', d: 'Weather-tight design with lasting comfort and easy maintenance.', img: 'assets/showcase/upvc-1.jpg', tone: '#8d8b84' },
      { t: 'Georgian Bars Windows', d: 'Classic grille detailing with timeless charm and modern functionality.',                   img: 'assets/showcase/upvc-3.jpg', tone: '#8c6d6a' },
      { t: 'Sliding windows',  d: 'Smooth operation, space-saving design, and contemporary elegance.',               img: 'assets/showcase/upvc-2.jpg', tone: '#7c8577' },
      { t: 'Tilt Windows',      d: 'Controlled ventilation with practical functionality and refined design',                      img: 'assets/showcase/upvc-4.jpg', tone: '#6c6573' },
      { t: 'Sliding doors',    d: 'Expansive views with effortless movement and seamless connectivity.',           img: 'assets/showcase/upvc-6.jpg', tone: '#b9a994' },
      { t: 'Wood-Finish Windows',       d: 'The warmth of wood with the durability of uPVC.',               img: 'assets/showcase/upvc-5.jpg', tone: '#a08a6c' }
    ]
  };
  var track = document.getElementById('track');
  var showbg = document.getElementById('showbg');
  var currentSet = 'alu', active = 2, hoverT;
  function src(s, i) { return s.img || 'assets/sections/slide-' + (i + 1) + '.png'; }

  function renderTrack() {
    track.innerHTML = ''; showbg.innerHTML = '';
    SETS[currentSet].forEach(function (s, i) {
      var li = document.createElement('div');
      li.className = 'slide' + (i === active ? ' is-active' : '');
      li.setAttribute('role', 'listitem');
      li.innerHTML = '<button type="button" class="slide__img" aria-label=""><img alt="" loading="lazy"></button>' +
                     '<div class="slide__cap"><h3></h3><p></p></div>';
      var btn = li.querySelector('button');
      btn.style.setProperty('--tone', s.tone);
      btn.setAttribute('aria-label', s.t);
      li.querySelector('img').src = src(s, i);
      li.querySelector('h3').textContent = s.t;
      li.querySelector('p').textContent = s.d;
      // hover (with a tiny intent delay so a fast pass-over doesn't jitter) · click/focus for touch & keyboard
      li.addEventListener('mouseenter', function () { clearTimeout(hoverT); hoverT = setTimeout(function () { setActive(i); }, 70); });
      li.addEventListener('mouseleave', function () { clearTimeout(hoverT); });
      btn.addEventListener('click', function () { setActive(i); });
      btn.addEventListener('focus', function () { setActive(i); });
      track.appendChild(li);

      var bg = document.createElement('img');
      bg.alt = ''; bg.src = src(s, i); if (i === active) bg.className = 'is-on';
      showbg.appendChild(bg);
    });
  }
  function setActive(i) {
    if (i === active) return;
    active = i;
    Array.prototype.forEach.call(track.children, function (el, n) { el.classList.toggle('is-active', n === i); });
    Array.prototype.forEach.call(showbg.children, function (el, n) { el.classList.toggle('is-on', n === i); });
  }
  var switching;
  document.querySelectorAll('.showcase__tabs button').forEach(function (b) {
    b.addEventListener('click', function () {
      if (b.dataset.set === currentSet) return;
      document.querySelectorAll('.showcase__tabs button').forEach(function (x) {
        var on = x === b; x.classList.toggle('is-active', on); x.setAttribute('aria-selected', on);
      });
      currentSet = b.dataset.set; active = 2;
      // minimal transition: current row fades down & out, new row fades up in a short stagger
      track.classList.add('is-out'); showbg.classList.add('is-out');
      clearTimeout(switching);
      switching = setTimeout(function () {
        renderTrack();
        Array.prototype.forEach.call(track.children, function (el, i) { el.style.setProperty('--i', i); el.classList.add('is-in'); });
        void track.offsetWidth;
        track.classList.remove('is-out'); showbg.classList.remove('is-out');
        setTimeout(function () { Array.prototype.forEach.call(track.children, function (el) { el.classList.remove('is-in'); }); }, 700);
      }, 240);
    });
  });
  renderTrack();

  /* ------------------------------------------------ ACCORDION */
  var ITEMS = [
    { i: 'eye', t: 'You dream it. We craft it.', tone: '#a98d74', img: 'assets/explore/x1.jpg',
      p: 'Custom-engineered windows and doors tailored to match your vision.' },
    { i: 'medal', t: 'Excellence meets endurance.', tone: '#9a8f84', img: 'assets/explore/x2.jpg',
      p: 'Precision-built aluminium frames designed for quality and robustness.' },
    { i: 'cart', t: 'Anything. And everything.', tone: '#8d9a94', img: 'assets/explore/x3.jpg',
      p: 'A comprehensive lineup of impressive styles and finishes.' },
    { i: 'smile', t: 'Stellar service, start to finish.', tone: '#a1998c', img: 'assets/explore/x4.jpg',
      p: 'Seamless execution from initial measurement to installation.' },
    { i: 'guide', t: 'Be guided by pros.', tone: '#8f94a0', img: 'assets/explore/x5.jpg',
      p: 'Expert advice to help you pick the perfect windows.' },
    { i: 'chat', t: 'Solid support. Now and forever.', tone: '#a39382', img: 'assets/explore/x6.jpg',
      p: 'Dependable after-sales care and responsive service beyond installation.' }
  ];
  /* ---- explore: pointers (tabs) switch the card */
  var xtabs = document.getElementById('xtabs'), xcard = document.getElementById('xcard');
  var xi = 0;
  function showItem(n) {
    xi = n;
    Array.prototype.forEach.call(xtabs.children, function (b, k) { b.classList.toggle('is-active', k === n); b.setAttribute('aria-selected', k === n); });
    xcard.classList.add('is-swap');
    setTimeout(function () {
      document.getElementById('xtitle').textContent = ITEMS[n].t;
      document.getElementById('xdesc').textContent = ITEMS[n].p;
      var im = document.getElementById('ximg');
      im.style.backgroundImage = 'url(' + ITEMS[n].img + ')'; im.setAttribute('aria-label', ITEMS[n].t);
      xcard.classList.remove('is-swap');
    }, 180);
  }
  ITEMS.forEach(function (it, n) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'explore__tab'; b.setAttribute('role', 'tab'); b.setAttribute('aria-label', it.t);
    b.style.setProperty('--i', n);
    b.innerHTML = '<img src="assets/icons/acc-' + (n + 1) + '.png" alt="">';
    b.addEventListener('click', function () { showItem(n); });
    xtabs.appendChild(b);
  });
  showItem(0);
  document.getElementById('xtitle').textContent = ITEMS[0].t;

  /* ---- FAQ accordion */
  document.querySelectorAll('.faq__item').forEach(function (item) {
    item.querySelector('.faq__q').addEventListener('click', function () {
      var open = !item.classList.contains('is-open');
      document.querySelectorAll('.faq__item').forEach(function (x) { x.classList.remove('is-open'); x.querySelector('.faq__q').setAttribute('aria-expanded', 'false'); });
      if (open) { item.classList.add('is-open'); this.setAttribute('aria-expanded', 'true'); }
    });
  });

  /* ------------------------------------------------- CONTACT SCALE */
  // Contact block is shown 25% larger than the 1326px design, shrinking only as far as needed so the copy never meets the form.
  var cta = document.getElementById('contact');
  function scaleCta() {
    var vw = cta.clientWidth;
    var z = Math.max(0.6, Math.min(1.25, vw / 1326));
    cta.style.setProperty('--z', z.toFixed(3));
  }
  scaleCta();
  if (window.ResizeObserver) new ResizeObserver(scaleCta).observe(document.body);

  /* ------------------------------------------------- LEAD FORM */
  var form = document.getElementById('lead');
  var phone = form.elements.phone;
  // A mobile number is 10 digits. A 0 (or +91) typed in front is accepted and removed, so only the 10 digits are sent.
  function cleanPhone(value) {
    var digits = value.replace(/[\s().-]/g, '').replace(/^\+91/, '').replace(/^0/, '');
    return /^[1-9]\d{9}$/.test(digits) ? digits : '';
  }
  function checkPhone() {
    phone.setCustomValidity(!phone.value || cleanPhone(phone.value) ? '' : 'Please enter a 10-digit mobile number.');
  }
  phone.addEventListener('input', checkPhone);
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    checkPhone();                                    // also covers numbers filled in by the browser
    if (!form.reportValidity()) return;
    phone.value = cleanPhone(phone.value);           // what gets sent: the 10 digits, without the 0
    // TODO: POST to your CRM / form endpoint
    document.getElementById('lead-ok').hidden = false;
    form.reset();
  });

  /* ------------------------------------------------- GET A FREE QUOTE (hero-only homepage) */
  // The quote banner is hidden. "Get a Free Quote" opens it and glides down to it; scrolling alone never shows it,
  // and it closes again once the visitor is back at the top.
  if (heroOnly) {
    var quoteOpen = false, quoteSeen = false;
    document.addEventListener('click', function (e) {
      var a = e.target.closest('a[href="#contact"]');
      if (!a) return;
      e.preventDefault();
      document.body.classList.add('show-quote'); quoteOpen = true; quoteSeen = false;
      scaleCta();
      window.scrollTo({ top: cta.getBoundingClientRect().top + window.scrollY, behavior: reduce ? 'auto' : 'smooth' });
    });
    window.addEventListener('scroll', function () {
      if (!quoteOpen) return;
      if (window.scrollY > 200) quoteSeen = true;
      else if (quoteSeen && window.scrollY < 4) { document.body.classList.remove('show-quote'); quoteOpen = false; }
    }, { passive: true });
  }

  /* ------------------------------------------------- ZAK EXPO POP-UP
     Opens once per visit on the homepage and hides itself for good after the expo ends.
     To change the date, edit EXPO_END (India time). */
  var EXPO_END = '2026-12-12T23:59:59+05:30';
  var expo = document.getElementById('expo');
  if (expo && Date.now() <= Date.parse(EXPO_END)) {
    var expoSeen = false;
    try { expoSeen = sessionStorage.getItem('pws-expo') === '1'; } catch (e) {}
    if (!expoSeen) {
      var expoClose = function () {
        expo.classList.remove('is-open');
        setTimeout(function () { expo.hidden = true; }, 360);
        document.removeEventListener('keydown', expoKey);
        try { sessionStorage.setItem('pws-expo', '1'); } catch (e) {}
      };
      var expoKey = function (e) { if (e.key === 'Escape') expoClose(); };
      setTimeout(function () {
        if (Date.now() > Date.parse(EXPO_END)) return;
        expo.hidden = false;
        requestAnimationFrame(function () { expo.classList.add('is-open'); });
        expo.querySelector('.expo__x').focus({ preventScroll: true });
        document.addEventListener('keydown', expoKey);
      }, 1200);
      // "Meet us" closes the pop-up and also opens the quote form (that click is handled further down)
      expo.addEventListener('click', function (e) { if (e.target === expo || e.target.closest('.expo__x, .expo__go')) expoClose(); });
    }
  }
})();
