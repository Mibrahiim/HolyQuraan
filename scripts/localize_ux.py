#!/usr/bin/env python3
import html, json, os, re, urllib.request
from pathlib import Path
from urllib.parse import urljoin, urlparse
from collections import defaultdict
ROOT=Path('.'); BASE='https://holyquraan.live'; LANGS=['en','fr','de','es','ar']
SLUGS={
'en':{'home':'','makkah':'/live.html#makkah','madinah':'/live.html#madinah','surahs':'surahs.html','kahf':'surah-al-kahf.html','adhkar':'adhkar.html','duas':'duas.html','names':'99-names-of-allah.html','prayer':'prayer-times.html','zakat':'zakat-calculator.html','ramadan':'ramadan.html','guides':'guides.html','tools':'tools.html','search':'search.html'},
'fr':{'home':'fr/','makkah':'fr/la-mecque-en-direct.html','madinah':'fr/medine-en-direct.html','surahs':'fr/sourates-du-coran.html','kahf':'fr/sourate-al-kahf.html','adhkar':'fr/evocations-adhkar.html','duas':'fr/invocations-duas.html','names':'fr/99-noms-d-allah.html','prayer':'fr/horaires-priere-mecque-medine.html','zakat':'fr/calcul-zakat.html','ramadan':'fr/ramadan.html','guides':'fr/guides-islamiques.html','tools':'fr/tools.html','search':'fr/search.html'},
'de':{'home':'de/','makkah':'de/mekka-live.html','madinah':'de/medina-live.html','surahs':'de/suren-des-koran.html','kahf':'de/sure-al-kahf.html','adhkar':'de/adhkar-gedenken.html','duas':'de/duas-bittgebete.html','names':'de/99-namen-allahs.html','prayer':'de/gebetszeiten-mekka-medina.html','zakat':'de/zakat-rechner.html','ramadan':'de/ramadan.html','guides':'de/islamische-ratgeber.html','tools':'de/tools.html','search':'de/search.html'},
'es':{'home':'es/','makkah':'es/la-meca-en-directo.html','madinah':'es/medina-en-directo.html','surahs':'es/suras-del-coran.html','kahf':'es/sura-al-kahf.html','adhkar':'es/adhkar-recuerdos.html','duas':'es/duas-suplicas.html','names':'es/99-nombres-de-ala.html','prayer':'es/horarios-oracion-meca-medina.html','zakat':'es/calculadora-zakat.html','ramadan':'es/ramadan.html','guides':'es/guias-islamicas.html','tools':'es/tools.html','search':'es/search.html'},
'ar':{'home':'ar/','makkah':'ar/live.html#makkah','madinah':'ar/live.html#madinah','surahs':'ar/surahs.html','kahf':'ar/surah-al-kahf.html','adhkar':'ar/adhkar.html','duas':'ar/duas.html','names':'ar/99-names-of-allah.html','prayer':'ar/prayer-times.html','zakat':'ar/zakat-calculator.html','ramadan':'ar/ramadan.html','guides':'ar/guides.html','tools':'ar/tools.html','search':'ar/search.html'}}
CONCEPTS=list(SLUGS['en'])
L={
'en':dict(home='Home',makkah='Makkah Live',madinah='Madinah Live',surahs='Surahs',kahf='Al-Kahf',adhkar='Adhkar',duas='Duas',names='99 Names',prayer='Prayer Times',zakat='Zakat',ramadan='Ramadan',guides='Guides',tools='Tools',search='Search',menu='Menu',languages='Languages',primary='Primary',announce='Holy Quran live from Makkah and Madinah — 24/7',explore='Explore',footer='Holy Quran live streams, surahs, duas, prayer tools and guides in English, French, German, Spanish and Arabic.',tools_h='Islamic tools',tools_intro='Prayer times, zakat, tasbih, search and reading tools — all in your language, without leaving this section.',search_h='Search HolyQuraan',search_intro='Search surahs, duas, prayer times, zakat and guides. Results are shown only in your language.',search_ph='Search surahs, duas, prayer, zakat…',results='results',no_results='No results in this language. Try another word.',popular='Popular searches',all='All',kahf_full='Read the full Surah Al-Kahf (110 verses)',kahf_intro='The complete text of Surah Al-Kahf with translation, verse by verse.',verse='Verse',jump='Jump to verse',credit='Translation',tasbih='Tasbih counter',tap='Tap to count',reset='Reset',target='Target',hijri='Hijri date today',open_tool='Open tool'),
'fr':dict(home='Accueil',makkah='La Mecque en direct',madinah='Médine en direct',surahs='Sourates',kahf='Al-Kahf',adhkar='Évocations',duas='Invocations',names='99 Noms',prayer='Horaires de prière',zakat='Zakat',ramadan='Ramadan',guides='Guides',tools='Outils',search='Recherche',menu='Menu',languages='Langues',primary='Navigation principale',announce='Le Saint Coran en direct de La Mecque et de Médine — 24 h/24',explore='Explorer',footer='Le Saint Coran en direct, sourates, invocations, outils de prière et guides en français, anglais, allemand, espagnol et arabe.',tools_h='Outils islamiques',tools_intro='Horaires de prière, zakat, tasbih, recherche et lecture — tout en français, sans quitter cette section.',search_h='Rechercher sur HolyQuraan',search_intro='Recherchez des sourates, invocations, horaires de prière, zakat et guides. Les résultats sont uniquement en français.',search_ph='Rechercher sourates, invocations, prière, zakat…',results='résultats',no_results='Aucun résultat en français. Essayez un autre mot.',popular='Recherches populaires',all='Tout',kahf_full='Lire la sourate Al-Kahf en entier (110 versets)',kahf_intro='Le texte complet de la sourate Al-Kahf avec la traduction, verset par verset.',verse='Verset',jump='Aller au verset',credit='Traduction',tasbih='Compteur de tasbih',tap='Touchez pour compter',reset='Réinitialiser',target='Objectif',hijri='Date hégirienne du jour',open_tool='Ouvrir'),
'de':dict(home='Start',makkah='Mekka live',madinah='Medina live',surahs='Suren',kahf='Al-Kahf',adhkar='Gedenken',duas='Bittgebete',names='99 Namen',prayer='Gebetszeiten',zakat='Zakat',ramadan='Ramadan',guides='Ratgeber',tools='Werkzeuge',search='Suche',menu='Menü',languages='Sprachen',primary='Hauptnavigation',announce='Der Heilige Koran live aus Mekka und Medina — rund um die Uhr',explore='Entdecken',footer='Heiliger Koran live, Suren, Bittgebete, Gebetswerkzeuge und Ratgeber auf Deutsch, Englisch, Französisch, Spanisch und Arabisch.',tools_h='Islamische Werkzeuge',tools_intro='Gebetszeiten, Zakat, Tasbih, Suche und Lesewerkzeuge — alles auf Deutsch, ohne diesen Bereich zu verlassen.',search_h='HolyQuraan durchsuchen',search_intro='Suchen Sie Suren, Bittgebete, Gebetszeiten, Zakat und Ratgeber. Ergebnisse werden nur auf Deutsch angezeigt.',search_ph='Suren, Bittgebete, Gebet, Zakat suchen…',results='Ergebnisse',no_results='Keine Ergebnisse auf Deutsch. Versuchen Sie ein anderes Wort.',popular='Beliebte Suchen',all='Alle',kahf_full='Die ganze Sure Al-Kahf lesen (110 Verse)',kahf_intro='Der vollständige Text der Sure Al-Kahf mit Übersetzung, Vers für Vers.',verse='Vers',jump='Zu Vers springen',credit='Übersetzung',tasbih='Tasbih-Zähler',tap='Tippen zum Zählen',reset='Zurücksetzen',target='Ziel',hijri='Heutiges Datum nach der Hidschra',open_tool='Öffnen'),
'es':dict(home='Inicio',makkah='La Meca en directo',madinah='Medina en directo',surahs='Suras',kahf='Al-Kahf',adhkar='Recuerdos',duas='Súplicas',names='99 Nombres',prayer='Horarios de oración',zakat='Zakat',ramadan='Ramadán',guides='Guías',tools='Herramientas',search='Buscar',menu='Menú',languages='Idiomas',primary='Navegación principal',announce='El Sagrado Corán en directo desde La Meca y Medina — 24/7',explore='Explorar',footer='El Sagrado Corán en directo, suras, súplicas, herramientas de oración y guías en español, inglés, francés, alemán y árabe.',tools_h='Herramientas islámicas',tools_intro='Horarios de oración, zakat, tasbih, búsqueda y lectura: todo en español, sin salir de esta sección.',search_h='Buscar en HolyQuraan',search_intro='Busca suras, súplicas, horarios de oración, zakat y guías. Los resultados se muestran solo en español.',search_ph='Buscar suras, súplicas, oración, zakat…',results='resultados',no_results='Sin resultados en español. Prueba con otra palabra.',popular='Búsquedas populares',all='Todo',kahf_full='Leer la sura Al-Kahf completa (110 versículos)',kahf_intro='El texto completo de la sura Al-Kahf con traducción, versículo a versículo.',verse='Versículo',jump='Ir al versículo',credit='Traducción',tasbih='Contador de tasbih',tap='Toca para contar',reset='Reiniciar',target='Objetivo',hijri='Fecha de la Hégira de hoy',open_tool='Abrir'),
'ar':dict(home='الرئيسية',makkah='مكة مباشر',madinah='المدينة مباشر',surahs='السور',kahf='الكهف',adhkar='الأذكار',duas='الأدعية',names='أسماء الله الحسنى',prayer='مواقيت الصلاة',zakat='الزكاة',ramadan='رمضان',guides='أدلة',tools='الأدوات',search='بحث',menu='القائمة',languages='اللغات',primary='التنقل الرئيسي',announce='القرآن الكريم بث مباشر من مكة المكرمة والمدينة المنورة — على مدار الساعة',explore='استكشف',footer='بث مباشر للقرآن الكريم وسور وأدعية وأدوات صلاة وأدلة بالعربية والإنجليزية والفرنسية والألمانية والإسبانية.',tools_h='الأدوات الإسلامية',tools_intro='مواقيت الصلاة والزكاة والمسبحة والبحث وأدوات القراءة — كلها بالعربية دون مغادرة هذا القسم.',search_h='ابحث في HolyQuraan',search_intro='ابحث عن السور والأدعية ومواقيت الصلاة والزكاة والأدلة. تظهر النتائج بالعربية فقط.',search_ph='ابحث عن سورة أو دعاء أو صلاة أو زكاة…',results='نتيجة',no_results='لا توجد نتائج بالعربية. جرّب كلمة أخرى.',popular='عمليات بحث شائعة',all='الكل',kahf_full='اقرأ سورة الكهف كاملة (110 آيات)',kahf_intro='النص الكامل لسورة الكهف آية آية.',verse='آية',jump='انتقل إلى الآية',credit='الترجمة',tasbih='المسبحة الإلكترونية',tap='اضغط للعد',reset='تصفير',target='الهدف',hijri='التاريخ الهجري اليوم',open_tool='افتح')}
CATS={'Live':{'en':'Live','fr':'Direct','de':'Live','es':'Directo','ar':'مباشر'},'Surahs':{'en':'Surahs','fr':'Sourates','de':'Suren','es':'Suras','ar':'السور'},'Duas':{'en':'Duas','fr':'Invocations','de':'Bittgebete','es':'Súplicas','ar':'الأدعية'},'Tools':{'en':'Tools','fr':'Outils','de':'Werkzeuge','es':'Herramientas','ar':'الأدوات'},'Guides':{'en':'Guides','fr':'Guides','de':'Ratgeber','es':'Guías','ar':'أدلة'},'Prayer':{'en':'Prayer','fr':'Prière','de':'Gebet','es':'Oración','ar':'الصلاة'},'General':{'en':'General','fr':'Général','de':'Allgemein','es':'General','ar':'عام'}}
def norm(p):
 p=urlparse(p).path if '://' in p else p; p=p.lstrip('/')
 return p[:-10] if p.endswith('index.html') else p
