/* HolyQuraan global nav: English only, slim mobile header. Arabic appears only as small secondary labels. */
(function(){
try{localStorage.removeItem('hq-lang')}catch(e){}
var nav=[['Live','/live.html'],['Quran','/surahs.html'],['Duas & Adhkar','/adhkar.html'],['Tools','/tools.html'],['Learn','/guides.html'],['Search','/search.html']];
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
footer.innerHTML='<strong>HolyQuraan</strong><p>Holy Quran live streams, surahs, duas, prayer tools and guides in English, with the Arabic text of the Quran.</p><nav aria-label="Explore">'+fnav+'</nav><nav><a href="/about.html">About</a> <a href="/privacy.html">Privacy</a> <a href="/contact.html">Contact</a> <a href="/sources.html">Sources</a> <a href="/faq.html">FAQ</a></nav><p>Follow HolyQuraan: <a href="https://www.instagram.com/holyquraan.live/" target="_blank" rel="noopener">Instagram</a> · <a href="https://www.facebook.com/holyquraan.live/" target="_blank" rel="noopener">Facebook</a></p><p>© HolyQuraan</p>';
document.body.appendChild(footer);
})();

/* HolyQuraan bottom radio player: Spotify-style persistent bar (radio reciters only).
   Makkah/Madinah YouTube stays on /live.html. State survives navigation via localStorage. */
