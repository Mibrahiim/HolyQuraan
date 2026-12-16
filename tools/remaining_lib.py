import html, json, os, re, time, urllib.request
BASE="https://holyquraan.live/"
CSS='''*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:#071510;color:#eef6f0;line-height:1.65}a{color:#f3d27a}header.top{background:#0b241a;border-bottom:2px solid #c9a227;padding:14px 18px;position:sticky;top:0;z-index:5}header.top nav{display:flex;flex-wrap:wrap;gap:10px 16px;max-width:1100px;margin:auto}header.top a{text-decoration:none;font-weight:600}main{max-width:1100px;margin:auto;padding:26px 18px 60px}.hero{background:linear-gradient(135deg,#0d2f21,#123f2c);border:1px solid #c9a22755;border-radius:18px;padding:28px;margin-bottom:22px}h1{font-size:2rem;line-height:1.25;margin:.2em 0}h2{color:#f3d27a;margin-top:1.6em}.card{background:#0d2319;border:1px solid #ffffff22;border-radius:14px;padding:18px;margin:14px 0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}.grid .card{margin:0}.ar{font-size:1.9rem;line-height:2.1;direction:rtl;text-align:right;font-family:"Traditional Arabic","Scheherazade New",serif}.tr{color:#bcd6c4;font-style:italic}.meta{color:#bcd6c4}.chip{display:inline-block;background:#17402d;border:1px solid #c9a22766;border-radius:999px;padding:2px 12px;margin:3px}table{width:100%;border-collapse:collapse;margin:14px 0}th,td{border:1px solid #ffffff2a;padding:9px;text-align:left}th{background:#123f2c}input,select{width:100%;padding:12px;border-radius:10px;border:1px solid #c9a22788;background:#081a12;color:#fff;font-size:1rem;margin:6px 0 14px}button,.btn{display:inline-block;background:#c9a227;color:#071510;border:0;border-radius:10px;padding:11px 18px;font-weight:700;cursor:pointer;text-decoration:none;margin:4px 4px 4px 0}audio{width:100%;margin-top:8px}.big{font-size:2.4rem;font-weight:800;color:#f3d27a}footer{border-top:1px solid #ffffff2a;padding:26px 18px;color:#bcd6c4}footer div{max-width:1100px;margin:auto}details{background:#0d2319;border-radius:12px;padding:14px 18px;margin:10px 0}summary{cursor:pointer;font-weight:700}.result{font-size:1.3rem}.hidden{display:none}@media(max-width:640px){h1{font-size:1.55rem}.ar{font-size:1.55rem}}'''
EN_NAV=[("index.html","Home"),("surahs.html","Surahs"),("short-surahs.html","Short Surahs"),("40-rabbana-duas.html","40 Rabbana Duas"),("daily-verse-dua-name.html","Daily Verse"),("prayer-times-makkah-madinah.html","Prayer Times"),("zakat-calculator.html","Zakat"),("learn-quranic-arabic.html","Quranic Arabic"),("memorize-quran.html","Memorize"),("search.html","Search")]
def esc(x):
  return html.escape(str(x),quote=True)
def fetch_json(url):
  last=None
  for i in range(4):
    try:
      req=urllib.request.Request(url,headers={"User-Agent":"HolyQuraan generator"})
      with urllib.request.urlopen(req,timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))
    except Exception as e:
      last=e
      time.sleep(2+i*2)
  raise RuntimeError("fetch failed "+url+" "+str(last))
def write(path,content):
  d=os.path.dirname(path)
  if d:
    os.makedirs(d,exist_ok=True)
  with open(path,"w",encoding="utf-8") as f:
    f.write(content)
  print("wrote",path,len(content))