def lang_of(path):
 seg=norm(path).split('/')[0]
 return seg if seg in ('fr','de','es','ar') else 'en'
groups=[]; by_path={}
def add_group(m):
 m={k:norm(v) for k,v in m.items() if v is not None}
 for p in m.values():
  if p in by_path:
   by_path[p].update(m)
   for q in m.values(): by_path[q]=by_path[p]
   return by_path[p]
 groups.append(m)
 for p in m.values(): by_path[p]=m
 return m
for c in CONCEPTS: add_group({lg:SLUGS[lg][c] for lg in LANGS})
for p in sorted([x for x in ROOT.rglob('*.html') if '.git' not in x.parts]):
 s=p.read_text(encoding='utf-8',errors='ignore')
 alts=dict(re.findall(r'hreflang="(en|fr|de|es|ar)"[^>]*href="([^"]+)"',s))
 alts.update({k:v for v,k in re.findall(r'href="([^"]+)"[^>]*hreflang="(en|fr|de|es|ar)"',s)})
 if alts:
  alts.setdefault(lang_of(str(p)),str(p)); add_group(alts)
same=defaultdict(dict)
for p in ROOT.rglob('*.html'):
 if '.git' not in p.parts: same[p.name][lang_of(str(p))]=str(p)
for m in same.values():
 if len(m)>1: add_group(m)
