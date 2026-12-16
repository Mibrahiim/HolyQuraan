import datetime, html, json, os, re
from remaining_data import SURAHS, RABBANA, DAILY_VERSES, NAMES_FALLBACK
from remaining_lib import *
from remaining_tools import daily_page, zakat_page, prayer_page, search_page, arabic_page, memorize_page
from remaining_loc import LOC, localized_pages
def all_html():
 out=[]
 for root,dirs,files in os.walk("."):
  if ".git" in root: continue
  dirs[:]=[d for d in dirs if d!=".git"]
  for f in files:
   if f.endswith(".html"): out.append(os.path.join(root,f)[2:])
 return sorted(out)
def read(p):
 with open(p,encoding="utf-8",errors="ignore") as f: return f.read()
def save(p,c):
 with open(p,"w",encoding="utf-8") as f: f.write(c)
def get_names():
 try:
  d=fetch_json("https://api.aladhan.com/v1/asmaAlHusna")["data"]
  names=[{"number":x["number"],"name":x["name"],"transliteration":x["transliteration"],"meaning":x["en"]["meaning"]} for x in d]
  if len(names)>=99: return names[:99]
 except Exception as e: print("names fallback",e)
 return [{"number":n,"name":a,"transliteration":t,"meaning":m} for n,a,t,m in NAMES_FALLBACK]
def rabbana_items(edition="en.sahih"):
 return [(ref,theme,ctx,get_ayah(ref,edition)) for ref,theme,ctx in RABBANA]
EN_RABBANA={"h1":"40 Rabbana Duas from the Quran with Arabic, Translation and Audio","intro":"Forty Quranic duas beginning with Rabbana (our Lord): Arabic text, transliteration, English translation, audio, theme and context for each verse — from Ibrahim and Ismail to Adam, Musa, Isa and the angels praying for believers.","search":"Search the 40 duas","copy":"Copy dua","plan":"7-day reading plan","how":"How to use these duas","howtext":"Recite a few after each prayer, in sujood and in the last third of the night. Understand the meaning, then call on Allah in your own words. The most comprehensive is 2:201: Our Lord, give us good in this world and good in the Hereafter. Pair them with the daily verse, dua and name archive."}
def main():
 before=set(all_html())
 print("existing html",len(before))
 for s in SURAHS: surah_page(s,SURAHS)
 short_hub(SURAHS)
 items=rabbana_items()
 assert len(items)==40
 faq=[("What does Rabbana mean?","Rabbana means Our Lord. The Quran teaches believers to call on Allah with this word in forty famous duas collected on this page."),("What is the most comprehensive Rabbana dua?","Verse 2:201: Our Lord, give us good in this world and good in the Hereafter and shield us from the punishment of the Fire. The Prophet recited it most often between the Yemeni Corner and the Black Stone."),("Which Rabbana dua is for parents?","Ibrahim dua in 14:41: Our Lord, forgive me and my parents and the believers on the Day the account is established.")]
 write("40-rabbana-duas.html",page("40-rabbana-duas.html","40 Rabbana Duas from the Quran: Arabic, Translation, Transliteration, Audio | HolyQuraan","All 40 Rabbana duas with Arabic, transliteration, English translation, audio, themes, context and a 7-day plan.",rabbana_body(items,"en",EN_RABBANA)+faq_html(faq),faq=faq))
 names=get_names()
 verses=[get_ayah(r) for r in DAILY_VERSES]
 duas=[dict(v[3],ref=v[0]) for v in items]
 daily_page(verses,duas,names)
 zakat_page(); prayer_page(); search_page(); arabic_page(); memorize_page(SURAHS)
 for lang in LOC:
  ed=LOC[lang]["edition"]
  li=rabbana_items(ed)
  lv=[get_ayah(r,ed) for r in DAILY_VERSES]
  localized_pages(lang,SURAHS,li,{"verses":lv,"duas":[dict(v[3],ref=v[0]) for v in li],"names":names})
 fix_site(before)
 build_index_sitemap()
 print("done html",len(all_html()))
NAV_LABELS={"en":["Short Surahs","40 Rabbana Duas","Daily Verse & Dua","Makkah & Madinah Prayer Times","Zakat Calculator","Quranic Arabic","Memorize Quran","Search"],"ar":["السور القصيرة","40 دعاء ربنا","آية ودعاء اليوم","مواقيت مكة والمدينة","حاسبة الزكاة","العربية القرآنية","حفظ القرآن","بحث"]}
NAV_HREFS=["short-surahs.html","40-rabbana-duas.html","daily-verse-dua-name.html","prayer-times-makkah-madinah.html","zakat-calculator.html","learn-quranic-arabic.html","memorize-quran.html","search.html"]
def nav_snippet(path):
   prefix="../"*path.count("/")
   lang=path.split("/")[0] if "/" in path else "en"
   if lang in LOC:
    labels=LOC[lang]["nav"][1:]; slugs=LOC[lang]["slugs"]
    hrefs=[slugs["short"],slugs["rabbana"],slugs["daily"],slugs["prayer"],slugs["zakat"],slugs["arabic"],"../memorize-quran.html","../search.html"]
    pairs=list(zip(hrefs,labels))
   else:
    labels=NAV_LABELS.get(lang,NAV_LABELS["en"])
    pairs=[(prefix+h,l) for h,l in zip(NAV_HREFS,labels)]
   links="".join('<a href="'+h+'" style="color:#f3d27a;margin:4px 10px;display:inline-block">'+esc(l)+'</a>' for h,l in pairs)
   return '<nav id="remaining-nav" aria-label="Explore" style="background:#0b241a;border-top:2px solid #c9a227;padding:18px;text-align:center;font-family:system-ui,sans-serif">'+links+'</nav>'
