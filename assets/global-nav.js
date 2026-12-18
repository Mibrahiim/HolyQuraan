/* HolyQuraan global nav: English only, slim mobile header. Arabic appears only as small secondary labels. */
(function(){
try{localStorage.removeItem('hq-lang')}catch(e){}
var nav=[['Live','/makkah-live.html'],['Quran','/surahs.html'],['Duas & Adhkar','/adhkar.html'],['Tools','/tools.html'],['Learn','/guides.html'],['Search','/search.html']];
var css='.hq-skip{position:absolute;left:-9999px}.hq-skip:focus{left:8px;top:8px;background:#fff;padding:8px;z-index:99}'
+'.hq-crumbs{max-width:1100px;margin:10px auto 0;padding:0 16px;font-size:.9rem}.hq-crumbs a{color:#0b3d2e}'
+'.hq-global a:focus-visible,.hq-global button:focus-visible{outline:3px solid #c9a227;outline-offset:2px}'
+'.hq-announce{background:#0b3d2e;color:#fff;text-align:center;padding:7px 12px;font-size:.92rem}'
+'.hq-bar{position:sticky;top:0;z-index:60;background:#fff;border-bottom:1px solid #d8e2dc;display:flex;align-items:center;gap:10px;padding:10px 16px;flex-wrap:wrap}'
+'.hq-brand{font-weight:800;font-size:1.25rem;color:#0b3d2e;text-decoration:none;margin-inline-end:auto}'
+'.hq-toggle{display:none;padding:8px 14px;border:1px solid #cfe0d6;border-radius:999px;background:#fff}'
+'.hq-nav{display:flex;gap:4px;flex-wrap:wrap;width:100%}.hq-nav a{padding:7px 10px;border-radius:999px;text-decoration:none;color:#123}.hq-nav a:hover{background:#eef5f1}.hq-nav a[aria-current="page"]{background:#0b3d2e;color:#fff;font-weight:700}'
+'.hq-footer{background:#0b3d2e;color:#e8f2ec;padding:34px 16px;margin-top:48px}.hq-footer a{color:#fff}.hq-footer nav{display:flex;gap:14px;flex-wrap:wrap;margin:12px 0}'
+'@media(max-width:760px){.hq-announce{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:.8rem;padding:5px 10px}'
+'.hq-bar{padding:7px 10px;gap:7px}.hq-brand{font-size:1.05rem}.hq-toggle{display:block}'
+'.hq-nav{display:none;flex-direction:column}.hq-nav.hq-open{display:flex}.hq-nav a{padding:10px}}';
var style=document.createElement('style');style.textContent=css;document.head.appendChild(style);
var header=document.createElement('header');header.className='hq-global';
header.innerHTML='<div class="hq-announce">Holy Quran live from Makkah and Madinah — 24/7</div><div class="hq-bar"><a class="hq-brand" href="/">HolyQuraan</a>'
+'<button class="hq-toggle" type="button" aria-expanded="false" aria-controls="hq-nav">☰ Menu</button>'
+'<nav class="hq-nav" id="hq-nav" aria-label="Primary"></nav></div>';
var navEl=header.querySelector('.hq-nav');
nav.forEach(function(item){var a=document.createElement('a');a.href=item[1];a.textContent=item[0];if(location.pathname===item[1])a.setAttribute('aria-current','page');navEl.appendChild(a)});
var toggle=header.querySelector('.hq-toggle');
toggle.onclick=function(){toggle.setAttribute('aria-expanded',navEl.classList.toggle('hq-open'))};
document.body.insertBefore(header,document.body.firstChild);
var skip=document.createElement('a');skip.className='hq-skip';skip.href='#main';skip.textContent='Home';document.body.insertBefore(skip,header);
var mainEl=document.querySelector('main');if(mainEl&&!mainEl.id)mainEl.id='main';
var isHome=/^\/(index\.html)?$/.test(location.pathname)||/404\.html$/.test(location.pathname);
if(!isHome){var crumbs=document.createElement('nav');crumbs.className='hq-crumbs';crumbs.setAttribute('aria-label','Breadcrumb');
var sec=nav[4];var p=location.pathname;
if(/live|channels|readers/.test(p))sec=nav[0];
else if(/surah|kahf|quran/.test(p))sec=nav[1];
else if(/adhkar|dua|rabbana|names/.test(p))sec=nav[2];
else if(/search\.html/.test(p))sec=nav[5];
else if(/tool|qibla|tasbih|zakat|prayer|hijri|khatmah/.test(p))sec=nav[3];
crumbs.innerHTML='<a href="/">Home</a> › <a href="'+sec[1]+'">'+sec[0]+'</a>';
header.after(crumbs);}
document.querySelectorAll('#remaining-nav,.hq-announcement,body>header,body>nav,nav,footer').forEach(function(el){if(header.contains(el)||el.classList.contains('hq-footer')||el.classList.contains('hq-crumbs'))return;
var al=el.getAttribute('aria-label')||'';if(el.tagName==='FOOTER'||(el.tagName==='HEADER'&&/HolyQuraan/.test(el.textContent||''))||/99 Names|Makkah Live|Madinah Live|English/.test(el.textContent||'')||['Main','Primary','Explore'].indexOf(al)>-1)el.remove()});
var footer=document.createElement('footer');footer.className='hq-footer';
var fnav=nav.map(function(i){return '<a href="'+i[1]+'">'+i[0]+'</a>'}).join('');
footer.innerHTML='<strong>HolyQuraan</strong><p>Holy Quran live streams, surahs, duas, prayer tools and guides in English, with the Arabic text of the Quran.</p><nav aria-label="Explore">'+fnav+'</nav><nav><a href="/about.html">About</a> <a href="/privacy.html">Privacy</a> <a href="/contact.html">Contact</a> <a href="/sources.html">Sources</a> <a href="/faq.html">FAQ</a></nav><p>© HolyQuraan</p>';
document.body.appendChild(footer);
})();