for c in CONCEPTS: add_group({lg:SLUGS[lg][c] for lg in LANGS})
def rel_href(from_path,target):
 target=norm(target); d=os.path.dirname(norm(from_path))
 if not d: return target or './'
 if target.startswith(d+'/'): return target[len(d)+1:] or './'
 return '../'+target if target else '../'
WIDGET={
'fr':[('Prayer Times','Horaires de prière'),('Next prayer','Prochaine prière'),('Use my location','Utiliser ma position'),('Qibla direction','Direction de la qibla'),('Loading…','Chargement…'),('Loading...','Chargement…'),('Calculate','Calculer'),('Reset','Réinitialiser'),('Tap to count','Touchez pour compter'),('Verse of the Day','Verset du jour'),('Hijri date','Date hégirienne'),('Read more','Lire la suite'),('Listen','Écouter'),('Share','Partager'),('Copy','Copier'),('Copied','Copié'),('Zakat Calculator','Calculateur de zakat'),('Total wealth','Patrimoine total'),('Zakat due','Zakat due'),('Sunrise','Lever du soleil'),('Sunset','Coucher du soleil'),('Today','Aujourd’hui'),('Tomorrow','Demain')],
'de':[('Prayer Times','Gebetszeiten'),('Next prayer','Nächstes Gebet'),('Use my location','Meinen Standort verwenden'),('Qibla direction','Qibla-Richtung'),('Loading…','Wird geladen…'),('Loading...','Wird geladen…'),('Calculate','Berechnen'),('Reset','Zurücksetzen'),('Tap to count','Tippen zum Zählen'),('Verse of the Day','Vers des Tages'),('Hijri date','Datum nach der Hidschra'),('Read more','Weiterlesen'),('Listen','Anhören'),('Share','Teilen'),('Copy','Kopieren'),('Copied','Kopiert'),('Zakat Calculator','Zakat-Rechner'),('Total wealth','Gesamtvermögen'),('Zakat due','Fällige Zakat'),('Sunrise','Sonnenaufgang'),('Sunset','Sonnenuntergang'),('Today','Heute'),('Tomorrow','Morgen')],
'es':[('Prayer Times','Horarios de oración'),('Next prayer','Próxima oración'),('Use my location','Usar mi ubicación'),('Qibla direction','Dirección de la qibla'),('Loading…','Cargando…'),('Loading...','Cargando…'),('Calculate','Calcular'),('Reset','Reiniciar'),('Tap to count','Toca para contar'),('Verse of the Day','Versículo del día'),('Hijri date','Fecha de la Hégira'),('Read more','Leer más'),('Listen','Escuchar'),('Share','Compartir'),('Copy','Copiar'),('Copied','Copiado'),('Zakat Calculator','Calculadora de zakat'),('Total wealth','Patrimonio total'),('Zakat due','Zakat debido'),('Sunrise','Amanecer'),('Sunset','Atardecer'),('Today','Hoy'),('Tomorrow','Mañana')],
'ar':[('Prayer Times','مواقيت الصلاة'),('Next prayer','الصلاة القادمة'),('Use my location','استخدم موقعي'),('Qibla direction','اتجاه القبلة'),('Loading…','جارٍ التحميل…'),('Loading...','جارٍ التحميل…'),('Calculate','احسب'),('Reset','تصفير'),('Tap to count','اضغط للعد'),('Verse of the Day','آية اليوم'),('Hijri date','التاريخ الهجري'),('Read more','اقرأ المزيد'),('Listen','استمع'),('Share','شارك'),('Copy','انسخ'),('Copied','تم النسخ'),('Zakat Calculator','حاسبة الزكاة'),('Total wealth','إجمالي المال'),('Zakat due','الزكاة المستحقة'),('Sunrise','الشروق'),('Sunset','الغروب'),('Today','اليوم'),('Tomorrow','غدًا')]}
NAMES={
'fr':[('Makkah','La Mecque'),('Mecca','La Mecque'),('Madinah','Médine'),('Medina','Médine'),('Quran','Coran'),('Hijri calendar','calendrier hégirien'),('Hijri','hégirien'),('hegirien','hégirien'),('Hegirien','Hégirien'),('prophetes','prophètes'),('Prophetes','Prophètes'),('prophete','prophète'),('Prophete','Prophète'),('Evocations','Évocations'),('evocations','évocations'),('prieres','prières'),('priere','prière'),('Priere','Prière'),('medine','Médine'),('Medine','Médine'),('La mecque','La Mecque'),('mecque','Mecque'),('decembre','décembre'),('fevrier','février'),('revelation','révélation'),('Revelation','Révélation'),('recitation','récitation'),('Recitation','Récitation')],
'de':[('Makkah','Mekka'),('Mecca','Mekka'),('Madinah','Medina'),('Quran','Koran'),('Hijri','Hidschra')],
'es':[('Makkah','La Meca'),('Mecca','La Meca'),('Madinah','Medina'),('Quran','Corán'),('Coran','Corán'),('Ramadan','Ramadán'),('Oracion','Oración'),('oracion','oración'),('Versiculo','Versículo'),('versiculo','versículo'),('versiculos','versículos'),('Guias','Guías'),('Guia','Guía'),('guias','guías'),('guia','guía'),('Suplicas','Súplicas'),('suplicas','súplicas'),('suplica','súplica'),('islamicas','islámicas'),('islamica','islámica'),('islamicos','islámicos'),('islamico','islámico'),('La meca','La Meca'),('meca','Meca'),('medina','Medina'),('Hijri','Hégira')],
'ar':[('Makkah','مكة المكرمة'),('Madinah','المدينة المنورة'),('Quran','القرآن الكريم'),('Ramadan','رمضان')]}
def apply_dicts(text,lg):
 for a,b in sorted(WIDGET.get(lg,[])+NAMES.get(lg,[]),key=lambda x:-len(x[0])):
  text=re.sub(r'(?<![\w/-])'+re.escape(a)+r'(?![\w-])',b,text)
 return text
