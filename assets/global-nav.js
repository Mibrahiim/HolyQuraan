/* HolyQuraan.live global navigation — injected on every page except the homepage.
   Design: original vanilla CSS/JS inspired by HyperUI (MIT) component patterns
   (announcement bar, sticky header, pill nav, badges, cards, footer) — see
   assets/hyperui.css. English is the primary label; Arabic is a smaller
   secondary label. French/German/Spanish pages keep their language primary
   with Arabic secondary, preserving localization and SEO. */
(function () {
  if (document.getElementById('hq-global-nav')) return;
  var lang = (document.documentElement.lang || 'en').slice(0, 2).toLowerCase();
  var labels = {
    en: { home: 'Home', makkah: 'Makkah Live', madinah: 'Madinah Live', surahs: 'Surahs', ayah: 'Daily Ayah', adhkar: 'Morning Adhkar', ramadan: 'Ramadan 2027', stories: 'Quranic Stories', readers: 'Readers', guides: 'Guides', menu: 'Menu' },
    fr: { home: 'Accueil', makkah: 'Makkah en direct', madinah: 'Madinah en direct', surahs: 'Sourates', ayah: 'Verset du jour', adhkar: 'Adhkar du matin', ramadan: 'Ramadan 2027', stories: 'Récits coraniques', readers: 'Récitateurs', guides: 'Guides', menu: 'Menu' },
    de: { home: 'Start', makkah: 'Makkah Live', madinah: 'Madinah Live', surahs: 'Suren', ayah: 'Vers des Tages', adhkar: 'Morgen-Adhkar', ramadan: 'Ramadan 2027', stories: 'Koranische Geschichten', readers: 'Rezitatoren', guides: 'Ratgeber', menu: 'Menü' },
    es: { home: 'Inicio', makkah: 'Makkah en vivo', madinah: 'Madinah en vivo', surahs: 'Suras', ayah: 'Versículo del día', adhkar: 'Adhkar de la mañana', ramadan: 'Ramadán 2027', stories: 'Relatos coránicos', readers: 'Recitadores', guides: 'Guías', menu: 'Menú' }
  };
  var t = labels[lang] || labels.en;
  function ar(text) { return ' <span class="hq-ar" lang="ar" dir="rtl">' + text + '</span>'; }
  var links = [
    ['/', '🏠 ' + t.home + ar('الرئيسية')],
    ['/makkah-live.html', '🕋 ' + t.makkah + ar('مكة')],
    ['/madinah-live.html', '🕌 ' + t.madinah + ar('المدينة')],
    ['/surahs.html', '📜 ' + t.surahs + ar('السور')],
    ['/ayah-of-the-day.html', '✨ ' + t.ayah + ar('آية اليوم')],
    ['/morning-adhkar.html', '🌅 ' + t.adhkar + ar('أذكار الصباح')],
    ['/ramadan-2027.html', '🌙 ' + t.ramadan + ar('رمضان')],
    ['/quranic-stories-comparative.html', '📚 ' + t.stories + ar('قصص قرآنية')],
    ['/readers.html', '🎙️ ' + t.readers + ar('القراء')],
    ['/guides.html', '🧭 ' + t.guides + ar('الأدلة')]
  ];
  var path = location.pathname.replace(/\/+$/, '') || '/';
  var style = document.createElement('style');
  style.textContent =
    '#hq-announcement{background:linear-gradient(90deg,#052e22,#065f46,#052e22);color:#e7f4ec;text-align:center;font:600 .85rem/1.5 Inter,system-ui,sans-serif;padding:.55rem 1rem}' +
    '#hq-announcement strong{color:#f3d97b}#hq-announcement .hq-ar{font-size:.82em;opacity:.85;margin-inline-start:.5em}' +
    '#hq-global-nav{position:sticky;top:0;z-index:999;background:rgba(5,46,34,.94);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);border-bottom:1px solid rgba(201,162,39,.45);box-shadow:0 10px 30px -18px rgba(0,0,0,.55);font-family:Inter,system-ui,-apple-system,sans-serif}' +
    '#hq-global-nav .hq-bar{max-width:1180px;margin:0 auto;padding:.8rem 1.1rem;display:flex;flex-wrap:wrap;align-items:center;gap:.7rem 1.2rem}' +
    '#hq-global-nav .hq-brand{display:flex;align-items:center;gap:.65rem;color:#fff;text-decoration:none;line-height:1.15}' +
    '#hq-global-nav .hq-mark{display:grid;place-items:center;width:2.5rem;height:2.5rem;border-radius:.8rem;background:linear-gradient(145deg,#f3d97b,#c9a227);font-size:1.25rem;box-shadow:inset 0 1px 0 rgba(255,255,255,.6)}' +
    '#hq-global-nav .hq-brand strong{display:block;font-size:1.08rem;letter-spacing:-.01em}' +
    '#hq-global-nav .hq-brand .hq-ar{display:block;font-size:.76rem;color:#bfe3d2;font-weight:400}' +
    '#hq-global-nav .hq-live{display:inline-flex;align-items:center;gap:.45rem;border:1px solid rgba(255,255,255,.35);background:rgba(255,255,255,.12);color:#fff;border-radius:999px;padding:.32rem .75rem;font-size:.74rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase}' +
    '#hq-global-nav .hq-live i{width:.5rem;height:.5rem;border-radius:50%;background:#4ade80;box-shadow:0 0 0 0 rgba(74,222,128,.7);animation:hqPulse 2s infinite}' +
    '@keyframes hqPulse{70%{box-shadow:0 0 0 .5rem rgba(74,222,128,0)}100%{box-shadow:0 0 0 0 rgba(74,222,128,0)}}' +
    '#hq-global-nav nav{display:flex;flex-wrap:wrap;gap:.35rem;margin-inline-start:auto}' +
    '#hq-global-nav nav a{color:#dcefe4;text-decoration:none;font-weight:600;font-size:.92rem;padding:.5rem .8rem;border-radius:999px;border:1px solid transparent;transition:background .18s,color .18s,border-color .18s}' +
    '#hq-global-nav nav a:hover,#hq-global-nav nav a:focus-visible{background:rgba(255,255,255,.12);color:#fff;border-color:rgba(255,255,255,.25)}' +
    '#hq-global-nav nav a[aria-current=page]{background:#fff;color:#052e22}' +
    '#hq-global-nav .hq-ar{font-size:.68em;font-weight:400;opacity:.78}' +
    '#hq-global-nav .hq-langs{display:flex;gap:.3rem}' +
    '#hq-global-nav .hq-langs a{color:#bfe3d2;text-decoration:none;font-size:.82rem;font-weight:700;border:1px solid rgba(255,255,255,.28);border-radius:999px;padding:.32rem .6rem}' +
    '#hq-global-nav .hq-langs a:hover{color:#fff;background:rgba(255,255,255,.12)}' +
    '#hq-global-nav .hq-toggle{display:none;margin-inline-start:auto;background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.35);border-radius:.7rem;padding:.5rem .85rem;font:inherit;font-weight:700;cursor:pointer}' +
    '.card,.feature-card,.tool-card,.surah-card{border-radius:1.25rem;box-shadow:0 1px 2px rgba(5,46,34,.06),0 12px 32px -16px rgba(5,46,34,.22);transition:transform .2s,box-shadow .2s,border-color .2s}' +
    'a.card:hover,a.feature-card:hover,a.tool-card:hover,a.surah-card:hover{transform:translateY(-4px);box-shadow:0 2px 4px rgba(5,46,34,.06),0 24px 44px -18px rgba(5,46,34,.32)}' +
    '#hq-global-footer{background:#052e22;color:#cfe8da;padding:2.6rem 1.25rem 2rem;margin-top:3.5rem;font-family:Inter,system-ui,sans-serif}' +
    '#hq-global-footer .hq-foot{max-width:1180px;margin:0 auto}' +
    '#hq-global-footer strong{color:#fff;font-size:1.05rem}#hq-global-footer .hq-ar{font-size:.78em;color:#bfe3d2}' +
    '#hq-global-footer nav{display:flex;flex-wrap:wrap;gap:.5rem 1.3rem;margin:1.1rem 0}' +
    '#hq-global-footer a{color:#e7f4ec;text-decoration:none}#hq-global-footer a:hover{color:#f3d97b;text-decoration:underline}' +
    '#hq-global-footer p{color:#9fc6b2;font-size:.9rem;line-height:1.65}' +
    '@media(max-width:900px){#hq-global-nav .hq-toggle{display:block}#hq-global-nav nav{display:none;width:100%;margin:0;flex-direction:column}#hq-global-nav nav.hq-open{display:flex}#hq-global-nav nav a{padding:.7rem .9rem}}' +
    '@media(prefers-reduced-motion:reduce){#hq-global-nav *,#hq-announcement *{animation:none!important;transition:none!important}}';
  document.head.appendChild(style);
  var announcement = document.createElement('div');
  announcement.id = 'hq-announcement';
  announcement.innerHTML = '<strong>Live 24/7</strong> — Holy Quran recitation from Makkah &amp; Madinah' + ar('القرآن الكريم بث مباشر');
  var header = document.createElement('header');
  header.id = 'hq-global-nav';
  header.setAttribute('dir', 'ltr');
  var navLinks = links.map(function (l) {
    var current = (l[0] === path || (l[0] !== '/' && path.indexOf(l[0]) === 0)) ? ' aria-current="page"' : '';
    return '<a href="' + l[0] + '"' + current + '>' + l[1] + '</a>';
  }).join('');
  header.innerHTML =
    '<div class="hq-bar">' +
    '<a class="hq-brand" href="/" aria-label="HolyQuraan.live — home"><span class="hq-mark" aria-hidden="true">🕋</span><span><strong>HolyQuraan.live</strong>' + ar('القرآن الكريم') + '</span></a>' +
    '<span class="hq-live"><i aria-hidden="true"></i>Live</span>' +
    '<button class="hq-toggle" type="button" aria-expanded="false" aria-controls="hq-nav-links">☰ ' + t.menu + '</button>' +
    '<nav id="hq-nav-links" aria-label="Primary">' + navLinks + '</nav>' +
    '<div class="hq-langs" aria-label="Languages"><a href="/" hreflang="en">EN</a><a href="/ar.html" hreflang="ar">العربية</a><a href="/fr.html" hreflang="fr">FR</a><a href="/de.html" hreflang="de">DE</a><a href="/es.html" hreflang="es">ES</a></div>' +
    '</div>';
  document.body.insertBefore(header, document.body.firstChild);
  document.body.insertBefore(announcement, header);
  var toggle = header.querySelector('.hq-toggle');
  var nav = header.querySelector('nav');
  toggle.addEventListener('click', function () {
    var open = nav.classList.toggle('hq-open');
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  nav.addEventListener('click', function () {
    nav.classList.remove('hq-open');
    toggle.setAttribute('aria-expanded', 'false');
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { nav.classList.remove('hq-open'); toggle.setAttribute('aria-expanded', 'false'); }
  });
  var footer = document.createElement('footer');
  footer.id = 'hq-global-footer';
  footer.setAttribute('dir', 'ltr');
  footer.innerHTML =
    '<div class="hq-foot"><strong>HolyQuraan.live</strong> ' + ar('القرآن الكريم بث مباشر') +
    '<nav aria-label="Footer">' + navLinks.replace(/ aria-current="page"/g, '') + '</nav>' +
    '<p>Live 24/7 Holy Quran recitation from Makkah and Madinah, with surahs, daily ayah, adhkar, prayer tools and guides — free for everyone, everywhere.</p>' +
    '<p>© HolyQuraan.live</p></div>';
  document.body.appendChild(footer);
})();
