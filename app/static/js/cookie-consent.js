(function () {
  'use strict';
  const KEY = 'bvg-cookie-consent-v1';
  const banner = document.getElementById('cookie-consent');
  if (!banner) return;
  const panel = document.getElementById('cookie-settings-panel');
  const analyticsChoice = document.getElementById('analytics-choice');
  let saved = (() => { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (_) { return null; } })();
  const makeId = () => {
    if (window.crypto && crypto.randomUUID) return crypto.randomUUID().replace(/-/g, '');
    return 'v' + Date.now().toString(36) + Math.random().toString(36).slice(2);
  };
  const gaId = banner.dataset.gaId;
  let gaLoaded = false;
  function loadGa() {
    if (!gaId) return;
    window['ga-disable-' + gaId] = false;
    if (gaLoaded) return;
    gaLoaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', gaId);
    const script = document.createElement('script');
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(gaId);
    document.head.appendChild(script);
  }
  function stopGa() {
    if (!gaId) return;
    window['ga-disable-' + gaId] = true;
    document.cookie.split(';').map(c => c.split('=')[0].trim()).filter(n => n === '_ga' || n.startsWith('_ga_')).forEach(n => {
      const parts = location.hostname.split('.');
      ['', ...parts.map((_, i) => '; domain=.' + parts.slice(i).join('.'))].forEach(d => {
        document.cookie = n + '=; Max-Age=0; path=/' + d;
      });
    });
  }
  function trackPage() {
    if (!saved || saved.analytics !== true) return;
    let visitorId = localStorage.getItem('bvg-anonymous-visitor');
    if (!visitorId) { visitorId = makeId(); localStorage.setItem('bvg-anonymous-visitor', visitorId); }
    fetch('/api/analytics/pageview', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ visitor_id: visitorId, path: location.pathname })
    }).catch(() => {});
  }
  function persist(analytics) {
    const choice = { essential: true, analytics: !!analytics, savedAt: new Date().toISOString() };
    saved = choice;
    localStorage.setItem(KEY, JSON.stringify(choice));
    banner.hidden = true;
    if (choice.analytics) { window.__bvgConsent = choice; loadGa(); trackPage(); }
    else { stopGa(); localStorage.removeItem('bvg-anonymous-visitor'); window.__bvgConsent = choice; }
  }
  if (saved) { window.__bvgConsent = saved; if (saved.analytics) { loadGa(); trackPage(); } }
  else banner.hidden = false;
  document.getElementById('cookie-accept')?.addEventListener('click', () => persist(true));
  document.getElementById('cookie-reject')?.addEventListener('click', () => persist(false));
  document.getElementById('cookie-settings')?.addEventListener('click', () => { panel.hidden = !panel.hidden; analyticsChoice.checked = !!(saved && saved.analytics); });
  document.getElementById('cookie-save')?.addEventListener('click', () => persist(analyticsChoice.checked));
  document.querySelectorAll('[data-open-cookie-settings]').forEach(el => el.addEventListener('click', () => { banner.hidden = false; panel.hidden = false; analyticsChoice.checked = !!(window.__bvgConsent && window.__bvgConsent.analytics); }));
})();