def translate_html(s,lg):
 if lg=='en': return s
 out=[]
 for part in re.split(r'(<[^>]+>)',s):
  if part.startswith('<'):
   part=re.sub(r'((?:alt|title|placeholder|aria-label)=")([^"]*)(")',lambda m:m.group(1)+apply_dicts(m.group(2),lg)+m.group(3),part); out.append(part)
  else: out.append(apply_dicts(part,lg))
 return ''.join(out)
def alternates(path):
 g=by_path.get(norm(path),{})
 tags=''.join(f'<link rel="alternate" hreflang="{lg}" href="{BASE}/{g[lg]}">' for lg in LANGS if lg in g)
 if 'en' in g: tags+=f'<link rel="alternate" hreflang="x-default" href="{BASE}/{g["en"]}">'
 return tags
def page(lg,path,title,desc,body):
 d='rtl' if lg=='ar' else 'ltr'; pre='' if lg=='en' else '../'
 return ('<!DOCTYPE html><html lang="'+lg+'" dir="'+d+'"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
  f'<title>{html.escape(title)} | HolyQuraan</title><meta name="description" content="{html.escape(desc)}">'
  f'<link rel="canonical" href="{BASE}/{norm(path)}">'+alternates(path)
  +f'<link rel="stylesheet" href="{pre}style.css"></head><body><main style="max-width:960px;margin:auto;padding:20px 16px 48px">'
  +body+f'</main><script src="{pre}assets/global-nav.js" defer></script></body></html>')
def cards(lg,concepts):
 t=L[lg]; out='<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:22px 0">'
 for c in concepts:
  out+=f'<a style="display:block;padding:18px;border:1px solid #d8e2dc;border-radius:14px;text-decoration:none;color:inherit" href="{rel_href(SLUGS[lg]["tools"],SLUGS[lg][c])}"><strong>{t[c]}</strong><br><span>{t["open_tool"]} →</span></a>'
 return out+'</div>'
for lg in LANGS:
 t=L[lg]
 body=(f'<h1>{t["tools_h"]}</h1><p>{t["tools_intro"]}</p>'
  +cards(lg,['prayer','zakat','search','kahf','surahs','adhkar','duas','names','ramadan','guides','makkah','madinah'])
  +f'<section aria-label="{t["tasbih"]}" style="padding:20px;border:1px solid #d8e2dc;border-radius:14px;text-align:center"><h2>{t["tasbih"]}</h2><p>{t["hijri"]}: <strong id="hq-hijri"></strong></p>'
  +'<div id="hq-count" style="font-size:3rem;font-weight:700">0</div>'
  +f'<label>{t["target"]} <select id="hq-target"><option>33</option><option>99</option><option>100</option><option>500</option></select></label> '
  +f'<button id="hq-tap" type="button" style="padding:14px 26px;border-radius:999px">{t["tap"]}</button> <button id="hq-reset" type="button">{t["reset"]}</button></section>'
  +'<script>(function(){var n=0,c=document.getElementById("hq-count");document.getElementById("hq-tap").onclick=function(){n++;c.textContent=n;if(n>=+document.getElementById("hq-target").value&&navigator.vibrate)navigator.vibrate(120)};document.getElementById("hq-reset").onclick=function(){n=0;c.textContent=0};try{document.getElementById("hq-hijri").textContent=new Intl.DateTimeFormat("'+lg+'-u-ca-islamic",{day:"numeric",month:"long",year:"numeric"}).format(new Date())}catch(e){}})();</script>')
 p=ROOT/SLUGS[lg]['tools']; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(page(lg,SLUGS[lg]['tools'],t['tools_h'],t['tools_intro'],body),encoding='utf-8')