(function(){
var RECITERS=[
 {id:'basit',name:'Abdul Basit Abdulsamad',ar:'عبد الباسط عبد الصمد',url:'https://backup.qurango.net/radio/abdulbasit_abdulsamad'},
 {id:'sudais',name:'Abdul Rahman Al-Sudais',ar:'عبد الرحمن السديس',url:'https://backup.qurango.net/radio/abdulrahman_alsudaes'},
 {id:'maher',name:'Maher Al-Muaiqly',ar:'ماهر المعيقلي',url:'https://qurango.net/radio/maher'}
];
var KEY='hq-player',CLOSED='hq-player-closed';
var state={reciter:'basit',playing:false,volume:0.9};
try{var saved=JSON.parse(localStorage.getItem(KEY)||'null');if(saved)state=Object.assign(state,saved);}catch(e){}
if(!RECITERS.some(function(r){return r.id===state.reciter}))state.reciter='basit';
var closed=false;try{closed=sessionStorage.getItem(CLOSED)==='1';}catch(e){}
var isLive=/\/live\.html$/.test(location.pathname);
var idx=RECITERS.findIndex(function(r){return r.id===state.reciter});
var audio=new Audio();audio.preload='none';audio.volume=state.volume;
var retries=0,blocked=false;
function save(){try{localStorage.setItem(KEY,JSON.stringify(state));}catch(e){}}
var css='.hq-player{position:fixed;left:0;right:0;bottom:0;z-index:80;background:linear-gradient(180deg,#0e4a36,#07271c);color:#eef7f1;display:flex;align-items:center;gap:10px;padding:10px 14px;box-shadow:0 -8px 30px #0007;border-top:2px solid #c9a227;font-family:inherit}'
+'.hq-player button{background:#ffffff14;color:#fff;border:1px solid #ffffff33;border-radius:999px;min-width:42px;height:42px;padding:0 10px;cursor:pointer;font-size:1rem}'
+'.hq-player button:hover{background:#ffffff2a}.hq-player button:focus-visible,.hq-player select:focus-visible,.hq-player input:focus-visible{outline:3px solid #c9a227;outline-offset:2px}'
+'.hq-p-play{background:#c9a227!important;color:#07271c!important;font-weight:800;min-width:52px!important;height:52px!important;font-size:1.25rem!important;border:none!important}'
+'.hq-p-pulse{animation:hqPulse 1.2s infinite}@keyframes hqPulse{0%{box-shadow:0 0 0 0 #c9a227aa}70%{box-shadow:0 0 0 14px #c9a22700}100%{box-shadow:0 0 0 0 #c9a22700}}'
+'.hq-p-info{min-width:0;flex:1}.hq-p-name{font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.hq-p-name .ar{font-weight:400;font-size:.8em;opacity:.85}'
+'.hq-p-status{font-size:.82rem;opacity:.85;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.hq-p-status a{color:#ffd970}'
+'.hq-player select{background:#0b3d2e;color:#fff;border:1px solid #ffffff33;border-radius:999px;height:42px;padding:0 8px;max-width:170px}'
+'.hq-p-vol{width:90px;accent-color:#c9a227}'
+'.hq-eq{display:inline-flex;gap:2px;align-items:flex-end;height:14px;margin-inline-end:6px;vertical-align:middle}.hq-eq i{width:3px;background:#ffd970;height:4px;border-radius:2px}'
+'.hq-playing .hq-eq i{animation:hqEq .8s infinite alternate}.hq-playing .hq-eq i:nth-child(2){animation-delay:.25s}.hq-playing .hq-eq i:nth-child(3){animation-delay:.5s}'
+'@keyframes hqEq{from{height:4px}to{height:14px}}'
+'body.hq-has-player{padding-bottom:86px}'
+'.hq-p-reopen{position:fixed;right:14px;bottom:14px;z-index:80;background:#0b3d2e;color:#fff;border:2px solid #c9a227;border-radius:999px;padding:10px 16px;cursor:pointer;font-weight:700;box-shadow:0 8px 24px #0006}'
+'@media(max-width:760px){.hq-p-vol,.hq-p-mute,.hq-p-name .ar{display:none}.hq-player{gap:6px;padding:8px}.hq-player select{max-width:104px;font-size:.82rem}.hq-p-name{font-size:.92rem}body.hq-has-player{padding-bottom:78px}}';
var style=document.createElement('style');style.textContent=css;document.head.appendChild(style);
var bar=document.createElement('div');bar.className='hq-player';bar.setAttribute('role','region');bar.setAttribute('aria-label','Quran radio player');
bar.innerHTML='<button type="button" class="hq-p-prev" aria-label="Previous reciter">⏮</button>'
+'<button type="button" class="hq-p-play" aria-label="Play radio">▶</button>'
+'<button type="button" class="hq-p-next" aria-label="Next reciter">⏭</button>'
+'<div class="hq-p-info"><div class="hq-p-name"><span class="hq-eq" aria-hidden="true"><i></i><i></i><i></i></span><span class="hq-p-title"></span> <span class="ar" lang="ar"></span></div>'
+'<div class="hq-p-status" aria-live="polite"></div></div>'
+'<select class="hq-p-select" aria-label="Choose reciter">'+RECITERS.map(function(r){return '<option value="'+r.id+'">'+r.name+'</option>'}).join('')+'</select>'
+'<button type="button" class="hq-p-mute" aria-label="Mute">🔊</button>'
+'<input type="range" class="hq-p-vol" min="0" max="1" step="0.05" aria-label="Volume">'
+'<button type="button" class="hq-p-close" aria-label="Close player">✕</button>';
document.body.appendChild(bar);
var reopen=document.createElement('button');reopen.type='button';reopen.className='hq-p-reopen';reopen.textContent='🎧 Quran Radio';reopen.setAttribute('aria-label','Open Quran radio player');reopen.style.display='none';
document.body.appendChild(reopen);
var playBtn=bar.querySelector('.hq-p-play'),titleEl=bar.querySelector('.hq-p-title'),arEl=bar.querySelector('.hq-p-name .ar'),
statusEl=bar.querySelector('.hq-p-status'),selectEl=bar.querySelector('.hq-p-select'),volEl=bar.querySelector('.hq-p-vol'),muteBtn=bar.querySelector('.hq-p-mute');
volEl.value=state.volume;
function current(){return RECITERS[idx]}
function emit(){try{document.dispatchEvent(new CustomEvent('hq-player-change',{detail:{reciter:current().id,name:current().name,playing:!audio.paused,blocked:blocked}}));}catch(e){}}
function render(status){
 titleEl.textContent=current().name;arEl.textContent=current().ar;selectEl.value=current().id;
 var playing=!audio.paused;
 bar.classList.toggle('hq-playing',playing);
 playBtn.textContent=playing?'⏸':'▶';
 playBtn.setAttribute('aria-label',playing?'Pause radio':(blocked?'Tap to resume radio':'Play radio'));
 playBtn.classList.toggle('hq-p-pulse',blocked&&!playing);
 muteBtn.textContent=(audio.muted||audio.volume===0)?'🔇':'🔊';
 if(status!=null)statusEl.innerHTML=status;
 emit();
}
function show(){closed=false;try{sessionStorage.removeItem(CLOSED);}catch(e){}bar.style.display='flex';reopen.style.display='none';document.body.classList.add('hq-has-player');}
function hide(){bar.style.display='none';reopen.style.display='block';document.body.classList.remove('hq-has-player');}
function pauseYouTube(){document.querySelectorAll('iframe[src*="youtube"]').forEach(function(f){try{f.contentWindow.postMessage('{"event":"command","func":"pauseVideo","args":""}','*');}catch(e){}});}
function play(id){
 if(id){var n=RECITERS.findIndex(function(r){return r.id===id});if(n>-1)idx=n;}
 show();state.reciter=current().id;state.playing=true;blocked=false;save();
 if(isLive)pauseYouTube();
 if(audio.dataset.reciter!==current().id||!audio.src){audio.src=current().url;audio.dataset.reciter=current().id;retries=0;}
 render('Loading live radio… <span lang="ar">جارٍ التشغيل</span>');
 var p=audio.play();
 if(p)p.catch(function(){blocked=true;render('Tap ▶ to resume · <span lang="ar">اضغط للاستئناف</span>');});
}
function pause(){audio.pause();state.playing=false;blocked=false;save();render('Paused · <span lang="ar">متوقف مؤقتًا</span>');}
playBtn.onclick=function(){if(audio.paused)play();else pause();};
bar.querySelector('.hq-p-next').onclick=function(){idx=(idx+1)%RECITERS.length;state.reciter=current().id;save();if(state.playing||!audio.paused)play();else{audio.dataset.reciter='';render('Live radio · <span lang="ar">إذاعة مباشرة</span>');}};
bar.querySelector('.hq-p-prev').onclick=function(){idx=(idx+RECITERS.length-1)%RECITERS.length;state.reciter=current().id;save();if(state.playing||!audio.paused)play();else{audio.dataset.reciter='';render('Live radio · <span lang="ar">إذاعة مباشرة</span>');}};
selectEl.onchange=function(){play(selectEl.value);};
volEl.oninput=function(){audio.volume=parseFloat(volEl.value);audio.muted=false;state.volume=audio.volume;save();render();};
muteBtn.onclick=function(){audio.muted=!audio.muted;render();};
bar.querySelector('.hq-p-close').onclick=function(){audio.pause();state.playing=false;blocked=false;save();closed=true;try{sessionStorage.setItem(CLOSED,'1');}catch(e){}hide();render('');};
reopen.onclick=function(){show();render(state.playing?'Tap ▶ to resume':'Live radio · <span lang="ar">إذاعة مباشرة</span>');};
audio.addEventListener('playing',function(){blocked=false;state.playing=true;save();render('▶ Live radio · <span lang="ar">إذاعة القرآن مباشرة</span>');});
audio.addEventListener('pause',function(){render();});
audio.addEventListener('error',function(){
 if(!state.playing)return;
 if(retries<1){retries++;setTimeout(function(){audio.src=current().url+'?r='+Date.now();audio.load();var p=audio.play();if(p)p.catch(function(){blocked=true;render('Tap ▶ to resume');});},1200);}
 else{blocked=true;render('Stream unavailable · <a href="'+current().url+'" target="_blank" rel="noopener">Open stream ↗</a>');}
});
window.addEventListener('beforeunload',function(){if(!audio.paused){state.playing=true;state.reciter=current().id;save();}});
window.HQPlayer={play:play,pause:pause,state:function(){return{reciter:current().id,name:current().name,playing:!audio.paused};}};
if(closed){hide();render('');}
else{
 show();
 if(isLive){
   /* Radio pauses on the Live page so it never overlaps Makkah/Madinah YouTube.
      Playing intent is kept, so it resumes on the next page; ▶ here pauses YouTube first. */
   render(state.playing?'Radio paused on Live page — ▶ resumes (pauses video)':'Live radio · <span lang="ar">إذاعة مباشرة</span>');
 }else if(state.playing){
   play(); /* auto-resume; if the browser blocks it, the pulsing ▶ shows Tap to resume */
 }else{
   render('Live radio · Choose a reciter <span lang="ar">اختر قارئًا</span>');
 }
}
})();
/* Per-surah translation credit (AdSense transparency): rendered on every surah page. */
(function(){try{
 if(!/\/surah-[a-z0-9-]+\.html$/.test(location.pathname))return;
 var main=document.querySelector('main')||document.body;
 var p=document.createElement('p');
 p.style.cssText='font-size:.85em;opacity:.8;max-width:860px;margin:24px auto;padding:0 16px;line-height:1.6';
 p.innerHTML='English meanings: <strong>Sahih International</strong> translation, credited with its terms on our <a href="/sources.html">Sources &amp; permissions page</a>. A translation conveys interpretation of the meanings; it is not the Quran itself.';
 main.appendChild(p);
}catch(e){}})();
