/*
 * TravizPeru — seasonal Christmas touches (Dec 2026 – Jan 2027)
 * ------------------------------------------------------------
 * Self-contained: injects its own CSS and markup. Nothing else on the site depends on it.
 * - Only runs between START and END below, so it switches itself off after the season.
 * - Preview any day with ?xmas=1, hide with ?xmas=0.
 * - To remove completely: delete this file and the
 *   <script src="/assets/seasonal/christmas.js" defer></script> line from the pages.
 */
(function () {
  'use strict';
  var START = new Date(2026, 11, 1);   // 1 Dec 2026
  var END = new Date(2027, 0, 7);      // until end of 6 Jan 2027 (Epiphany)

  var q = new URLSearchParams(location.search).get('xmas');
  var now = new Date();
  if (q === '0') return;
  if (q !== '1' && (now < START || now >= END)) return;

  var KEY = 'tp-xmas-2026-closed';
  try { if (q !== '1' && localStorage.getItem(KEY) === '1') return; } catch (e) {}

  var TEXT = {
    en: { msg: "Season’s Greetings from Peru", sub: 'Private Christmas & New Year journeys', cta: 'Plan yours', href: '/christmas-new-year-machu-picchu/', close: 'Close' },
    es: { msg: 'Felices Fiestas desde Perú', sub: 'Viajes privados de Navidad y Año Nuevo', cta: 'Cotizar mi viaje', href: '/?lang=es#contact', close: 'Cerrar' },
    pt: { msg: 'Boas Festas do Peru', sub: 'Viagens privadas de Natal e Ano Novo', cta: 'Planejar a viagem', href: '/#contact', close: 'Fechar' },
    zh: { msg: '来自秘鲁的节日问候', sub: '私人定制的圣诞与新年之旅', cta: '了解详情', href: '/zh/christmas-new-year-machu-picchu/', close: '关闭' },
    ja: { msg: 'ペルーより季節のご挨拶', sub: 'プライベートなクリスマス・年末年始の旅', cta: '詳しく見る', href: '/ja/christmas-new-year-machu-picchu/', close: '閉じる' }
  };
  function lang() {
    var l = (document.documentElement.lang || 'en').toLowerCase().slice(0, 2);
    return TEXT[l] ? l : 'en';
  }

  var css = '' +
    '.tp-xmas-bar{position:relative;z-index:250;display:flex;align-items:center;justify-content:center;gap:.7rem;min-height:40px;padding:.5rem 3rem;' +
      'background:#1F3A2E;color:#F3EBD8;font-family:"Inter",system-ui,sans-serif;font-size:.8rem;letter-spacing:.02em;line-height:1.35;text-align:center;' +
      'border-bottom:1px solid rgba(201,165,74,.55)}' +
    '.tp-xmas-bar .tp-xmas-star{width:13px;height:13px;flex:0 0 13px;fill:#C9A54A}' +
    '.tp-xmas-bar .tp-xmas-msg{font-family:"Libre Baskerville",Georgia,serif;font-style:italic;font-size:.88rem;color:#fff}' +
    '.tp-xmas-bar .tp-xmas-sep{color:#C9A54A}' +
    '.tp-xmas-bar a.tp-xmas-cta{color:#E2C778;font-weight:600;text-decoration:underline;text-underline-offset:3px;white-space:nowrap}' +
    '.tp-xmas-bar a.tp-xmas-cta:hover{color:#fff}' +
    '.tp-xmas-bar .tp-xmas-close{position:absolute;right:.9rem;top:50%;transform:translateY(-50%);background:none;border:0;color:rgba(243,235,216,.75);font-size:1.15rem;line-height:1;cursor:pointer;padding:.3rem .4rem}' +
    '.tp-xmas-bar .tp-xmas-close:hover{color:#fff}' +
    '.tp-xmas-glints{position:absolute;inset:0;z-index:1;overflow:hidden;pointer-events:none}' +
    '.tp-xmas-glints i{position:absolute;top:-12px;display:block;border-radius:50%;background:radial-gradient(circle,#FFF4D6 0%,rgba(226,199,120,.85) 45%,rgba(226,199,120,0) 72%);opacity:0;' +
      'animation:tpXmasFall linear infinite}' +
    '@keyframes tpXmasFall{0%{transform:translate3d(0,0,0);opacity:0}12%{opacity:.85}85%{opacity:.6}100%{transform:translate3d(24px,105vh,0);opacity:0}}' +
    '@media (max-width:640px){.tp-xmas-bar{padding:.5rem 2.2rem .5rem .8rem;gap:.45rem;font-size:.74rem}.tp-xmas-bar .tp-xmas-star:last-of-type{display:none}.tp-xmas-bar .tp-xmas-msg{font-size:.8rem;white-space:nowrap}.tp-xmas-bar .tp-xmas-sub,.tp-xmas-bar .tp-xmas-sep.s1{display:none}.tp-xmas-glints i:nth-child(n+9){display:none}}' +
    '@media (prefers-reduced-motion:reduce){.tp-xmas-glints{display:none}}' +
    '@media print{.tp-xmas-bar,.tp-xmas-glints{display:none}}';

  var STAR = '<svg class="tp-xmas-star" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 0l2.6 9.4L24 12l-9.4 2.6L12 24l-2.6-9.4L0 12l9.4-2.6z"/></svg>';

  function run() {
    var style = document.createElement('style');
    style.id = 'tp-xmas-css';
    style.textContent = css;
    document.head.appendChild(style);

    var bar = document.createElement('div');
    bar.className = 'tp-xmas-bar';
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', 'Season’s greetings');
    document.body.insertBefore(bar, document.body.firstChild);

    function render() {
      var t = TEXT[lang()];
      var onPage = location.pathname.indexOf('christmas-new-year-machu-picchu') !== -1;
      bar.innerHTML = STAR +
        '<span class="tp-xmas-msg"></span>' +
        '<span class="tp-xmas-sep s1">·</span><span class="tp-xmas-sub"></span>' +
        (onPage ? '' : '<span class="tp-xmas-sep">·</span><a class="tp-xmas-cta"></a>') +
        STAR +
        '<button type="button" class="tp-xmas-close">×</button>';
      bar.querySelector('.tp-xmas-msg').textContent = t.msg;
      bar.querySelector('.tp-xmas-sub').textContent = t.sub;
      var a = bar.querySelector('.tp-xmas-cta');
      if (a) { a.textContent = t.cta; a.href = t.href; }
      var b = bar.querySelector('.tp-xmas-close');
      b.setAttribute('aria-label', t.close);
      b.addEventListener('click', close);
    }
    render();

    // Pages whose nav is position:fixed at the top (e.g. the homepage) get pushed below the bar.
    var fixed = [];
    Array.prototype.forEach.call(document.querySelectorAll('body > nav, body > header'), function (el) {
      var cs = getComputedStyle(el);
      if (cs.position === 'fixed' && parseFloat(cs.top) === 0) fixed.push(el);
    });
    function place() {
      var h = bar.isConnected ? bar.offsetHeight : 0;
      var off = Math.max(0, h - window.scrollY);
      fixed.forEach(function (el) { el.style.top = off + 'px'; });
    }
    if (fixed.length) {
      place();
      window.addEventListener('scroll', place, { passive: true });
      window.addEventListener('resize', place);
    }

    // Homepage language switch (EN/ES) changes <html lang>; keep the bar in step.
    if (window.MutationObserver) {
      new MutationObserver(render).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    }

    // Soft golden glints over the homepage hero photo (CSS only, off for reduced motion).
    var hero = document.getElementById('hero');
    if (hero) {
      var g = document.createElement('div');
      g.className = 'tp-xmas-glints';
      g.setAttribute('aria-hidden', 'true');
      var html = '';
      for (var i = 0; i < 16; i++) {
        var size = 3 + ((i * 7) % 5);
        var left = (i * 61 + 7) % 100;
        var dur = 14 + ((i * 5) % 10);
        var delay = -((i * 3.7) % dur).toFixed(1);
        html += '<i style="left:' + left + '%;width:' + size + 'px;height:' + size + 'px;animation-duration:' + dur + 's;animation-delay:' + delay + 's"></i>';
      }
      g.innerHTML = html;
      var overlay = hero.querySelector('.hero-overlay');
      if (overlay && overlay.nextSibling) hero.insertBefore(g, overlay.nextSibling); else hero.appendChild(g);
    }

    function close() {
      try { localStorage.setItem(KEY, '1'); } catch (e) {}
      bar.remove();
      fixed.forEach(function (el) { el.style.top = ''; });
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