for lg in LANGS:
 t=L[lg]; pre='' if lg=='en' else '../'
 chips=''.join(f'<button type="button" class="hq-chip" data-cat="{c}">{CATS[c][lg]}</button>' for c in ['Live','Surahs','Duas','Prayer','Tools','Guides'])
 popular={'en':['Al-Kahf','prayer times','zakat','duas'],'fr':['Al-Kahf','horaires de prière','zakat','invocations'],'de':['Al-Kahf','Gebetszeiten','Zakat','Bittgebete'],'es':['Al-Kahf','horarios de oración','zakat','súplicas'],'ar':['الكهف','مواقيت الصلاة','الزكاة','الأدعية']}[lg]
 pop=''.join(f'<button type="button" class="hq-pop">{html.escape(x)}</button>' for x in popular)
 body=(f'<h1>{t["search_h"]}</h1><p>{t["search_intro"]}</p>'
  +f'<input id="q" type="search" aria-label="{t["search"]}" placeholder="{t["search_ph"]}" style="width:100%;padding:14px;font-size:1.05rem;border-radius:12px">'
  +f'<div style="display:flex;gap:8px;flex-wrap:wrap;margin:14px 0"><button type="button" class="hq-chip" data-cat="">{t["all"]}</button>{chips}</div>'
  +f'<p>{t["popular"]}: {pop}</p><p id="hq-meta" aria-live="polite"></p><div id="hq-results"></div>'
  +'<script>var LANG="'+lg+'",CATS='+json.dumps({c:CATS[c][lg] for c in CATS},ensure_ascii=False)+',items=[],cat="";'
  +'function fold(s){return (s||"").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"")}'
  +'function render(){var q=fold(document.getElementById("q").value.trim());var r=items.filter(function(x){return x.lang===LANG&&(!cat||x.category===cat)&&(!q||fold(x.title+" "+x.description+" "+(x.keywords||"")).indexOf(q)>-1)});'
  +'document.getElementById("hq-meta").textContent=r.length+" '+t['results']+'";'
  +'document.getElementById("hq-results").innerHTML=r.length?r.map(function(x){return \'<article style="padding:14px 0;border-bottom:1px solid #e3eae6"><a href="\'+x.url+\'"><strong>\'+x.title+\'</strong></a><p>\'+(x.description||"")+\'</p><small>\'+(CATS[x.category]||x.category||"")+\'</small></article>\'}).join(""):"<p>'+t['no_results']+'</p>"}'
  +'fetch("'+pre+'search-index.json").then(function(r){return r.json()}).then(function(d){items=(d.pages||d).filter(function(x){return x.lang===LANG});render()});'
  +'document.getElementById("q").addEventListener("input",render);document.querySelectorAll(".hq-chip").forEach(function(b){b.onclick=function(){cat=b.dataset.cat;render()}});document.querySelectorAll(".hq-pop").forEach(function(b){b.onclick=function(){document.getElementById("q").value=b.textContent;render()}});</script>')
 p=ROOT/SLUGS[lg]['search']; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(page(lg,SLUGS[lg]['search'],t['search_h'],t['search_intro'],body),encoding='utf-8')
AR_BODY={
'makkah':('مكة المكرمة بث مباشر','شاهد البث المباشر من المسجد الحرام في مكة المكرمة على مدار الساعة، واستمع إلى تلاوة القرآن الكريم.'),
'madinah':('المدينة المنورة بث مباشر','شاهد البث المباشر من المسجد النبوي في المدينة المنورة، مدينة رسول الله صلى الله عليه وسلم، على مدار الساعة.'),
'surahs':('سور القرآن الكريم','اقرأ سور القرآن الكريم وتدبر آياتها، وابدأ بسورة الكهف كاملة أو ابحث عن أي سورة بالعربية.'),
'adhkar':('الأذكار اليومية','أذكار الصباح والمساء وأذكار ما بعد الصلاة، حصن المسلم اليومي وطمأنينة القلب بذكر الله.'),
'duas':('الأدعية المستجابة','أدعية من القرآن الكريم والسنة النبوية للرزق والشفاء والفرج وقضاء الحاجات.'),
'names':('أسماء الله الحسنى','تعرّف على أسماء الله الحسنى التسعة والتسعين ومعانيها، وادعُ الله بها.'),
'prayer':('مواقيت الصلاة','مواقيت الصلاة اليوم في مكة المكرمة: الفجر والشروق والظهر والعصر والمغرب والعشاء.'),
'zakat':('حاسبة الزكاة','احسب زكاة مالك بسهولة: الزكاة ربع العشر، أي 2.5٪ من المال الذي بلغ النصاب وحال عليه الحول.'),
'ramadan':('رمضان المبارك','كل ما يهمك في شهر رمضان: الصيام والقيام وليلة القدر وزكاة الفطر وأدعية الشهر الفضيل.'),
'guides':('أدلة إسلامية','أدلة مبسطة في العقيدة والعبادة والسيرة والأخلاق، مكتوبة بالعربية.')}
for c,(title,desc) in AR_BODY.items():
 extra=''
 if c=='prayer':
  extra=('<div id="hq-prayer">جارٍ التحميل…</div><script>fetch("https://api.aladhan.com/v1/timingsByCity?city=Makkah&country=Saudi%20Arabia&method=4").then(function(r){return r.json()}).then(function(d){var t=d.data.timings,n={Fajr:"الفجر",Sunrise:"الشروق",Dhuhr:"الظهر",Asr:"العصر",Maghrib:"المغرب",Isha:"العشاء"};document.getElementById("hq-prayer").innerHTML=Object.keys(n).map(function(k){return "<p><strong>"+n[k]+"</strong>: "+t[k]+"</p>"}).join("")}).catch(function(){document.getElementById("hq-prayer").textContent="تعذر تحميل المواقيت الآن."});</script>')
 if c=='zakat':
  extra=('<label>إجمالي المال <input id="hq-wealth" type="number" min="0" inputmode="decimal"></label> <button type="button" id="hq-zakat-btn">احسب</button><p id="hq-zakat-out" aria-live="polite"></p><script>document.getElementById("hq-zakat-btn").onclick=function(){var v=parseFloat(document.getElementById("hq-wealth").value)||0;document.getElementById("hq-zakat-out").textContent="الزكاة المستحقة: "+(v*0.025).toLocaleString("ar")}; </script>')
 body=f'<h1>{title}</h1><p>{desc}</p>{extra}'+cards('ar',['kahf','tools','search','prayer','zakat','adhkar'])
 (ROOT/SLUGS['ar'][c]).write_text(page('ar',SLUGS['ar'][c],title,desc,body),encoding='utf-8')