def page(path,title,desc,body,lang="en",nav=None,alternates=None,faq=None):
  prefix="../"*path.count("/")
  links=nav or [(prefix+h,l) for h,l in EN_NAV]
  navhtml="".join('<a href="%s">%s</a>'%(esc(h),esc(l)) for h,l in links)
  alt=""
  if alternates:
    alt="".join('<link rel="alternate" hreflang="%s" href="%s">'%(esc(k),esc(BASE+v)) for k,v in alternates.items())
  ld={"@context":"https://schema.org","@type":"Article","headline":title,"description":desc,"inLanguage":lang,"url":BASE+path,"publisher":{"@type":"Organization","name":"HolyQuraan","url":BASE}}
  scripts='<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False)+"</script>"
  if faq:
    fd={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]}
    scripts+='<script type="application/ld+json">'+json.dumps(fd,ensure_ascii=False)+"</script>"
  return ('<!DOCTYPE html><html lang="'+lang+'"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
  '<meta name="referrer" content="strict-origin-when-cross-origin"><title>'+esc(title)+'</title><meta name="description" content="'+esc(desc)+'">'
  '<link rel="canonical" href="'+BASE+path+'">'+alt+'<meta property="og:title" content="'+esc(title)+'">'
  '<meta property="og:description" content="'+esc(desc)+'"><meta property="og:type" content="article"><meta property="og:url" content="'+BASE+path+'">'
  '<meta name="robots" content="index,follow"><style>'+CSS+'</style>'+scripts+'</head><body>'
  '<header class="top"><nav aria-label="Main">'+navhtml+'</nav></header><main>'+body+'</main>'
  '<footer><div><p><a href="'+prefix+'index.html">HolyQuraan.live</a> — Holy Quran live from Makkah and Madinah, surahs, duas, adhkar and tools. Arabic text: Uthmani script via AlQuran Cloud; translation: Saheeh International unless noted. Verify religious rulings with qualified scholars.</p></div></footer></body></html>')
BISM=["بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ ","بِسْمِ ٱللَّهِ ٱلرَّحْمٰنِ ٱلرَّحِيمِ ","بسم الله الرحمن الرحيم "]
def clean_ar(t,first):
  if first:
    for b in BISM:
      if t.startswith(b):
        return t[len(b):]
  return t
def get_surah(num,edition="en.sahih"):
  d=fetch_json("https://api.alquran.cloud/v1/surah/%d/editions/quran-uthmani,%s,en.transliteration,ar.alafasy"%(num,edition))["data"]
  ar,tr,tl,au=[x["ayahs"] for x in d]
  out=[]
  for i in range(len(ar)):
    out.append({"n":ar[i]["numberInSurah"],"ar":clean_ar(ar[i]["text"],i==0),"tr":tr[i]["text"],"tl":tl[i]["text"],"audio":au[i].get("audio","")})
  return out
def get_ayah(ref,edition="en.sahih"):
  d=fetch_json("https://api.alquran.cloud/v1/ayah/%s/editions/quran-uthmani,%s,en.transliteration,ar.alafasy"%(ref,edition))["data"]
  return {"ref":ref,"ar":d[0]["text"],"tr":d[1]["text"],"tl":d[2]["text"],"audio":d[3].get("audio","")}
def verse_cards(verses,surah_num=None):
  h=""
  for v in verses:
    ref=("%d:%d"%(surah_num,v["n"])) if surah_num else v.get("ref","")
    h+='<article class="card verse"><p class="meta">Verse '+esc(ref)+'</p><p class="ar" lang="ar">'+esc(v["ar"])+'</p>'
    if v.get("tl"):
      h+='<p class="tr">'+esc(v["tl"])+'</p>'
    h+='<p>'+esc(v["tr"])+'</p>'
    if v.get("audio"):
      h+='<audio controls preload="none" src="'+esc(v["audio"])+'"></audio>'
    h+="</article>"
  return h
def faq_html(faq):
  return "<h2>Frequently asked questions</h2>"+"".join("<details><summary>"+esc(q)+"</summary><p>"+esc(a)+"</p></details>" for q,a in faq)