def insert_before(c,snippet,markers):
   for m in markers:
    if m in c: return c.replace(m,snippet+m,1)
   return c+snippet
def fix_site(before):
   for path in all_html():
    c=read(path); orig=c
    # Live embed fix: YouTube returns error 153 when no Referer is sent.
    c=c.replace("no-referrer","strict-origin-when-cross-origin")
    c=re.sub(r'<iframe(?![^>]*referrerpolicy)([^>]*youtube[^>]*)>',r'<iframe referrerpolicy="strict-origin-when-cross-origin"\1>',c,flags=re.I)
    if path in before and "remaining-nav" not in c:
     c=insert_before(c,nav_snippet(path),["</body>"])
    if c!=orig: save(path,c); print("fixed",path)
   # Homepage hub section + fallback live links + SearchAction
   if os.path.exists("index.html"):
    c=read("index.html")
    if "remaining-home" not in c:
     cards="".join('<a href="'+h+'" style="display:block;background:#0d2319;border:1px solid #c9a22766;border-radius:14px;padding:16px;color:#eef6f0;text-decoration:none"><strong style="color:#f3d27a">'+esc(l)+'</strong><br>'+esc(d)+'</a>' for h,l,d in [
     ("short-surahs.html","Short Surahs","Ad-Duha, Ash-Sharh, Al-Qadr, Al-Asr, Al-Kawthar, Al-Kafirun, An-Nasr, Al-Masad with audio"),
     ("40-rabbana-duas.html","40 Rabbana Duas","Quranic duas with Arabic, translation and audio"),
     ("daily-verse-dua-name.html","Daily Verse, Dua & Name","With a 30-day archive"),
     ("prayer-times-makkah-madinah.html","Makkah & Madinah Prayer Times","Live times and monthly timetable"),
     ("zakat-calculator.html","Zakat Calculator","Nisab, 2.5% and recipients explained"),
     ("learn-quranic-arabic.html","Quranic Arabic","Alphabet, frequent words and grammar"),
     ("memorize-quran.html","Memorize the Quran","Hifz planner, schedule and tracker"),
     ("search.html","Search HolyQuraan","Find any surah, dua or guide")])
     sec='<section id="remaining-home" style="max-width:1100px;margin:30px auto;padding:0 18px;font-family:system-ui,sans-serif"><h2 style="color:#f3d27a">Explore the Quran</h2><div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px">'+cards+'</div><p id="watch-live-fallback">If the live player does not load, watch directly: <a href="https://www.youtube.com/watch?v=IsJTAdC3-Jw" rel="noopener">Makkah live on YouTube</a>.</p></section>'
     c=insert_before(c,sec,["</main>","<footer","</body>"])
    if "SearchAction" not in c:
     ld='<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebSite","name":"HolyQuraan","url":"https://holyquraan.live/","potentialAction":{"@type":"SearchAction","target":"https://holyquraan.live/search.html?q={query}","query-input":"required name=query"}}</script>'
     c=insert_before(c,ld,["</head>","</body>"])
    save("index.html",c)
   if os.path.exists("surahs.html"):
    c=read("surahs.html")
    if "remaining-short" not in c:
     links="".join('<a href="surah-'+s[1]+'.html" style="margin:4px 10px;display:inline-block">'+str(s[0])+'. '+esc(s[2])+'</a>' for s in SURAHS)
     sec='<section id="remaining-short" style="max-width:1100px;margin:30px auto;padding:0 18px"><h2>Short surahs (Juz Amma)</h2><p>'+links+'</p><p><a href="short-surahs.html">All short surahs with audio and memorization order</a></p></section>'
     c=insert_before(c,sec,["</main>","<footer","</body>"]); save("surahs.html",c)
   for lang in LOC:
    p=lang+"/index.html"
    if os.path.exists(p):
     c=read(p)
     if "remaining-nav" not in c:
      c=insert_before(c,nav_snippet(p),["</body>"]); save(p,c)
def build_index_sitemap():
   today=datetime.datetime.utcnow().date().isoformat()
   index=[]; urls=[]
   for path in all_html():
    if path in ("404.html",) or "google" in path: continue
    c=read(path)
    mt=re.search(r"<title>(.*?)</title>",c,re.S|re.I); md=re.search(r'name="description" content="(.*?)"',c,re.S|re.I)
    title=html.unescape(re.sub(r"<[^>]+>","",mt.group(1))).strip() if mt else path
    desc=html.unescape(md.group(1)).strip() if md else ""
    index.append({"title":title[:180],"desc":desc[:300],"url":path})
    loc=BASE if path=="index.html" else BASE+path[:-10] if path.endswith("/index.html") else BASE+path
    pri="1.0" if path=="index.html" else "0.8" if "/" not in path else "0.7"
    urls.append((loc,pri))
   index.sort(key=lambda x:x["url"])
   save("search-index.json",json.dumps(index,ensure_ascii=False))
   sm=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
   for loc,pri in sorted(set(urls)):
    sm.append("<url><loc>"+html.escape(loc)+"</loc><lastmod>"+today+"</lastmod><priority>"+pri+"</priority></url>")
   sm.append("</urlset>")
   save("sitemap.xml","\n".join(sm)+"\n")
   print("search index",len(index),"sitemap",len(set(urls)))
   if os.path.exists("robots.txt"):
    r=read("robots.txt")
    if "sitemap.xml" not in r.lower(): save("robots.txt",r.rstrip()+"\nSitemap: https://holyquraan.live/sitemap.xml\n")
   else:
    save("robots.txt","User-agent: *\nAllow: /\nSitemap: https://holyquraan.live/sitemap.xml\n")
if __name__=="__main__": main()