body=f'<h1>سورة الكهف</h1><p>{L["ar"]["kahf_intro"]}</p>'+cards('ar',['tools','search','adhkar','duas'])
(ROOT/SLUGS['ar']['kahf']).write_text(page('ar',SLUGS['ar']['kahf'],'سورة الكهف كاملة',L['ar']['kahf_intro'],body),encoding='utf-8')
EDITIONS={'en':('en.sahih','Sahih International'),'fr':('fr.hamidullah','Muhammad Hamidullah'),'de':('de.bubenheim','Frank Bubenheim and Nadeem Elyas'),'es':('es.cortes','Julio Cortés')}
def fetch_surah(edition):
 req=urllib.request.Request(f'https://api.alquran.cloud/v1/surah/18/{edition}',headers={'User-Agent':'HolyQuraan-localize'})
 with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)['data']['ayahs']
arabic=fetch_surah('quran-uthmani'); assert len(arabic)==110
kahf_counts={}
for lg in LANGS:
 t=L[lg]; trans=fetch_surah(EDITIONS[lg][0]) if lg in EDITIONS else []
 if trans: assert len(trans)==110
 verses=[]
 for i,a in enumerate(arabic):
  tr=f'<p lang="{lg}">{html.escape(trans[i]["text"])}</p>' if trans else ''
  verses.append(f'<article id="v{i+1}" style="padding:16px 0;border-bottom:1px solid #e3eae6"><h3>{t["verse"]} {i+1}</h3><p dir="rtl" lang="ar" style="font-size:1.55rem;line-height:2.1;text-align:right">{html.escape(a["text"])}</p>{tr}</article>')
 opts=''.join(f'<option value="v{i+1}">{t["verse"]} {i+1}</option>' for i in range(110))
 credit=f'<p><small>{t["credit"]}: {EDITIONS[lg][1]}</small></p>' if lg in EDITIONS else ''
 section=('<!--kahf-full:start--><section id="full-text"><h2>'+t['kahf_full']+'</h2><p>'+t['kahf_intro']+'</p>'+credit
  +f'<label>{t["jump"]} <select onchange="if(this.value)location.hash=this.value"><option value=""></option>{opts}</select></label>'
  +''.join(verses)+'</section><!--kahf-full:end-->')
 p=ROOT/SLUGS[lg]['kahf']; s=p.read_text(encoding='utf-8'); s=__import__('subprocess').check_output(['git','show','ec6ccbb:fr/sourate-al-kahf.html'],text=True) if lg=='fr' and 'Premiers versets' not in s else s
 s=re.sub(r'<!--kahf-full:start-->.*?<!--kahf-full:end-->','',s,flags=re.S)
 s=re.sub(r'<p[^>]*>(?:(?!</p>).)*?(?:English page|page anglaise|englischen Seite|página en inglés|version anglaise|englische Version|versión en inglés|traduction anglaise|English translation|englische Übersetzung|englischer Übersetzung|traducción al inglés|traducción inglesa)(?:(?!</p>).)*?</p>','',s,flags=re.I|re.S)
 for marker in ('</main>','<footer','</body>'):
  if marker in s: s=s.replace(marker,section+marker,1); break
 else: s+=section
 p.write_text(s,encoding='utf-8'); kahf_counts[lg]=s.count('id="v')
LANG_WORDS={'en':{'en','english','anglais','englisch','inglés','ingles'},'fr':{'fr','français','francais','french','französisch','francés','frances'},'de':{'de','deutsch','german','allemand','alemán','aleman'},'es':{'es','español','espanol','spanish','espagnol','spanisch'},'ar':{'ar','العربية','arabic','arabe','arabisch','árabe'}}
leak_fixed=0
for p in sorted([x for x in ROOT.rglob('*.html') if '.git' not in x.parts]):
 path=str(p); lg=lang_of(path); s=p.read_text(encoding='utf-8',errors='ignore').replace('assets/global-nav.js"','assets/global-nav.js?v=3"')
 def fix_anchor(m,path=path,lg=lg):
  global leak_fixed
  attrs,inner=m.group(1),m.group(2); hm=re.search(r'href="([^"]*)"',attrs)
  if not hm or 'hreflang=' in attrs: return m.group(0)
  href=hm.group(1)
  if href.startswith(('#','mailto:','tel:','javascript:')): return m.group(0)
  frag=''
  if '#' in href: href,frag=href.split('#',1); frag='#'+frag
  if not href: return m.group(0)
  target=norm(urljoin('/'+path,href)); text=re.sub(r'<[^>]+>','',inner).strip().lower(); dest=None
  for tl,words in LANG_WORDS.items():
   if text in words: dest=by_path.get(norm(path),{}).get(tl,SLUGS[tl]['home']); break
  if dest is None and lang_of(target)!=lg:
   g=by_path.get(target,{})
   if lg in g: dest=g[lg]
   elif target in ('','fr/','de/','es/','ar/'): dest=SLUGS[lg]['home']
  if dest is None: return m.group(0)
  new=rel_href(path,dest)+frag
  if new==hm.group(1): return m.group(0)
  leak_fixed+=1
  return '<a'+attrs.replace('href="'+hm.group(1)+'"','href="'+new+'"')+'>'+inner+'</a>'
 s=re.sub(r'<a([^>]*)>(.*?)</a>',fix_anchor,s,flags=re.S|re.I)
 s=translate_html(s,lg)
 if by_path.get(norm(path)):
  s=re.sub(r'<link[^>]*rel="alternate"[^>]*>','',s)
  if '</head>' in s: s=s.replace('</head>',alternates(path)+'</head>',1)
 if 'global-nav.js' not in s and '</body>' in s:
  pre='' if lg=='en' and '/' not in path else '../'
  s=s.replace('</body>',f'<script src="{pre}assets/global-nav.js" defer></script></body>',1)
 if norm(path) in ('','fr/','de/','es/','ar/') and 'hq-tools-home' not in s:
  t=L[lg]; sec=f'<section id="hq-tools-home" style="max-width:960px;margin:auto;padding:24px 16px"><h2>{t["tools_h"]}</h2><p>{t["tools_intro"]}</p>'+cards(lg,['tools','search','prayer','zakat','kahf'])+'</section>'
  for marker in ('</main>','<footer','</body>'):
   if marker in s: s=s.replace(marker,sec+marker,1); break
 p.write_text(s,encoding='utf-8')