def surah_page(s,all_surahs):
  num,slug,name,arabic,meaning,count,place,summary,themes,context=s
  verses=get_surah(num)
  if len(verses)!=count:
    raise RuntimeError("verse count "+slug)
  path="surah-"+slug+".html"
  idx=[x[1] for x in all_surahs].index(slug)
  prev=all_surahs[idx-1] if idx>0 else None
  nxt=all_surahs[idx+1] if idx+1<len(all_surahs) else None
  navlinks=""
  if prev:
    navlinks+='<a class="btn" href="surah-'+prev[1]+'.html">Previous: '+esc(prev[2])+'</a>'
  if nxt:
    navlinks+='<a class="btn" href="surah-'+nxt[1]+'.html">Next: '+esc(nxt[2])+'</a>'
  chips="".join('<span class="chip">'+esc(t.strip())+'</span>' for t in themes.split(","))
  days=max(1,(count+2)//3)
  faq=[("How many verses are in Surah "+name+"?","Surah "+name+" is chapter "+str(num)+" and has "+str(count)+" verses. It is classified as "+place+"."),("What does "+name+" mean?",name+" means "+meaning+". "+summary),("What are the main themes?","Its main themes are "+themes.lower()+". "+context),("How can I memorize it?","Memorize three verses a day with the audio on this page, repeat each verse ten times, pray with the new verses, and revise weekly. At that pace it takes about "+str(days)+" days."),("When is it recited?","In daily prayers, especially by those who have memorized the short surahs of Juz Amma, and reflected on for its themes: "+themes.lower()+".")]
  body=('<section class="hero"><p class="meta">Surah '+str(num)+' · '+place+' · '+str(count)+' verses · Juz 30</p><h1>Surah '+esc(name)+' <span lang="ar">'+esc(arabic)+'</span></h1>'
  '<p><strong>'+esc(meaning)+'.</strong> '+esc(summary)+'</p><p>'+chips+'</p><p><a class="btn" href="short-surahs.html">All short surahs</a><a class="btn" href="memorize-quran.html">Memorization planner</a><a class="btn" href="index.html">Watch Makkah live</a></p></section>'
  '<h2>Surah '+esc(name)+' in Arabic with translation, transliteration and audio</h2><p class="ar" lang="ar">بِسْمِ ٱللَّهِ ٱلرَّحْمَـٰنِ ٱلرَّحِيمِ</p>'+verse_cards(verses,num)+
  '<h2>Context and virtues</h2><div class="card"><p>'+esc(context)+'</p><p>'+esc(summary)+'</p></div>'
  '<h2>Lessons to live by</h2><div class="card"><ul><li>Reflect on its central themes: '+esc(themes.lower())+'.</li><li>Recite it in prayer this week until the meanings settle in the heart.</li><li>Teach one verse to family or a friend; teaching fixes memorization.</li><li>Act on one command or warning from the surah today, however small.</li></ul></div>'
  '<h2>Memorize Surah '+esc(name)+' in '+str(days)+' days</h2><div class="card"><p>Three verses a day: listen, read the transliteration, repeat ten times, then recite from memory in Salah. Revise yesterday before adding today. Use the <a href="memorize-quran.html">hifz planner and tracker</a> and the <a href="learn-quranic-arabic.html">Quranic Arabic guide</a>.</p></div>'
  +faq_html(faq)+'<h2>Continue reading</h2><p>'+navlinks+'<a class="btn" href="40-rabbana-duas.html">40 Rabbana duas</a><a class="btn" href="daily-verse-dua-name.html">Daily verse, dua and name</a></p>'
  '<h2>Sources</h2><p>Arabic Uthmani text, Saheeh International translation, transliteration and Mishary Alafasy audio via AlQuran Cloud. Tafsir summaries cross-checked with Ibn Kathir and Tafsir as-Saadi themes. For detailed exegesis see <a href="https://quran.com/'+str(num)+'" rel="noopener">Quran.com chapter '+str(num)+'</a>.</p>')
  title="Surah "+name+" ("+arabic+") - Arabic, Translation, Transliteration, Audio and Benefits | HolyQuraan"
  desc="Read and listen to Surah "+name+", chapter "+str(num)+" ("+meaning+", "+str(count)+" verses, "+place+") in Arabic with English translation, transliteration, audio, themes, context, lessons and a memorization plan."
  write(path,page(path,title,desc,body,faq=faq))
  return path
def rabbana_body(items,lang,strings):
  cards=""
  for i,(ref,theme,context,v) in enumerate(items,1):
    cards+=('<article class="card dua" data-search="'+esc((ref+" "+theme+" "+context+" "+v["tr"]).lower())+'"><p class="meta">'+str(i)+' · Quran '+esc(ref)+' · '+esc(theme)+'</p>'
    '<p class="ar" lang="ar">'+esc(v["ar"])+'</p><p class="tr">'+esc(v["tl"])+'</p><p>'+esc(v["tr"])+'</p><p class="meta">'+esc(context)+'</p>'
    '<audio controls preload="none" src="'+esc(v["audio"])+'"></audio><button type="button" class="copy" data-copy="'+esc(v["ar"]+" ("+ref+")")+'">'+esc(strings["copy"])+'</button></article>')
  plan="".join("<tr><td>"+str(d+1)+"</td><td>"+", ".join(x[0] for x in items[d*6:(d+1)*6])+"</td></tr>" for d in range(7))
  return ('<section class="hero"><h1>'+esc(strings["h1"])+'</h1><p>'+esc(strings["intro"])+'</p></section>'
  '<label>'+esc(strings["search"])+'<input id="q" type="search" placeholder="2:201, forgiveness, parents..."></label><div id="list">'+cards+'</div>'
  '<h2>'+esc(strings["plan"])+'</h2><table><tr><th>Day</th><th>Verses</th></tr>'+plan+'</table>'
  '<h2>'+esc(strings["how"])+'</h2><div class="card"><p>'+esc(strings["howtext"])+'</p></div>'
  '<script>var q=document.getElementById("q");q.addEventListener("input",function(){var s=q.value.toLowerCase();document.querySelectorAll(".dua").forEach(function(c){c.classList.toggle("hidden",s&&c.dataset.search.indexOf(s)<0)})});document.querySelectorAll(".copy").forEach(function(b){b.addEventListener("click",function(){navigator.clipboard&&navigator.clipboard.writeText(b.dataset.copy);b.textContent="Copied"})});</script>')
def short_hub(surahs):
  cards=""
  for s in surahs:
    cards+='<div class="card"><h3><a href="surah-'+s[1]+'.html">'+str(s[0])+'. Surah '+esc(s[2])+' <span lang="ar">'+esc(s[3])+'</span></a></h3><p class="meta">'+esc(s[4])+' · '+str(s[5])+' verses · '+esc(s[6])+'</p><p>'+esc(s[7][:150])+'...</p></div>'
  extra=[("surah-al-ala.html","Al-Ala (87)"),("surah-al-fajr.html","Al-Fajr (89)"),("surah-al-alaq.html","Al-Alaq (96)"),("surah-al-ikhlas.html","Al-Ikhlas (112)"),("surah-al-falaq.html","Al-Falaq (113)"),("surah-an-nas.html","An-Nas (114)")]
  faq=[("What are the short surahs of the Quran?","The short surahs are mainly the chapters of Juz Amma (Juz 30), from An-Naba (78) to An-Nas (114). The shortest is Al-Kawthar with three verses, followed by Al-Asr and An-Nasr."),("Which short surah should I memorize first?","Start with Al-Fatiha, then Al-Ikhlas, Al-Falaq, An-Nas, Al-Kawthar, Al-Asr and An-Nasr, then work backwards through Juz Amma using our memorization planner."),("Why are short surahs searched so often?","Surahs such as Ad-Duha and Ash-Sharh comfort anxiety and hardship, Al-Qadr is sought in Ramadan, and Al-Kafirun, Al-Kawthar and Al-Masad are recited in prayer and taught to children.")]
  body=('<section class="hero"><h1>Short Surahs of the Quran with Arabic, Translation and Audio</h1><p>Ad-Duha, Ash-Sharh, Al-Qadr, Al-Asr, Al-Kawthar, Al-Kafirun, An-Nasr, Al-Masad and every short surah from Al-Balad to Al-Masad: read the Arabic, understand the meaning, listen verse by verse and memorize with a plan.</p></section>'
  '<div class="grid">'+cards+'</div><h2>More short surahs</h2><p>'+"".join('<a class="btn" href="'+h+'">'+esc(l)+'</a>' for h,l in extra)+'</p>'
  '<h2>A gentle memorization order</h2><div class="card"><ol><li>Al-Ikhlas, Al-Falaq, An-Nas for daily protection.</li><li>Al-Kawthar, Al-Asr, An-Nasr, Al-Masad: three verses each.</li><li>Al-Kafirun, Al-Maun, Quraysh, Al-Fil.</li><li>Ad-Duha and Ash-Sharh for comfort; Al-Qadr for Ramadan.</li><li>Then Al-Balad through At-Takathur, three verses a day.</li></ol><p>Track progress in the <a href="memorize-quran.html">memorization planner</a>.</p></div>'+faq_html(faq))
  write("short-surahs.html",page("short-surahs.html","Short Surahs: Ad-Duha, Ash-Sharh, Al-Qadr, Al-Asr, Al-Kawthar, Al-Kafirun, An-Nasr, Al-Masad | HolyQuraan","All the short searched surahs of Juz Amma with Arabic text, English translation, transliteration, audio, themes and memorization plans.",body,faq=faq))
