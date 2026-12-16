/* HolyQuraan.live global navigation — injected on every page except the homepage. */
(function () {
  if (document.getElementById('hq-global-nav')) return;
  var lang = (document.documentElement.lang || 'ar').slice(0, 2);
  var rtl = lang === 'ar';
  var labels = {
    ar: { home: 'الرئيسية', live: 'البث المباشر', makkah: 'مكة', madinah: 'المدينة', surahs: 'السور', adhkar: 'الأذكار', ramadan: 'رمضان', comparative: 'قصص مقارنة', channels: 'القنوات', faq: 'الأسئلة', menu: 'فتح القائمة', close: 'إغلاق القائمة' },
    fr: { home: 'Accueil', live: 'En direct', makkah: 'La Mecque', madinah: 'Médine', surahs: 'Sourates', adhkar: 'Adhkar', ramadan: 'Ramadan', comparative: 'Récits comparés', channels: 'Chaînes', faq: 'FAQ', menu: 'Ouvrir le menu', close: 'Fermer le menu' },
    de: { home: 'Start', live: 'Live', makkah: 'Mekka', madinah: 'Medina', surahs: 'Suren', adhkar: 'Adhkar', ramadan: 'Ramadan', comparative: 'Vergleichende Geschichten', channels: 'Kanäle', faq: 'FAQ', menu: 'Menü öffnen', close: 'Menü schließen' },
    es: { home: 'Inicio', live: 'En vivo', makkah: 'La Meca', madinah: 'Medina', surahs: 'Suras', adhkar: 'Adhkar', ramadan: 'Ramadán', comparative: 'Relatos comparados', channels: 'Canales', faq: 'FAQ', menu: 'Abrir menú', close: 'Cerrar menú' },
    en: { home: 'Home', live: 'Live', makkah: 'Makkah', madinah: 'Madinah', surahs: 'Surahs', adhkar: 'Adhkar', ramadan: 'Ramadan', comparative: 'Comparative stories', channels: 'Channels', faq: 'FAQ', menu: 'Open menu', close: 'Close menu' }
  };
  var t = labels[lang] || labels.en;
  var links = [
    ['/', '🏠 ' + t.home], ['/makkah-live.html', '🕋 ' + t.makkah], ['/madinah-live.html', '🕌 ' + t.madinah],
    ['/surahs.html', '📜 ' + t.surahs], ['/ayat-al-kursi.html', '✨ Ayat al-Kursi'], ['/adhkar.html', '🤲 ' + t.adhkar],
    ['/morning-adhkar.html', '🌅 ' + t.adhkar + ' · AM'], ['/evening-adhkar.html', '🌇 ' + t.adhkar + ' · PM'],
    ['/ramadan-2027.html', '🌙 ' + t.ramadan], ['/laylat-al-qadr.html', '⭐ Laylat al-Qadr'],
    ['/quranic-stories-comparative.html', '📚 ' + t.comparative], ['/channels.html', '📻 ' + t.channels],
    ['/readers.html', '🎙️ Readers'], ['/guide.html', '📖 Guide'], ['/faq.html', '❓ ' + t.faq], ['/about.html', 'ℹ️ About']
  ];
  var style = document.createElement('style');
  style.textContent = '#hq-global-nav{position:sticky;top:0;z-index:9999;background:rgba(7,26,20,.96);backdrop-filter:blur(12px);border-bottom:1px solid rgba(216,180,90,.45);font-family:system-ui,sans-serif}' +
    '#hq-global-nav .hq-bar{max-width:1180px;margin:auto;display:flex;align-items:center;gap:.6rem;padding:.45rem 1rem;min-height:54px}' +
    '#hq-global-nav .hq-brand{color:#f0d48a;font-weight:800;text-decoration:none;white-space:nowrap}' +
    '#hq-global-nav .hq-links{display:flex;gap:.15rem;margin-inline-start:auto;flex-wrap:wrap;justify-content:flex-end}' +
    '#hq-global-nav .hq-links a,#hq-global-nav .hq-lang a{color:#e8e2d0;text-decoration:none;padding:.45rem .6rem;border-radius:999px;font-size:.9rem}' +
    '#hq-global-nav a:hover{background:rgba(255,255,255,.12);color:#fff}' +
    '#hq-global-nav .hq-lang{display:flex;gap:.1rem;border-inline-start:1px solid rgba(255,255,255,.25);padding-inline-start:.4rem}' +
    '#hq-global-nav .hq-lang a{font-weight:700;font-size:.78rem;padding:.45rem .4rem}' +
    '#hq-global-nav .hq-btn{display:none;margin-inline-start:auto;background:#14382a;color:#fff;border:1px solid rgba(255,255,255,.3);border-radius:10px;min-width:46px;min-height:46px;font-size:1.25rem;cursor:pointer}' +
    '#hq-global-nav .hq-mobile{display:none;padding:.5rem 1rem 1rem;max-width:1180px;margin:auto}' +
    '#hq-global-nav .hq-mobile.open{display:grid;grid-template-columns:1fr 1fr;gap:.45rem}' +
    '#hq-global-nav .hq-mobile a{background:#102e22;color:#f7f3e8;text-decoration:none;border:1px solid rgba(255,255,255,.15);border-radius:12px;padding:.7rem .8rem;min-height:48px}' +
    '#hq-global-nav :focus-visible{outline:3px solid #f0d48a;outline-offset:2px}' +
    '@media(max-width:900px){#hq-global-nav .hq-links,#hq-global-nav .hq-lang{display:none}#hq-global-nav .hq-btn{display:block}}';
  document.head.appendChild(style);
  var nav = document.createElement('nav');
  nav.id = 'hq-global-nav';
  nav.setAttribute('aria-label', 'HolyQuraan.live');
  nav.dir = rtl ? 'rtl' : 'ltr';
  var main = links.slice(0, 8).concat(links.slice(10, 12));
  nav.innerHTML = '<div class="hq-bar"><a class="hq-brand" href="/">☪ HolyQuraan.live</a>' +
    '<div class="hq-links">' + main.map(function (l) { return '<a href="' + l[0] + '">' + l[1] + '</a>'; }).join('') + '</div>' +
    '<div class="hq-lang" aria-label="Languages"><a href="/" hreflang="ar">AR</a><a href="/makkah-live.html" hreflang="en">EN</a><a href="/fr/la-mecque-en-direct.html" hreflang="fr">FR</a><a href="/de/mekka-live.html" hreflang="de">DE</a><a href="/es/la-meca-en-vivo.html" hreflang="es">ES</a></div>' +
    '<button class="hq-btn" type="button" aria-expanded="false" aria-controls="hq-mobile" aria-label="' + t.menu + '">☰</button></div>' +
    '<div class="hq-mobile" id="hq-mobile">' + links.map(function (l) { return '<a href="' + l[0] + '">' + l[1] + '</a>'; }).join('') +
    '<a href="/fr/la-mecque-en-direct.html" lang="fr">🇫🇷 Français</a><a href="/de/mekka-live.html" lang="de">🇩🇪 Deutsch</a><a href="/es/la-meca-en-vivo.html" lang="es">🇪🇸 Español</a><a href="/" lang="ar">🇸🇦 العربية</a></div>';
  document.body.insertBefore(nav, document.body.firstChild);
  var btn = nav.querySelector('.hq-btn'), panel = nav.querySelector('.hq-mobile');
  btn.addEventListener('click', function () {
    var open = panel.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
    btn.setAttribute('aria-label', open ? t.close : t.menu);
    btn.textContent = open ? '✕' : '☰';
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && panel.classList.contains('open')) { panel.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); btn.focus(); }
  });
})();

/* expansion-nav */(function(){var links=[['/duas.html','Duas'],['/tasbih.html','Tasbih'],['/qibla.html','Qibla'],['/names-of-allah.html','99 Names'],['/prophet-stories.html','Prophets'],['/khatmah.html','Khatmah'],['/hijri-calendar.html','Hijri'],['/questions.html','Questions']];function add(){var n=document.querySelector('.hq-links')||document.querySelector('nav');if(!n||n.dataset.expansion)return;n.dataset.expansion=1;links.forEach(function(l){if(!n.querySelector('a[href="'+l[0]+'"]')){var a=document.createElement('a');a.href=l[0];a.textContent=l[1];n.appendChild(a);}});}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',add);else add();})();