nav_data={lg:[{'label':L[lg][c],'href':'/'+SLUGS[lg][c]} for c in CONCEPTS] for lg in LANGS}
equiv={}
for g in groups:
 for lg,p in g.items(): equiv['/'+p]={'/'+k:'/'+v for k,v in g.items()}
data=json.dumps({'labels':L,'nav':nav_data,'equiv':equiv,'homes':{lg:'/'+SLUGS[lg]['home'] for lg in LANGS}},ensure_ascii=False)
js=r'''/* HolyQuraan global nav: localized, equivalent-page switcher, slim mobile header. */
(function(){
var D=__DATA__;var seg=location.pathname.split('/')[1];
var lang=['fr','de','es','ar'].indexOf(seg)>-1?seg:'en';var t=D.labels[lang];
document.documentElement.lang=lang;if(lang==='ar')document.documentElement.dir='rtl';
function norm(p){return p.replace('index.html','')}
function equivalent(lg){var g=D.equiv[norm(location.pathname)];if(g&&g['/'+lg])return g['/'+lg];
var alt=document.querySelector('link[rel="alternate"][hreflang="'+lg+'"]');
if(alt)return alt.getAttribute('href');return D.homes[lg]}
var css='.hq-announce{background:#0b3d2e;color:#fff;text-align:center;padding:7px 12px;font-size:.92rem}'
+'.hq-bar{position:sticky;top:0;z-index:60;background:#fff;border-bottom:1px solid #d8e2dc;display:flex;align-items:center;gap:10px;padding:10px 16px;flex-wrap:wrap}'
+'.hq-brand{font-weight:800;font-size:1.25rem;color:#0b3d2e;text-decoration:none;margin-inline-end:auto}'
+'.hq-langs{display:flex;gap:4px}.hq-langs a{padding:5px 9px;border:1px solid #cfe0d6;border-radius:999px;text-decoration:none;color:#0b3d2e;font-size:.85rem}'
+'.hq-langs a[aria-current="true"]{background:#0b3d2e;color:#fff}'
+'.hq-toggle{display:none;padding:8px 14px;border:1px solid #cfe0d6;border-radius:999px;background:#fff}'
+'.hq-nav{display:flex;gap:4px;flex-wrap:wrap;width:100%}.hq-nav a{padding:7px 10px;border-radius:999px;text-decoration:none;color:#123}.hq-nav a:hover{background:#eef5f1}'
+'.hq-footer{background:#0b3d2e;color:#e8f2ec;padding:34px 16px;margin-top:48px}.hq-footer a{color:#fff}.hq-footer nav{display:flex;gap:14px;flex-wrap:wrap;margin:12px 0}'
+'@media(max-width:760px){.hq-announce{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:.8rem;padding:5px 10px}'
+'.hq-bar{padding:7px 10px;gap:7px}.hq-brand{font-size:1.05rem}.hq-toggle{display:block}'
+'.hq-langs{order:3;width:100%;overflow-x:auto;padding-bottom:2px}.hq-langs a{padding:4px 8px;font-size:.8rem;white-space:nowrap}'
+'.hq-nav{display:none;flex-direction:column}.hq-nav.hq-open{display:flex}.hq-nav a{padding:10px}}';
var style=document.createElement('style');style.textContent=css;document.head.appendChild(style);
var langs=[['en','EN'],['fr','FR'],['de','DE'],['es','ES'],['ar','العربية']];
var header=document.createElement('header');header.className='hq-global';
header.innerHTML='<div class="hq-announce"></div><div class="hq-bar"><a class="hq-brand" href="'+D.homes[lang]+'">HolyQuraan</a>'
+'<button class="hq-toggle" type="button" aria-expanded="false" aria-controls="hq-nav"></button>'
+'<div class="hq-langs" role="navigation"></div><nav class="hq-nav" id="hq-nav"></nav></div>';
header.querySelector('.hq-announce').textContent=t.announce;
var toggle=header.querySelector('.hq-toggle');toggle.textContent='☰ '+t.menu;
var langBox=header.querySelector('.hq-langs');langBox.setAttribute('aria-label',t.languages);
langs.forEach(function(x){var a=document.createElement('a');a.href=equivalent(x[0]);a.textContent=x[1];a.hreflang=x[0];a.lang=x[0];if(x[0]===lang)a.setAttribute('aria-current','true');langBox.appendChild(a)});
var nav=header.querySelector('.hq-nav');nav.setAttribute('aria-label',t.primary);
D.nav[lang].forEach(function(item){var a=document.createElement('a');a.href=item.href;a.textContent=item.label;nav.appendChild(a)});
toggle.onclick=function(){toggle.setAttribute('aria-expanded',nav.classList.toggle('hq-open'))};
document.body.insertBefore(header,document.body.firstChild);
document.querySelectorAll('body>header,body>nav,nav,footer').forEach(function(el){if(header.contains(el)||el.classList.contains('hq-footer'))return;
var al=el.getAttribute('aria-label')||'';if(el.tagName==='FOOTER'||(el.tagName==='HEADER'&&/HolyQuraan/.test(el.textContent||''))||/99 Names|Makkah Live|Madinah Live|English/.test(el.textContent||'')||['Main','Primary','Explore'].indexOf(al)>-1)el.remove()});
document.querySelectorAll('a[href]').forEach(function(a){if(header.contains(a)||a.hreflang)return;
var u;try{u=new URL(a.getAttribute('href'),location.href)}catch(e){return}
if(u.origin!==location.origin)return;var g=D.equiv[norm(u.pathname)];
if(g&&g['/'+lang]&&norm(u.pathname)!==g['/'+lang])a.href=g['/'+lang]+u.hash});
var footer=document.createElement('footer');footer.className='hq-footer';
var fnav=D.nav[lang].map(function(i){return '<a href="'+i.href+'">'+i.label+'</a>'}).join('');
var flangs=langs.map(function(x){return '<a hreflang="'+x[0]+'" lang="'+x[0]+'" href="'+equivalent(x[0])+'">'+x[1]+'</a>'}).join(' ');
footer.innerHTML='<strong>HolyQuraan</strong><p></p><h2 style="font-size:1rem">'+t.explore+'</h2><nav aria-label="'+t.explore+'">'+fnav+'</nav><nav aria-label="'+t.languages+'">'+flangs+'</nav><p>© HolyQuraan</p>';
footer.querySelector('p').textContent=t.footer;document.body.appendChild(footer);
})();
'''
(ROOT/'assets'/'global-nav.js').write_text(js.replace('__DATA__',data),encoding='utf-8')
old={}; idx_path=ROOT/'search-index.json'
if idx_path.exists():
 try:
  d=json.loads(idx_path.read_text(encoding='utf-8'))
  for e in (d.get('pages',d) if isinstance(d,dict) else d): old[norm(e.get('url',''))]=e
 except Exception: pass
def category(path):
 n=path.lower()
 if any(k in n for k in ('live','direct','direkt','directo')): return 'Live'
 if any(k in n for k in ('kahf','surah','sourate','sure-','sura','surahs','sourates','suren','suras')): return 'Surahs'
 if any(k in n for k in ('dua','invocation','bittgebet','suplica','adhkar','evocation','gedenken','recuerdo')): return 'Duas'
 if any(k in n for k in ('prayer','priere','gebetszeit','oracion')): return 'Prayer'
 if any(k in n for k in ('zakat','tools','search','tasbih','qibla','memorize','calculator','rechner','calcul')): return 'Tools'
 if any(k in n for k in ('guide','ratgeber','guia','ramadan','names','noms','namen','nombres')): return 'Guides'
 return 'General'
pages=[]
for p in sorted([x for x in ROOT.rglob('*.html') if '.git' not in x.parts]):
 path=str(p); s=p.read_text(encoding='utf-8',errors='ignore')
 title=re.search(r'<title>(.*?)</title>',s,re.S); desc=re.search(r'name="description" content="([^"]*)"',s)
 pages.append({'title':html.unescape(re.sub(r'\s*\|\s*HolyQuraan.*$','',title.group(1)).strip()) if title else path,'url':'/'+norm(path),'description':html.unescape(desc.group(1)) if desc else '','category':category(path),'lang':lang_of(path),'keywords':old.get(norm(path),{}).get('keywords','')})
idx_path.write_text(json.dumps({'pages':pages},ensure_ascii=False,indent=1),encoding='utf-8')
sm=ROOT/'sitemap.xml'
if sm.exists():
 s=sm.read_text(encoding='utf-8',errors='ignore')
 add=''.join(f'<url><loc>{BASE}/{norm(SLUGS[lg][c])}</loc></url>' for lg in LANGS for c in CONCEPTS if f'{BASE}/{norm(SLUGS[lg][c])}' not in s)
 if add and '</urlset>' in s: sm.write_text(s.replace('</urlset>',add+'</urlset>'),encoding='utf-8')
remaining=0
for p in sorted([x for x in ROOT.rglob('*.html') if '.git' not in x.parts]):
 lg=lang_of(str(p)); s=p.read_text(encoding='utf-8',errors='ignore')
 for attrs,inner in re.findall(r'<a([^>]*)>(.*?)</a>',s,flags=re.S|re.I):
  hm=re.search(r'href="([^"]*)"',attrs)
  if not hm or 'hreflang=' in attrs or hm.group(1).startswith(('#','mailto:','http')): continue
  target=norm(urljoin('/'+str(p),hm.group(1).split('#')[0]))
  if lang_of(target)!=lg and lg in by_path.get(target,{}) and re.sub(r'<[^>]+>','',inner).strip().lower() not in set().union(*LANG_WORDS.values()): remaining+=1; print('LEAK',p,hm.group(1))
report=['# Localization UX report','',f'- Leakage/switcher links rewritten: {leak_fixed}',f'- Remaining cross-language links with same-language equivalent: {remaining}','- Full Al-Kahf verse anchors: '+', '.join(f'{k}={v}' for k,v in kahf_counts.items()),'- Search pages: '+', '.join(SLUGS[lg]['search'] for lg in LANGS),'- Tools hubs: '+', '.join(SLUGS[lg]['tools'] for lg in LANGS),f'- Search index entries: {len(pages)} ('+', '.join(f"{lg}={sum(1 for e in pages if e['lang']==lg)}" for lg in LANGS)+')','- Slim mobile header, equivalent-page switcher, localized nav/footer/widgets/accents/names.']
(ROOT/'LOCALIZATION_REPORT.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
print('\n'.join(report))
assert all(v==110 for v in kahf_counts.values()),kahf_counts
assert remaining==0,remaining
