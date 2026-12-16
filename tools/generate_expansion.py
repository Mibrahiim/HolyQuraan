#!/usr/bin/env python3
"""Generate the HolyQuraan expansion: surahs, duas, tools, stories,
99 Names, khatmah, hijri calendar, Western-Muslim question guides,
and FR/DE/ES core pages. Idempotent; safe to re-run."""
import html, json, os, re, sys, urllib.request
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://holyquraan.live"
TODAY = date.today().isoformat()
DISCLAIMER = ("Educational information only, not a fatwa. Schools of thought and "
  "local circumstances differ; for a personal ruling, ask a qualified local scholar "
  "who knows your situation. Verify quotations in the cited sources.")

CSS = """
:root{--bg:#07130f;--card:#0e241b;--ink:#f3efe4;--mut:#c9c2ab;--gold:#d4af37;--line:#26503d}
*{box-sizing:border-box}body{margin:0;font-family:Georgia,'Times New Roman',serif;background:var(--bg);color:var(--ink);line-height:1.65}
a{color:var(--gold)}header.site{position:sticky;top:0;background:rgba(7,19,15,.96);border-bottom:1px solid var(--line);z-index:9}
nav.site{max-width:1080px;margin:auto;display:flex;flex-wrap:wrap;gap:.4rem 1rem;padding:.7rem 1rem;align-items:center}
nav.site b{margin-right:auto;font-size:1.15rem}nav.site a{text-decoration:none;font-size:.95rem}
main{max-width:920px;margin:auto;padding:1.2rem 1rem 3rem}h1{line-height:1.2;color:#fff}h2{color:var(--gold);margin-top:2rem}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:1rem 1.2rem;margin:1rem 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:1rem}.grid .card{margin:0}
.ar{font-size:1.9rem;line-height:2.1;text-align:right;direction:rtl;font-family:'Amiri','Traditional Arabic',serif}
.mut{color:var(--mut)}.btn{display:inline-block;background:var(--gold);color:#201a05!important;padding:.55rem 1.1rem;border-radius:999px;text-decoration:none;font-weight:bold;border:0;cursor:pointer;font-size:1rem}
input,select{font-size:1rem;padding:.5rem;border-radius:8px;border:1px solid var(--line);background:#0a1d15;color:var(--ink)}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid var(--line);padding:.4rem;text-align:left}
.verse{border-bottom:1px solid var(--line);padding:.8rem 0}.vnum{color:var(--gold);font-weight:bold}
details{margin:1rem 0}summary{cursor:pointer;color:var(--gold);font-weight:bold}footer{border-top:1px solid var(--line);padding:1.5rem 1rem;text-align:center;color:var(--mut)}
.big{font-size:4.5rem;text-align:center;color:#fff}.center{text-align:center}.compass{width:240px;height:240px;border:3px solid var(--gold);border-radius:50%;margin:1rem auto;position:relative}
.needle{position:absolute;left:50%;top:8%;width:4px;height:42%;background:var(--gold);transform-origin:50% 100%}
@media print{header.site,footer,.noprint{display:none}body{background:#fff;color:#000}}
"""

NAV = [("/", "Home"), ("/surahs.html", "Surahs"), ("/duas.html", "Duas"),
 ("/tasbih.html", "Tasbih"), ("/qibla.html", "Qibla"),
 ("/names-of-allah.html", "99 Names"), ("/prophet-stories.html", "Prophet Stories"),
 ("/khatmah.html", "Khatmah"), ("/hijri-calendar.html", "Hijri Calendar"),
 ("/questions.html", "Questions"), ("/fr/", "FR"), ("/de/", "DE"), ("/es/", "ES")]

def esc(s):
    return html.escape(str(s), quote=True)

def page(path, title, desc, body, lang="en", faq=None):
    nav = "".join('<a href="%s">%s</a>' % (u, t) for u, t in NAV)
    schema = {"@context": "https://schema.org", "@type": "Article",
      "headline": title, "description": desc, "inLanguage": lang,
      "mainEntityOfPage": BASE + path,
      "publisher": {"@type": "Organization", "name": "HolyQuraan", "url": BASE}}
    faq_ld = ""
    if faq:
        faq_ld = ('<script type="application/ld+json">' + json.dumps(
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
           {"@type": "Question", "name": q, "acceptedAnswer":
            {"@type": "Answer", "text": a}} for q, a in faq]}) + "</script>")
    return ("<!DOCTYPE html>\n<html lang=\"" + lang + "\"><head><meta charset=\"utf-8\">"
      '<meta name="viewport" content="width=device-width,initial-scale=1">'
      "<title>" + esc(title) + " | HolyQuraan</title>"
      '<meta name="description" content="' + esc(desc) + '">'
      '<link rel="canonical" href="' + BASE + path + '">'
      '<meta property="og:type" content="article"><meta property="og:title" content="' + esc(title) + '">'
      '<meta property="og:description" content="' + esc(desc) + '">'
      '<meta property="og:url" content="' + BASE + path + '">'
      '<meta name="twitter:card" content="summary">'
      '<link rel="alternate" hreflang="en" href="' + BASE + path + '">'
      '<script type="application/ld+json">' + json.dumps(schema) + "</script>" + faq_ld +
      "<style>" + CSS + "</style></head><body>"
      '<header class="site"><nav class="site" aria-label="Main"><b><a href="/">HolyQuraan</a></b>'
      + nav + "</nav></header><main>" + body + "</main>"
      "<footer><p>HolyQuraan.live - Qur'an, duas and Islamic learning.</p><p>"
      + DISCLAIMER + "</p></footer></body></html>\n")

def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return "/" + rel.replace(os.sep, "/")

def fetch_json(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "HolyQuraan-generator"})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("fetch failed", url, e)
        return None

# num, slug, name, arabic, meaning, verses, revelation, summary, themes, key verses
SURAHS = [
(3,"al-imran","Al-Imran","آل عمران","The Family of Imran",200,"Madinan","Opens with the oneness of Allah and the story of Maryam and Isa, then addresses the community after Uhud: steadfastness, consultation, and trust in Allah through trial.","Tawhid; Maryam and Isa; patience after Uhud; unity","3:8, 3:26-27, 3:139, 3:185, 3:200"),
(4,"an-nisa","An-Nisa","النساء","The Women",176,"Madinan","Detailed guidance on family, inheritance, marriage, orphans and justice, protecting the vulnerable and insisting that rights be honoured with taqwa.","Women and family rights; inheritance; justice; hypocrisy","4:1, 4:36, 4:58, 4:135"),
(5,"al-maidah","Al-Ma'idah","المائدة","The Table Spread",120,"Madinan","Covenants, lawful food, justice even toward opponents, and the table requested by the disciples of Isa; a surah of fulfilling obligations.","Covenants; lawful and unlawful; justice; the disciples","5:3, 5:8, 5:48, 5:90"),
(6,"al-anam","Al-An'am","الأنعام","The Cattle",165,"Makki","A powerful Makki call to tawhid through signs in creation, refuting idolatry and superstition about livestock, and affirming Allah as Creator and Provider.","Tawhid; signs in nature; prophethood; accountability","6:38, 6:59, 6:162-163"),
(7,"al-araf","Al-A'raf","الأعراف","The Heights",206,"Makki","Stories of Adam, Nuh, Hud, Salih, Lut, Shuayb and Musa, showing a repeated pattern: messengers warn, arrogance refuses, and Allah saves the believers.","Prophet stories; arrogance; the Heights; Musa and Pharaoh","7:23, 7:56, 7:180, 7:204"),
(8,"al-anfal","Al-Anfal","الأنفال","The Spoils of War",75,"Madinan","Revealed around Badr: trust in Allah, unity, obedience, and the ethics of conflict and prisoners, with victory attributed to Allah alone.","Badr; unity; trust; ethics of war","8:2, 8:46, 8:63"),
(9,"at-tawbah","At-Tawbah","التوبة","The Repentance",129,"Madinan","The only surah without bismillah at its start; it exposes hypocrisy, honours sincere repentance, and closes with the Prophet's compassion for the believers.","Repentance; hypocrisy; charity; sincerity","9:40, 9:51, 9:119, 9:128-129"),
(10,"yunus","Yunus","يونس","Jonah",109,"Makki","Named for Yunus, whose people believed and were spared; it stresses that Allah's mercy and the Qur'an as healing reach those who turn back.","Mercy; Yunus; the Qur'an as healing; patience","10:57, 10:62, 10:107"),
(11,"hud","Hud","هود","Hud",123,"Makki","Stories of earlier prophets and the command to remain steadfast as ordered; a surah the Prophet said had aged him because of its weight.","Steadfastness; prophet stories; justice; prayer","11:6, 11:88, 11:112, 11:114"),
(12,"yusuf","Yusuf","يوسف","Joseph",111,"Makki","The best of stories told in one continuous narrative: dreams, betrayal, prison, patience and forgiveness, ending in reunion and gratitude.","Patience; dreams; forgiveness; family","12:4, 12:18, 12:86, 12:92, 12:101"),
(13,"ar-rad","Ar-Ra'd","الرعد","The Thunder",43,"Madinan","Thunder glorifies Allah; hearts find rest in His remembrance, and the surah contrasts truth that remains with falsehood that vanishes like foam.","Remembrance; signs; truth and falsehood","13:11, 13:28, 13:39"),
(14,"ibrahim","Ibrahim","إبراهيم","Abraham",52,"Makki","Ibrahim's prayers for Makkah and his descendants frame a surah on gratitude: if you are grateful, Allah will increase you.","Ibrahim's dua; gratitude; Makkah; light and darkness","14:7, 14:35-41, 14:48"),
(15,"al-hijr","Al-Hijr","الحجر","The Rocky Tract",99,"Makki","Allah promises to guard the Reminder Himself; stories of Lut and the people of the rocky tract warn against mockery and heedlessness.","Preservation of the Qur'an; Lut; worship until certainty","15:9, 15:49-50, 15:99"),
(16,"an-nahl","An-Nahl","النحل","The Bee",128,"Makki","Blessings counted from rain to honey from the bee; it commands justice, excellence and giving to kin, and forbids indecency and wrongdoing.","Blessings; the bee; justice and ihsan; gratitude","16:18, 16:68-69, 16:90, 16:125"),
(17,"al-isra","Al-Isra","الإسراء","The Night Journey",111,"Makki","Begins with the Night Journey to Al-Aqsa, then gives a moral code: worship Allah alone, honour parents, keep trusts, and walk humbly.","Isra and Mi'raj; parents; ethics; the Qur'an as cure","17:1, 17:23-24, 17:78-79, 17:82"),
(19,"maryam","Maryam","مريم","Mary",98,"Makki","The births of Yahya and Isa, Maryam's devotion and trial, and Ibrahim's gentle call to his father; mercy runs through every scene.","Maryam; Isa; Zakariya and Yahya; mercy","19:4, 19:30-33, 19:96"),
(20,"ta-ha","Ta-Ha","طه","Ta-Ha",135,"Makki","Musa at the burning bush, the confrontation with Pharaoh, and the golden calf; it reassures the Prophet that the Qur'an was not sent to cause distress.","Musa; Pharaoh; prayer; the Qur'an as reminder","20:14, 20:25-28, 20:114, 20:132"),
(21,"al-anbiya","Al-Anbiya","الأنبياء","The Prophets",112,"Makki","A procession of prophets - Ibrahim, Lut, Ayyub, Yunus, Zakariya and Maryam - each turning to Allah in need and being answered.","Prophets' duas; accountability; mercy to the worlds","21:35, 21:83, 21:87, 21:107"),
(22,"al-hajj","Al-Hajj","الحج","The Pilgrimage",78,"Madinan","The rites of Hajj, the sanctity of the Sacred House, and a call to humility before the earthquake of the Hour.","Hajj rites; humility; sacrifice; striving","22:1-2, 22:27, 22:37, 22:77-78"),
(23,"al-muminun","Al-Mu'minun","المؤمنون","The Believers",118,"Makki","Opens with the qualities of successful believers - humble prayer, guarding trusts, avoiding vain talk - and contrasts them with heedlessness.","Traits of believers; creation; resurrection","23:1-11, 23:14, 23:115-118"),
]
EXISTING_SURAHS = [(1,"al-fatiha","Al-Fatiha"),(2,"al-baqarah","Al-Baqarah"),
(18,"al-kahf","Al-Kahf"),(36,"ya-sin","Ya-Sin"),(55,"ar-rahman","Ar-Rahman"),
(56,"al-waqiah","Al-Waqiah"),(67,"al-mulk","Al-Mulk"),(112,"al-ikhlas","Al-Ikhlas"),
(113,"al-falaq","Al-Falaq"),(114,"an-nas","An-Nas")]

# slug, need, arabic, transliteration, translation, source, guidance
DUAS = [
("anxiety","Anxiety and distress","لَا إِلَٰهَ إِلَّا أَنْتَ سُبْحَانَكَ إِنِّي كُنْتُ مِنَ الظَّالِمِينَ","La ilaha illa anta, subhanaka, inni kuntu minaz-zalimin","There is no god but You; glory be to You. Indeed, I have been among the wrongdoers.","Qur'an 21:87, the dua of Yunus in the darkness; the Prophet said no Muslim calls with it for a need except Allah answers (al-Tirmidhi).","Breathe slowly, repeat with presence of heart, name the worry honestly to Allah, then take one small practical step. If anxiety is persistent or affects daily life, also seek professional and medical support; dua and means go together."),
("debt","Debt and financial pressure","اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْهَمِّ وَالْحَزَنِ، وَالْعَجْزِ وَالْكَسَلِ، وَالْبُخْلِ وَالْجُبْنِ، وَضَلَعِ الدَّيْنِ وَغَلَبَةِ الرِّجَالِ","Allahumma inni a'udhu bika minal-hammi wal-hazan, wal-'ajzi wal-kasal, wal-bukhli wal-jubn, wa dala'id-dayni wa ghalabatir-rijal","O Allah, I seek refuge in You from anxiety and sorrow, incapacity and laziness, miserliness and cowardice, the burden of debt and being overpowered by men.","Sahih al-Bukhari, Book of Supplications.","Say it morning and evening. Pair it with a written repayment plan, honest communication with creditors, and avoiding new interest-based borrowing where possible."),
("healing","Illness and healing","اللَّهُمَّ رَبَّ النَّاسِ أَذْهِبِ الْبَأْسَ اشْفِ أَنْتَ الشَّافِي لَا شِفَاءَ إِلَّا شِفَاؤُكَ شِفَاءً لَا يُغَادِرُ سَقَمًا","Allahumma Rabban-nas, adhhib il-ba's, ishfi anta ash-Shafi, la shifa'a illa shifa'uk, shifa'an la yughadiru saqama","O Allah, Lord of mankind, remove the harm and heal, You are the Healer; there is no healing but Yours, a healing that leaves no illness.","Sahih al-Bukhari and Sahih Muslim.","Recite for yourself or place a hand gently where it hurts. Continue medical treatment; seeking treatment is part of the Sunnah."),
("forgiveness","Forgiveness and repentance","رَبَّنَا ظَلَمْنَا أَنْفُسَنَا وَإِنْ لَمْ تَغْفِرْ لَنَا وَتَرْحَمْنَا لَنَكُونَنَّ مِنَ الْخَاسِرِينَ","Rabbana zalamna anfusana, wa in lam taghfir lana wa tarhamna lanakunanna minal-khasirin","Our Lord, we have wronged ourselves; if You do not forgive us and have mercy on us, we will surely be among the losers.","Qur'an 7:23, the dua of Adam and Hawwa.","Repentance includes stopping the sin, regret, resolve not to return, and restoring others' rights where they were taken. Add abundant istighfar: Astaghfirullah."),
("rizq","Provision (rizq) and work","اللَّهُمَّ اكْفِنِي بِحَلَالِكَ عَنْ حَرَامِكَ وَأَغْنِنِي بِفَضْلِكَ عَمَّنْ سِوَاكَ","Allahumma-kfini bihalalika 'an haramik, wa aghnini bifadlika 'amman siwak","O Allah, suffice me with what You made lawful over what You made unlawful, and enrich me by Your bounty over all besides You.","Jami' at-Tirmidhi.","Ask at Fajr and in sujud. Combine with halal effort, skill-building, charity, and gratitude; the Qur'an links taqwa with provision from unexpected places (65:2-3)."),
("exams","Exams, study and focus","رَبِّ اشْرَحْ لِي صَدْرِي وَيَسِّرْ لِي أَمْرِي وَاحْلُلْ عُقْدَةً مِنْ لِسَانِي يَفْقَهُوا قَوْلِي","Rabbi-shrah li sadri, wa yassir li amri, wahlul 'uqdatan min lisani, yafqahu qawli","My Lord, expand my chest, ease my task, and untie the knot from my tongue so they understand my speech.","Qur'an 20:25-28, the dua of Musa. Also: Rabbi zidni 'ilma, My Lord, increase me in knowledge (20:114).","Before studying, pray two rak'ahs if able, set a phone-free timer, and begin with bismillah. Sleep and revision are part of the means."),
("marriage","Marriage and a righteous spouse","رَبَّنَا هَبْ لَنَا مِنْ أَزْوَاجِنَا وَذُرِّيَّاتِنَا قُرَّةَ أَعْيُنٍ وَاجْعَلْنَا لِلْمُتَّقِينَ إِمَامًا","Rabbana hab lana min azwajina wa dhurriyyatina qurrata a'yun, waj'alna lil-muttaqina imama","Our Lord, grant us from our spouses and offspring comfort to our eyes, and make us leaders for the righteous.","Qur'an 25:74.","Make dua in the last third of the night, work on your own character and deen, and involve trusted family or community in a dignified search."),
("parents","Parents, living and deceased","رَبِّ ارْحَمْهُمَا كَمَا رَبَّيَانِي صَغِيرًا","Rabbir-hamhuma kama rabbayani saghira","My Lord, have mercy on them as they raised me when I was small.","Qur'an 17:24.","Say it daily, call or visit, give charity on their behalf, and keep ties with their relatives and friends after their passing."),
("travel","Travel and journeys","سُبْحَانَ الَّذِي سَخَّرَ لَنَا هَٰذَا وَمَا كُنَّا لَهُ مُقْرِنِينَ وَإِنَّا إِلَىٰ رَبِّنَا لَمُنْقَلِبُونَ","Subhanalladhi sakhkhara lana hadha wa ma kunna lahu muqrinin, wa inna ila Rabbina lamunqalibun","Glory to Him who subjected this to us, for we could not have controlled it; and to our Lord we will return.","Qur'an 43:13-14; travel duas also in Sahih Muslim.","Say it when boarding, keep prayer times in mind across time zones, and remember the traveller's dua is among those answered."),
("protection","Protection from harm","بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ وَهُوَ السَّمِيعُ الْعَلِيمُ","Bismillahilladhi la yadurru ma'a-smihi shay'un fil-ardi wa la fis-sama', wa huwas-Sami'ul-'Alim","In the name of Allah, with whose name nothing on earth or in heaven can cause harm; He is the All-Hearing, All-Knowing.","Sunan Abi Dawud and at-Tirmidhi; said three times morning and evening.","Pair with Ayat al-Kursi (2:255) and the three Quls (112-114) morning and evening, and take ordinary safety precautions."),
]

# slug, prophet, arabic, summary, lessons, refs
STORIES = [
("adam","Adam","آدم","Created by Allah and taught the names, Adam was honoured by the angels' prostration, tested in the Garden, and - unlike Iblis, who blamed others - turned back with the words of repentance in 7:23. Humanity's story begins with both dignity and the door of tawbah.","Own your mistakes; repentance is strength. Knowledge is an honour to carry with humility. Arrogance, Iblis's sin, destroys.","2:30-39, 7:11-25, 20:115-123"),
("nuh","Nuh (Noah)","نوح","For centuries Nuh called his people with patience, in public and in private, by night and by day (71:5-9). Mocked while building the ark far from water, he trusted Allah's promise; the flood came, and even his own son's refusal shows that guidance is Allah's gift, not inherited.","Patience over a lifetime. Call with gentleness and persistence. Faith is personal, not merely familial.","11:25-48, 71:1-28, 54:9-15"),
("ibrahim","Ibrahim (Abraham)","إبراهيم","The father of prophets questioned idols as a youth, stood alone against his people's worship, left Hajar and Ismail in a barren valley trusting Allah, and raised the foundations of the Kaaba with Ismail, praying for a Muslim nation from his descendants.","Think and seek truth. Trust Allah in barren places; Zamzam still flows. Build, and pray for generations after you.","2:124-141, 6:74-83, 14:35-41, 37:99-113"),
("yusuf","Yusuf (Joseph)","يوسف","A dream, a well, slavery, a false accusation and prison - then authority in Egypt and a family reunited. Yusuf refused sin when no one would know, interpreted dreams in prison, forgave his brothers with 'no blame upon you today' (12:92).","Patience is beautiful (12:18). Integrity in private. Forgiveness when you finally hold power.","12:1-111"),
("musa","Musa (Moses)","موسى","Raised in Pharaoh's palace, Musa fled after a fatal mistake, was called at the burning bush, and returned with Harun to face a tyrant with gentle speech. The sea parted, the Torah was given, and his people were tested by the golden calf.","Speak gently even to Pharaoh (20:44). Allah can raise deliverance inside the oppressor's house. Leadership needs patience with people.","20:9-98, 26:10-68, 28:3-46"),
("ayyub","Ayyub (Job)","أيوب","Ayyub lost health, wealth and family yet called on Allah with perfect manners: 'Adversity has touched me, and You are the Most Merciful of the merciful' (21:83). Allah restored him and praised him: 'We found him patient, an excellent servant' (38:44).","Complain to Allah, not about Him. Patience with dignity. Relief comes, often doubled.","21:83-84, 38:41-44"),
("yunus","Yunus (Jonah)","يونس","Yunus left his people in anger, boarded a ship, and was swallowed by a great fish. In layered darkness he called: 'There is no god but You; glory be to You; I was among the wrongdoers' (21:87). Allah rescued him, and his people believed.","Do not abandon your post in anger. The dua of Yunus is a key in darkness. It is never too late to turn back.","10:98, 21:87-88, 37:139-148, 68:48-50"),
("isa","Isa (Jesus) and Maryam","عيسى ومريم","Maryam withdrew in devotion; the angel announced a son, Isa, who spoke in the cradle: 'I am the servant of Allah' (19:30). Isa healed and raised the dead by Allah's permission, called to worship Allah alone, and is honoured in Islam as Messiah and messenger, born miraculously without a father.","Maryam's trust under accusation. Miracles point to Allah, not to the messenger's divinity. Honour Isa as the Qur'an does.","3:35-59, 5:110-118, 19:16-40"),
("muhammad","Muhammad, the final Messenger","محمد ﷺ","Orphaned, known as al-Amin (the Trustworthy), Muhammad received revelation at forty in cave Hira, endured thirteen years of persecution in Makkah, migrated to Madinah, built a community of worship and justice, and forgave his enemies at the conquest of Makkah. Allah calls him 'a mercy to the worlds' (21:107) and 'an excellent example' (33:21).","Mercy as a way of life. Trustworthiness before authority. Forgiveness in victory. Follow his Sunnah with love and knowledge.","21:107, 33:21, 68:4, 93:1-11, 94:1-8"),
]

# slug, question, short answer, detail, sources
QUESTIONS = [
("praying-at-work","How do I pray at work or school in the West?","Plan around breaks, ask politely, and use small clean spaces; many employers and schools accommodate short prayer breaks.","Dhuhr and Asr are the usual pressure points. Options Muslims commonly use: praying during lunch or scheduled breaks, combining Dhuhr and Asr within their times where their school of thought allows in need, asking HR for a quiet room (many workplaces already have prayer/meditation rooms), and praying in a parked car or empty office. Laws differ: in the US, Title VII generally requires reasonable religious accommodation; in the EU/UK equality law often protects manifestation of religion, balanced against employer needs. Keep requests brief, professional and in writing, offer to make up minutes, and be visibly reliable so goodwill grows. If a prayer time will genuinely be missed, scholars differ on details; ask a local scholar rather than skipping silently.","Qur'an 4:103 (prayer at fixed times), 2:238; US EEOC religious accommodation guidance; UK Equality Act 2010 guidance."),
("fasting-at-work","Fasting Ramadan at work, school or exams - what helps?","Tell people early, adjust workload where possible, nap briefly, and remember the Qur'an exempts the ill and travellers, who make up days later.","Practical steps: inform managers/teachers before Ramadan, request earlier shifts or exam considerations where policies allow, eat a protein-rich suhur, hydrate well at night, and use lunch breaks to rest or pray. Athletes and manual workers sometimes discuss fidya or making up days with scholars when fasting causes real harm; the Qur'an itself builds in concessions (2:184-185) and Allah intends ease. Do not endanger health or safety-critical work; seek medical and scholarly advice for your case.","Qur'an 2:183-185; Sahih Muslim on concessions in travel and illness."),
("halal-food","Finding halal food and eating out with non-Muslim friends","Look for certified halal options, default to vegetarian/seafood when unsure, and be relaxed and grateful with hosts.","Most Western cities have halal butchers and restaurants; certification bodies vary, so learn the logos your community trusts. When eating out, many Muslims choose vegetarian or fish dishes, ask about alcohol in sauces and cross-contact, and avoid pork and alcohol. Scholars differ on meat slaughtered by People of the Book (Qur'an 5:5) and on machine slaughter and stunning; follow a position you can defend with knowledge, and do not impose it at the table. With hosts, communicate needs early and kindly, bring a dish to share, and thank them warmly.","Qur'an 2:168, 5:3-5, 6:118-121; local halal certification bodies."),
("interest-mortgage","Interest, mortgages and student loans in the West","Riba is prohibited in the Qur'an; Muslims in the West weigh renting, Islamic finance products, and differing scholarly views on necessity.","The Qur'an forbids riba (2:275-279) and the majority of scholars include conventional mortgage and loan interest. Realistic paths people take: renting while saving, halal home-finance providers (murabaha/ijara/diminishing musharaka) where available, family or community loans, and in some countries government student-loan systems that some scholars treat differently from commercial interest. A minority scholarly view has permitted mortgages under genuine necessity in non-Muslim lands; the majority reject this. This is a major life decision: compare total costs, read contracts, and consult both a qualified scholar and an independent financial adviser.","Qur'an 2:275-279, 3:130; Fiqh Council and European Council for Fatwa discussions on mortgages (differing views)."),
("hijab-at-work","Hijab at work, interviews and ID photos","In most Western countries hijab is legally protected; present confidently, know your rights, and choose styles that meet safety rules.","Anti-discrimination law in the US, UK, Canada and much of the EU generally protects religious dress, with narrow exceptions for genuine safety (e.g. machinery, sterile environments) where alternatives like fitted sports hijabs or snoods are used. France restricts conspicuous religious symbols in public schools and for some public servants, which remains contested. For interviews, dress professionally and let competence lead. For passports and IDs, most countries allow head coverings worn for religious reasons with the face visible. If challenged, stay calm, document, and seek advice from equality bodies or Muslim advocacy organisations.","Qur'an 24:31, 33:59; UK Equality Act, US Title VII, EU equality directives; national ID photo rules."),
("handshakes-gender","Handshakes and gender interaction at work","Muslims differ; a warm verbal greeting with a hand on the heart is widely understood, and respectful professionalism matters most.","Many Muslims avoid physical contact with the opposite sex based on hadith, while others shake hands in professional settings, especially where refusal causes real harm or misunderstanding. Practical approach: smile, place your hand over your heart, say 'I do not shake hands for religious reasons, but it is great to meet you' - most people accept this gracefully. In meetings, keep interaction professional, avoid seclusion (khalwa), and use open doors or group settings where possible. Know your own position before the moment arrives so you act with confidence, not awkwardness.","Hadith on touching (al-Tabarani, graded hasan by some); Qur'an 24:30-31 on lowering the gaze and modesty."),
("christmas-holidays","Christmas, office parties and colleagues' holidays","You can be kind and present without celebrating theologically; congratulating colleagues is a matter of scholarly difference, manners are not.","Muslims navigate December differently: some avoid greetings and parties entirely, others send cards, attend meals (skipping alcohol and pork), or exchange gifts, citing kindness to neighbours. The Qur'an permits kindness and justice to those who do not fight you (60:8) and the Prophet accepted gifts and visited sick non-Muslims. If alcohol-centred events trouble you, attend briefly, hold a soft drink, or decline warmly and suggest coffee instead. Reciprocate at Eid: sharing sweets and explaining Ramadan builds more bridges than any argument.","Qur'an 60:8-9, 5:2; scholarly discussions on congratulating non-Muslim festivals (differing views)."),
("dating-marriage","Dating, meeting a spouse and marriage in the West","Islam channels attraction into marriage; families and communities now use introductions, events and apps with boundaries.","The Qur'an describes spouses as garments for one another and marriage as tranquillity, love and mercy (30:21). Common Western paths: family introductions, mosque and community events, trusted matchmakers, and Muslim marriage apps. Boundaries people keep: involving a wali or family early, meeting in public or with a mahram present, clear questions about deen, children, money and where to live, and istikhara before deciding. Civil registration matters legally - ensure the nikah and civil marriage protect both parties' rights, and write the mahr and conditions clearly.","Qur'an 30:21, 4:19, 2:187; hadith on choosing for religion and character (al-Bukhari, Muslim)."),
("music-media","Music, films and social media","Scholars have differed for centuries; many Muslims set personal limits around lyrics, content and time rather than a single rule.","Classical scholars ranged from prohibition of instruments to permissiveness with conditions; the Qur'an does not name music directly, and hadith are interpreted differently. In practice Western Muslims often: avoid explicit or degrading lyrics, keep Qur'an and dhikr in their daily diet, guard prayer times from screens, and curate feeds that do not normalise what they avoid. Whatever position you take, the agreed ground is that content promoting sin, and time that eats worship, family and sleep, should be cut. Choose a view with evidence, respect others, and revisit habits honestly.","Qur'an 31:6 (interpreted differently), 17:36; classical discussions by Ibn Hazm, al-Ghazali and others."),
("dogs-pets","Dogs and pets in a Western home or neighbourhood","Dogs are common in the West; scholars differ on keeping them indoors, but kindness to animals is agreed and washing rules are known.","Hadith mention angels not entering a house with a dog and washing a vessel licked by a dog seven times, once with earth (Muslim); the Maliki school is more lenient on dog saliva. Many Western Muslims keep dogs for security, work or companionship with a designated area, pray in a clean space, and wash after contact. Whatever you decide, the Prophet taught mercy to animals - a woman was forgiven for giving water to a thirsty dog (al-Bukhari). Be a good neighbour: leash, clean up, and do not fear-monger about others' pets.","Sahih al-Bukhari and Muslim on dogs and kindness to animals; Qur'an 6:38."),
("eid-leave","Taking Eid off work or school","Ask early, explain briefly, swap shifts where you can, and use annual leave or religious-holiday policies.","Eid dates depend on moon sighting, so give a likely date range and confirm nearer the time. Many employers and schools now list Eid in diversity calendars; in the UK pupils may take authorised absence for religious observance, and US schools often excuse Eid. Offer to cover colleagues' holidays in return, finish urgent work beforehand, and invite coworkers to share Eid sweets afterwards. If refused, check policy and equality law, and escalate politely in writing.","Qur'an 2:185 (completing the fast and magnifying Allah); national education and employment guidance."),
("alcohol-events","Alcohol at work events and in food or medicine","Avoid drinking and buying alcohol; attendance where it is served, and traces in food or medicine, are areas of scholarly discussion.","The Qur'an calls intoxicants an abomination to avoid (5:90) and hadith curse those who produce, carry and serve wine. In Western workplaces: hold a soft drink, arrive for the meal and leave before heavy drinking, or host alcohol-free alternatives. Questions arise over vanilla extract, sauces cooked with wine, hand sanitiser and medicines containing alcohol; many contemporary scholars permit unavoidable traces and external use, while others avoid them. Never let politeness pressure you into drinking; a simple 'I do not drink' is respected more often than expected.","Qur'an 5:90-91, 2:219; hadith in at-Tirmidhi and Ibn Majah on wine."),
]

NAMES_FALLBACK = "Ar-Rahman|The Most Merciful;Ar-Rahim|The Most Compassionate;Al-Malik|The King;Al-Quddus|The Most Holy;As-Salam|The Source of Peace;Al-Mu'min|The Giver of Faith;Al-Muhaymin|The Guardian;Al-Aziz|The Almighty;Al-Jabbar|The Compeller;Al-Mutakabbir|The Supreme;Al-Khaliq|The Creator;Al-Bari|The Originator;Al-Musawwir|The Fashioner;Al-Ghaffar|The Great Forgiver;Al-Qahhar|The Subduer;Al-Wahhab|The Supreme Bestower;Ar-Razzaq|The Provider;Al-Fattah|The Opener;Al-Alim|The All-Knowing;Al-Qabid|The Withholder;Al-Basit|The Extender;Al-Khafid|The Abaser;Ar-Rafi|The Exalter;Al-Muizz|The Honourer;Al-Mudhill|The Humiliator;As-Sami|The All-Hearing;Al-Basir|The All-Seeing;Al-Hakam|The Impartial Judge;Al-Adl|The Utterly Just;Al-Latif|The Subtle and Kind;Al-Khabir|The All-Aware;Al-Halim|The Forbearing;Al-Azim|The Magnificent;Al-Ghafoor|The All-Forgiving;Ash-Shakoor|The Appreciative;Al-Ali|The Most High;Al-Kabir|The Most Great;Al-Hafiz|The Preserver;Al-Muqit|The Sustainer;Al-Hasib|The Reckoner;Al-Jalil|The Majestic;Al-Karim|The Most Generous;Ar-Raqib|The Watchful;Al-Mujib|The Responsive;Al-Wasi|The All-Encompassing;Al-Hakim|The All-Wise;Al-Wadud|The Most Loving;Al-Majid|The Glorious;Al-Baith|The Resurrector;Ash-Shahid|The Witness;Al-Haqq|The Absolute Truth;Al-Wakil|The Trustee;Al-Qawiyy|The All-Strong;Al-Matin|The Firm;Al-Waliyy|The Protecting Friend;Al-Hamid|The Praiseworthy;Al-Muhsi|The Appraiser;Al-Mubdi|The Originator;Al-Muid|The Restorer;Al-Muhyi|The Giver of Life;Al-Mumit|The Bringer of Death;Al-Hayy|The Ever-Living;Al-Qayyum|The Sustainer of All;Al-Wajid|The Perceiver;Al-Maajid|The Illustrious;Al-Wahid|The One;Al-Ahad|The Unique;As-Samad|The Eternal Refuge;Al-Qadir|The Capable;Al-Muqtadir|The All-Powerful;Al-Muqaddim|The Expediter;Al-Muakhkhir|The Delayer;Al-Awwal|The First;Al-Akhir|The Last;Az-Zahir|The Manifest;Al-Batin|The Hidden;Al-Wali|The Governor;Al-Mutaali|The Most Exalted;Al-Barr|The Source of Goodness;At-Tawwab|The Acceptor of Repentance;Al-Muntaqim|The Avenger;Al-Afuww|The Pardoner;Ar-Ra'uf|The Most Kind;Malik-ul-Mulk|Master of the Kingdom;Dhul-Jalali wal-Ikram|Lord of Majesty and Honour;Al-Muqsit|The Equitable;Al-Jami|The Gatherer;Al-Ghaniyy|The Self-Sufficient;Al-Mughni|The Enricher;Al-Mani|The Withholder;Ad-Darr|The Distresser;An-Nafi|The Benefactor;An-Nur|The Light;Al-Hadi|The Guide;Al-Badi|The Incomparable Originator;Al-Baqi|The Everlasting;Al-Warith|The Inheritor;Ar-Rashid|The Guide to the Right Path;As-Sabur|The Most Patient"
NAME_GROUPS = [
("Mercy, Love and Kindness","Names to call on when you need gentleness, closeness and hope.",[1,2,5,30,44,47,79,83]),
("Forgiveness, Patience and Repentance","For returning to Allah after sin, delay or despair.",[14,32,34,35,80,82,99]),
("Majesty, Sovereignty and Glory","Names that awaken awe: Allah alone is King, First and Last.",[3,4,10,33,36,37,41,48,65,66,67,72,73,78,84,85]),
("Power and Might","Nothing resists His will; every tyrant is small before Him.",[8,9,15,20,22,23,24,25,53,54,68,69]),
("Knowledge, Wisdom and Witness","He hears, sees and knows; nothing of your struggle is lost.",[7,19,26,27,31,43,46,50,57,70,71,75,76,77]),
("Creation, Life and Eternity","The One who began creation, gives life and remains forever.",[11,12,13,49,58,59,60,61,62,63,74,95,96,97]),
("Provision, Generosity and Care","For rizq, need and gratitude for every blessing.",[16,17,18,21,39,42,45,56,64,88,89,90,91,92]),
("Justice, Truth and Guidance","He judges fairly, guides to light and gathers all for reckoning.",[28,29,40,51,81,86,87,93,94,98]),
("Protection, Peace and Trust","For safety, anxiety and placing your affairs in His hands.",[6,38,52,55]),
]

def surah_text(num):
    data = fetch_json("https://api.alquran.cloud/v1/surah/%d/editions/quran-uthmani,en.asad" % num)
    if not data or "data" not in data:
        return ""
    eds = data["data"]
    if len(eds) < 2:
        return ""
    ar = eds[0].get("ayahs", []); en = eds[1].get("ayahs", [])
    out = []
    for i, a in enumerate(ar):
        t = en[i].get("text", "") if i < len(en) else ""
        out.append('<div class="verse"><span class="vnum">%d:%d</span><p class="ar" lang="ar">%s</p><p>%s</p></div>'
                   % (num, a.get("numberInSurah", i+1), esc(a.get("text", "")), esc(t)))
    return "".join(out)

def gen_surahs(urls):
    cards = []
    for num, slug, name in EXISTING_SURAHS:
        cards.append((num, name, "surah-%s.html" % slug))
    for (num, slug, name, arabic, meaning, verses, rev, summary, themes, keys) in SURAHS:
        faq = [("How many verses are in Surah %s?" % name,
                "Surah %s is chapter %d of the Qur'an and has %d verses. It is classified as %s." % (name, num, verses, rev)),
               ("What is Surah %s about?" % name, summary)]
        text = surah_text(num)
        text_block = ('<h2>Read Surah %s - Arabic and English</h2><p class="mut">Arabic: Uthmani text. English: Muhammad Asad translation, via AlQuran Cloud. Always verify against a printed mushaf.</p>%s' % (name, text)) if text else ('<p><a class="btn" href="https://quran.com/%d">Read Surah %s on Quran.com</a></p>' % (num, name))
        body = ("<h1>Surah %s (%s)</h1><p class=\"ar\" lang=\"ar\">%s</p>"
          "<p><b>Chapter %d - %s - %d verses - %s revelation</b></p>"
          "<div class=\"card\"><h2>Overview</h2><p>%s</p></div>"
          "<h2>Main themes</h2><p>%s.</p><h2>Key verses to reflect on</h2><p>%s</p>"
          "<h2>How to benefit from this surah</h2><p>Read a portion daily with translation, note one verse to act on, "
          "and listen to a recitation on our <a href=\"/\">live Qur'an stream</a>. Memorise the key verses above and revisit them in prayer.</p>"
          "%s<h2>Frequently asked questions</h2>"
          "<details><summary>%s</summary><p>%s</p></details><details><summary>%s</summary><p>%s</p></details>"
          "<h2>Sources</h2><p>Qur'an text and translation via AlQuran Cloud (quran-uthmani, en.asad). "
          "Chapter data cross-checked with Quran.com. <a href=\"https://quran.com/%d\">Quran.com chapter %d</a>.</p>"
          "<p><a href=\"/surahs.html\">All 30 surah guides</a> - <a href=\"/duas.html\">Duas for every need</a></p>"
          ) % (name, meaning, arabic, num, meaning, verses, rev, summary, themes, keys,
               text_block, faq[0][0], faq[0][1], faq[1][0], faq[1][1], num, num)
        urls.append(write("surah-%s.html" % slug, page("/surah-%s.html" % slug,
            "Surah %s - %s, %d verses" % (name, meaning, verses),
            "Read Surah %s (%s), chapter %d: Arabic text, English translation, themes and key verses %s." % (name, meaning, num, keys),
            body, faq=faq)))
        cards.append((num, name, "surah-%s.html" % slug))
    cards.sort()
    grid = "".join('<div class="card"><h3>%d. <a href="/%s">Surah %s</a></h3></div>' % (c[0], c[2], c[1]) for c in cards)
    body = ("<h1>Surahs of the Qur'an - 30 chapter guides</h1>"
      "<p>Read, listen and reflect: Arabic text, English translation, themes, key verses and context for thirty surahs, from Al-Fatiha to An-Nas.</p>"
      '<div class="grid">' + grid + "</div>"
      "<p class=\"mut\">More chapters are added over time. For the complete Qur'an, see <a href=\"https://quran.com\">Quran.com</a>.</p>")
    urls.append(write("surahs.html", page("/surahs.html", "Surahs - 30 Qur'an chapter guides",
        "Thirty surah guides with Arabic, English translation, themes and key verses.", body)))

def gen_duas(urls):
    cards = []
    for slug, need, arabic, translit, translation, source, guidance in DUAS:
        faq = [("What dua can I make for %s?" % need.lower(), translation + " (" + source + ")"),
               ("When should I say this dua?", guidance)]
        body = ("<h1>Dua for %s</h1><div class=\"card\"><p class=\"ar\" lang=\"ar\">%s</p>"
          "<p><i>%s</i></p><p><b>%s</b></p><p class=\"mut\">Source: %s</p></div>"
          "<h2>How to make this dua</h2><p>Begin with praise of Allah and blessings on the Prophet, face the qibla if able, "
          "raise your hands, and ask with certainty and humility, especially in sujud, between adhan and iqamah, and in the last third of the night.</p>"
          "<p>%s</p><h2>Frequently asked questions</h2>"
          "<details><summary>%s</summary><p>%s</p></details><details><summary>%s</summary><p>%s</p></details>"
          "<p class=\"mut\">%s</p><p><a href=\"/duas.html\">All duas by need</a> - <a href=\"/tasbih.html\">Tasbih counter</a></p>"
          ) % (need, arabic, translit, translation, source, guidance,
               faq[0][0], faq[0][1], faq[1][0], faq[1][1], DISCLAIMER)
        urls.append(write("dua-%s.html" % slug, page("/dua-%s.html" % slug,
            "Dua for %s - Arabic, transliteration, meaning" % need,
            "Authentic dua for %s with Arabic, transliteration, translation and source: %s" % (need.lower(), source),
            body, faq=faq)))
        cards.append('<div class="card"><h3><a href="/dua-%s.html">Dua for %s</a></h3><p class="mut">%s</p></div>' % (slug, need, source))
    body = ("<h1>Duas for every need</h1><p>Ten authentic supplications from the Qur'an and Sunnah - Arabic, "
      "transliteration, translation, source and practical guidance for each need.</p>"
      '<div class="grid">' + "".join(cards) + "</div><p class=\"mut\">" + DISCLAIMER + "</p>")
    urls.append(write("duas.html", page("/duas.html", "Duas for every need - 10 authentic supplications",
        "Duas for anxiety, debt, healing, forgiveness, rizq, exams, marriage, parents, travel and protection.", body)))

def gen_stories(urls):
    cards = []
    for slug, name, arabic, summary, lessons, refs in STORIES:
        body = ("<h1>Story of %s</h1><p class=\"ar\" lang=\"ar\">%s</p><div class=\"card\"><p>%s</p></div>"
          "<h2>Lessons for today</h2><p>%s</p><h2>Read it in the Qur'an</h2><p>%s</p>"
          "<p class=\"mut\">Summaries are educational retellings of the Qur'anic accounts; read the verses themselves for the full story. %s</p>"
          "<p><a href=\"/prophet-stories.html\">All prophet stories</a> - <a href=\"/surahs.html\">Surah guides</a></p>"
          ) % (name, arabic, summary, lessons, refs, DISCLAIMER)
        urls.append(write("prophet-%s.html" % slug, page("/prophet-%s.html" % slug,
            "Story of %s in the Qur'an" % name,
            "The Qur'anic story of %s: summary, lessons and verse references (%s)." % (name, refs), body)))
        cards.append('<div class="card"><h3><a href="/prophet-%s.html">%s</a></h3><p class="mut">Qur\'an %s</p></div>' % (slug, name, refs))
    body = ("<h1>Stories of the Prophets</h1><p>Allah tells the stories of the prophets to strengthen hearts "
      "(Qur'an 11:120). Read nine Qur'anic stories with lessons and exact verse references.</p>"
      '<div class="grid">' + "".join(cards) + "</div>")
    urls.append(write("prophet-stories.html", page("/prophet-stories.html", "Stories of the Prophets in the Qur'an",
        "Adam, Nuh, Ibrahim, Yusuf, Musa, Ayyub, Yunus, Isa and Muhammad: Qur'anic stories and lessons.", body)))

def gen_questions(urls):
    cards = []
    for slug, q, short, detail, sources in QUESTIONS:
        faq = [(q, short)]
        body = ("<h1>%s</h1><div class=\"card\"><p><b>Short answer:</b> %s</p></div>"
          "<h2>What to know</h2><p>%s</p><h2>Sources and further reading</h2><p>%s</p>"
          "<div class=\"card\"><b>Important:</b> %s</div>"
          "<p><a href=\"/questions.html\">All questions</a> - <a href=\"/duas.html\">Duas</a> - <a href=\"/surahs.html\">Surahs</a></p>"
          ) % (q, short, detail, sources, DISCLAIMER)
        urls.append(write("question-%s.html" % slug, page("/question-%s.html" % slug, q,
            short, body, faq=faq)))
        cards.append('<div class="card"><h3><a href="/question-%s.html">%s</a></h3><p class="mut">%s</p></div>' % (slug, q, short))
    body = ("<h1>Common questions for Muslims in the West</h1>"
      "<p>Practical, sourced, educational answers about prayer at work, halal food, hijab, finance, holidays and more. "
      "These pages explain the range of scholarly views; they are not fatwas.</p>"
      '<div class="grid">' + "".join(cards) + "</div><p class=\"mut\">" + DISCLAIMER + "</p>")
    urls.append(write("questions.html", page("/questions.html",
        "Muslim life in the West - common questions answered",
        "Educational, sourced answers on prayer at work, fasting, halal food, interest, hijab, holidays and more. Not fatwas.", body)))

TASBIH_JS = """<script>
var dhikrs=[['SubhanAllah','Glory be to Allah','سُبْحَانَ اللَّه'],['Alhamdulillah','All praise is for Allah','الْحَمْدُ لِلَّه'],['Allahu Akbar','Allah is the Greatest','اللَّهُ أَكْبَر'],['La ilaha illallah','There is no god but Allah','لَا إِلَٰهَ إِلَّا اللَّه'],['Astaghfirullah','I seek Allah\\'s forgiveness','أَسْتَغْفِرُ اللَّه'],['Allahumma salli ala Muhammad','O Allah, bless Muhammad','اللَّهُمَّ صَلِّ عَلَى مُحَمَّد']];
var count=+(localStorage.getItem('tasbihCount')||0),idx=+(localStorage.getItem('tasbihIdx')||0),target=+(localStorage.getItem('tasbihTarget')||33),rounds=+(localStorage.getItem('tasbihRounds')||0);
function render(){document.getElementById('count').textContent=count;document.getElementById('dname').textContent=dhikrs[idx][0];document.getElementById('dmean').textContent=dhikrs[idx][1];document.getElementById('dar').textContent=dhikrs[idx][2];document.getElementById('rounds').textContent=rounds;document.getElementById('target').value=target;}
function save(){localStorage.setItem('tasbihCount',count);localStorage.setItem('tasbihIdx',idx);localStorage.setItem('tasbihTarget',target);localStorage.setItem('tasbihRounds',rounds);}
function tap(){count++;if(count>=target){rounds++;count=0;idx=(idx+1)%dhikrs.length;if(navigator.vibrate)navigator.vibrate([80,40,80]);}else if(navigator.vibrate)navigator.vibrate(15);save();render();}
document.getElementById('tap').onclick=tap;
document.getElementById('reset').onclick=function(){count=0;rounds=0;save();render();};
document.getElementById('next').onclick=function(){idx=(idx+1)%dhikrs.length;count=0;save();render();};
document.getElementById('target').onchange=function(e){target=+e.target.value;save();render();};
document.addEventListener('keydown',function(e){if(e.code==='Space'&&e.target.tagName!=='SELECT'){e.preventDefault();tap();}});
render();
</script>"""

QIBLA_JS = """<script>
var KAABA=[21.4225,39.8262];
function bearing(lat,lon){var p=Math.PI/180,d=(KAABA[1]-lon)*p,y=Math.sin(d)*Math.cos(KAABA[0]*p),x=Math.cos(lat*p)*Math.sin(KAABA[0]*p)-Math.sin(lat*p)*Math.cos(KAABA[0]*p)*Math.cos(d);return (Math.atan2(y,x)*180/Math.PI+360)%360;}
function dist(lat,lon){var p=Math.PI/180,a=Math.sin((KAABA[0]-lat)*p/2)**2+Math.cos(lat*p)*Math.cos(KAABA[0]*p)*Math.sin((KAABA[1]-lon)*p/2)**2;return Math.round(12742*Math.asin(Math.sqrt(a)));}
var B=null;
function show(lat,lon,label){B=bearing(lat,lon);document.getElementById('out').innerHTML='<b>'+label+'</b><br>Qibla bearing: <b>'+B.toFixed(1)+'&deg;</b> from true north<br>Distance to the Kaaba: '+dist(lat,lon).toLocaleString()+' km';document.getElementById('needle').style.transform='rotate('+B+'deg)';}
document.getElementById('geo').onclick=function(){navigator.geolocation.getCurrentPosition(function(p){show(p.coords.latitude,p.coords.longitude,'Your location');},function(){document.getElementById('out').textContent='Location unavailable - enter coordinates or pick a city.';});};
document.getElementById('manual').onclick=function(){show(+document.getElementById('lat').value,+document.getElementById('lon').value,'Entered coordinates');};
document.getElementById('city').onchange=function(e){if(e.target.value){var c=e.target.value.split(',');show(+c[0],+c[1],e.target.options[e.target.selectedIndex].text);}};
document.getElementById('compass').onclick=function(){function listen(){window.addEventListener('deviceorientationabsolute',handler,true);window.addEventListener('deviceorientation',handler,true);}
function handler(e){var h=e.webkitCompassHeading!=null?e.webkitCompassHeading:(e.alpha!=null?360-e.alpha:null);if(h==null||B==null)return;document.getElementById('needle').style.transform='rotate('+((B-h+360)%360)+'deg)';document.getElementById('heading').textContent='Device heading: '+Math.round(h)+' deg - turn until the needle points up.';}
if(typeof DeviceOrientationEvent!=='undefined'&&DeviceOrientationEvent.requestPermission){DeviceOrientationEvent.requestPermission().then(function(r){if(r==='granted')listen();});}else listen();};
</script>"""

KHATMAH_JS = """<script>
function plan(){var days=+document.getElementById('days').value,start=new Date(document.getElementById('start').value||new Date());var pages=604,per=Math.ceil(pages/days);var rows='';for(var i=0;i<days;i++){var d=new Date(start.getTime()+i*864e5);var from=i*per+1,to=Math.min(pages,(i+1)*per);if(from>pages)break;var key='khatmah-'+d.toISOString().slice(0,10)+'-'+days;rows+='<tr><td>'+(i+1)+'</td><td>'+d.toLocaleDateString()+'</td><td>Pages '+from+'-'+to+'</td><td>Juz '+(Math.floor((from-1)/20)+1)+'</td><td><input type=checkbox data-k='+key+' '+(localStorage.getItem(key)?'checked':'')+'></td></tr>';}
document.getElementById('out').innerHTML='<p><b>'+per+' pages per day</b> (about '+(per/20).toFixed(1)+' juz) for '+days+' days. Standard 604-page mushaf.</p><table><tr><th>Day</th><th>Date</th><th>Reading</th><th>Juz</th><th>Done</th></tr>'+rows+'</table>';
document.querySelectorAll('input[type=checkbox]').forEach(function(c){c.onchange=function(){c.checked?localStorage.setItem(c.dataset.k,1):localStorage.removeItem(c.dataset.k);};});}
document.getElementById('start').value=new Date().toISOString().slice(0,10);
document.getElementById('go').onclick=plan;plan();
</script>"""

HIJRI_JS = """<script>
var fmt=new Intl.DateTimeFormat('en-u-ca-islamic-umalqura',{day:'numeric',month:'numeric',year:'numeric'});var MONTHS=['Muharram','Safar','Rabi al-Awwal','Rabi al-Thani','Jumada al-Ula','Jumada al-Akhirah','Rajab','Shaban','Ramadan','Shawwal','Dhul-Qadah','Dhul-Hijjah'];function fmtDate(d){var p={};fmt.formatToParts(d).forEach(function(x){p[x.type]=x.value;});return p.day+' '+MONTHS[+p.month-1]+' '+p.year+' AH';}
document.getElementById('today').textContent=fmtDate(new Date());
document.getElementById('conv').onclick=function(){var v=document.getElementById('d').value;if(v)document.getElementById('cout').textContent=fmtDate(new Date(v+'T12:00:00'));};
var now=new Date(),y=now.getFullYear(),m=now.getMonth(),first=new Date(y,m,1),last=new Date(y,m+1,0);
var rows='<table><tr><th>Gregorian</th><th>Hijri (Umm al-Qura)</th></tr>';
for(var d=1;d<=last.getDate();d++){var dt=new Date(y,m,d);rows+='<tr'+(d===now.getDate()?' style="color:#d4af37;font-weight:bold"':'')+'><td>'+dt.toLocaleDateString()+'</td><td>'+fmtDate(dt)+'</td></tr>';}
document.getElementById('month').innerHTML=rows+'</table>';
</script>"""

def gen_tools(urls):
    body = ("<h1>Tasbih Counter - digital dhikr counter</h1>"
      "<p class=\"center\">Tap the button, or press Space. Your count is saved on this device. "
      "After Fajr and Maghrib, the Sunnah dhikr is SubhanAllah, Alhamdulillah and Allahu Akbar, 33 times each (Sahih Muslim).</p>"
      "<div class=\"card center\"><p class=\"ar\" id=\"dar\" lang=\"ar\" style=\"text-align:center\"></p>"
      "<h2 id=\"dname\"></h2><p class=\"mut\" id=\"dmean\"></p><div class=\"big\" id=\"count\">0</div>"
      "<p>Completed rounds: <b id=\"rounds\">0</b></p>"
      "<button class=\"btn\" id=\"tap\" style=\"width:180px;height:180px;border-radius:50%;font-size:1.3rem\">Tap</button>"
      "<p><label>Target <select id=\"target\"><option>33</option><option>99</option><option>100</option><option>500</option><option>1000</option></select></label> "
      "<button class=\"btn\" id=\"next\">Next dhikr</button> <button class=\"btn\" id=\"reset\">Reset</button></p></div>" + TASBIH_JS)
    urls.append(write("tasbih.html", page("/tasbih.html", "Tasbih Counter - online dhikr counter",
        "Free digital tasbih counter for SubhanAllah, Alhamdulillah, Allahu Akbar and more, with targets, rounds and saved progress.", body)))
    cities = [("London",51.5074,-0.1278),("New York",40.7128,-74.006),("Toronto",43.6532,-79.3832),
      ("Paris",48.8566,2.3522),("Berlin",52.52,13.405),("Madrid",40.4168,-3.7038),("Kuwait City",29.3759,47.9774),
      ("Dubai",25.2048,55.2708),("Kuala Lumpur",3.139,101.6869),("Sydney",-33.8688,151.2093)]
    opts = "".join('<option value="%s,%s">%s</option>' % (a, b, n) for n, a, b in cities)
    body = ("<h1>Qibla Finder - direction to the Kaaba</h1>"
      "<p>Find the qibla from anywhere: use your location, pick a city, or enter coordinates. "
      "The bearing is measured clockwise from true north toward the Kaaba in Makkah (21.4225, 39.8262).</p>"
      "<div class=\"card center\"><button class=\"btn\" id=\"geo\">Use my location</button> "
      "<select id=\"city\"><option value=\"\">Pick a city</option>" + opts + "</select>"
      "<p><input id=\"lat\" placeholder=\"Latitude\" size=\"10\"> <input id=\"lon\" placeholder=\"Longitude\" size=\"10\"> "
      "<button class=\"btn\" id=\"manual\">Calculate</button></p>"
      "<div class=\"compass\"><div class=\"needle\" id=\"needle\"></div></div>"
      "<p id=\"out\">Choose a method above.</p><p class=\"mut\" id=\"heading\"></p>"
      "<button class=\"btn\" id=\"compass\">Enable live compass</button>"
      "<p class=\"mut\">Compass accuracy varies; calibrate by moving your phone in a figure eight, away from metal. "
      "Facing the qibla is a condition of prayer (Qur'an 2:144); small deviations are excused when you have made a sincere effort.</p></div>" + QIBLA_JS)
    urls.append(write("qibla.html", page("/qibla.html", "Qibla Finder - direction to Makkah",
        "Find the qibla direction and distance to the Kaaba from your location, with a live compass.", body)))
    body = ("<h1>Khatmah Planner - finish the Qur'an on a plan</h1>"
      "<p>Choose a pace and start date. Based on the standard 604-page mushaf (30 juz, about 20 pages per juz). "
      "Tick off each day; progress is saved on this device. Print your plan with your browser.</p>"
      "<div class=\"card\"><label>Plan <select id=\"days\"><option value=\"7\">7 days</option>"
      "<option value=\"30\" selected>30 days (1 juz/day)</option><option value=\"60\">60 days</option>"
      "<option value=\"90\">90 days</option><option value=\"180\">180 days</option><option value=\"365\">1 year</option></select></label> "
      "<label>Start <input type=\"date\" id=\"start\"></label> <button class=\"btn\" id=\"go\">Build my plan</button>"
      "<div id=\"out\"></div></div>"
      "<h2>Tips to finish</h2><p>Read after Fajr, split pages across the five prayers, listen while commuting, "
      "and never let a missed day become a missed week - catch up gradually. In Ramadan, a 30-day khatmah is one juz a day.</p>" + KHATMAH_JS)
    urls.append(write("khatmah.html", page("/khatmah.html", "Khatmah Planner - Qur'an reading plan",
        "Plan a khatmah in 7, 30, 60, 90 or 365 days with daily pages, juz and progress tracking.", body)))
    body = ("<h1>Hijri Calendar - today's Islamic date</h1>"
      "<div class=\"card center\"><p class=\"mut\">Today (Umm al-Qura calculation)</p><div class=\"big\" style=\"font-size:2.2rem\" id=\"today\">...</div></div>"
      "<h2>Convert a date</h2><p><input type=\"date\" id=\"d\"> <button class=\"btn\" id=\"conv\">Convert</button> <b id=\"cout\"></b></p>"
      "<h2>This month</h2><div id=\"month\"></div>"
      "<h2>Key dates in the Hijri year</h2><table>"
      "<tr><td>1 Muharram</td><td>Islamic New Year</td></tr><tr><td>10 Muharram</td><td>Ashura</td></tr>"
      "<tr><td>1 Ramadan</td><td>First day of fasting</td></tr><tr><td>27 Ramadan</td><td>Often associated with Laylat al-Qadr (seek it in the last ten nights)</td></tr>"
      "<tr><td>1 Shawwal</td><td>Eid al-Fitr</td></tr><tr><td>9 Dhul-Hijjah</td><td>Day of Arafah</td></tr>"
      "<tr><td>10 Dhul-Hijjah</td><td>Eid al-Adha</td></tr></table>"
      "<p class=\"mut\">Calculated dates can differ by a day from local moon sighting; follow your community for Ramadan and Eid.</p>" + HIJRI_JS)
    urls.append(write("hijri-calendar.html", page("/hijri-calendar.html", "Hijri Calendar - today's Islamic date",
        "Today's Hijri date, a Gregorian-to-Hijri converter, this month's calendar and key Islamic dates.", body)))

def gen_names(urls):
    names = {}
    data = fetch_json("https://api.aladhan.com/v1/asmaAlHusna")
    if data and isinstance(data.get("data"), list):
        for n in data["data"]:
            names[int(n["number"])] = (n.get("name", ""), n.get("transliteration", ""),
                                       (n.get("en") or {}).get("meaning", ""))
    if len(names) < 99:
        for i, part in enumerate(NAMES_FALLBACK.split(";"), 1):
            t, m = part.split("|")
            names.setdefault(i, ("", t, m))
    seen = []
    sections = []
    for gname, gdesc, nums in NAME_GROUPS:
        seen += nums
        cards = []
        for i in nums:
            arabic, translit, meaning = names.get(i, ("", "", ""))
            cards.append('<div class="card name-card" data-s="%s %s"><p class="mut">%d</p>'
              '<p class="ar" lang="ar" style="text-align:center">%s</p><h3 class="center">%s</h3>'
              '<p class="center">%s</p></div>' % (esc(translit.lower()), esc(meaning.lower()), i, esc(arabic), esc(translit), esc(meaning)))
        sections.append("<h2>%s</h2><p class=\"mut\">%s</p><div class=\"grid\">%s</div>" % (gname, gdesc, "".join(cards)))
    assert sorted(seen) == list(range(1, 100)), "name groups must cover 1-99 exactly: %s" % sorted(seen)
    body = ("<h1>The 99 Names of Allah (Asma ul-Husna), grouped by theme</h1>"
      "<p>Allah has ninety-nine names; whoever learns them by heart will enter Paradise (Sahih al-Bukhari). "
      "Below they are grouped by theme so you can call on Allah by the name that fits your need: "
      "'And to Allah belong the most beautiful names, so call upon Him by them' (Qur'an 7:180).</p>"
      "<p><input id=\"q\" placeholder=\"Search names or meanings...\" size=\"32\"></p>"
      + "".join(sections) +
      "<p class=\"mut\">Arabic, transliteration and meanings via the Aladhan Asma ul-Husna API, with a built-in fallback list. "
      "Grouping by theme is an educational aid, not a classical classification.</p>"
      "<script>document.getElementById('q').oninput=function(e){var v=e.target.value.toLowerCase();"
      "document.querySelectorAll('.name-card').forEach(function(c){c.style.display=c.dataset.s.indexOf(v)>-1?'':'none';});};" + "</script>")
    urls.append(write("names-of-allah.html", page("/names-of-allah.html",
        "99 Names of Allah grouped by theme - Asma ul-Husna",
        "All 99 Names of Allah with Arabic, transliteration and meaning, grouped by theme: mercy, forgiveness, power, provision, justice and more.", body)))

LOCALES = {
"fr": {"tasbih": ("Compteur de Tasbih", "Comptez SubhanAllah, Alhamdulillah et Allahu Akbar. Touchez le bouton ou appuyez sur Espace; votre compte est sauvegarde sur cet appareil. Apres Fajr et Maghrib, le dhikr de la Sunna est 33 fois chacun (Sahih Muslim)."),
"qibla": ("Direction de la Qibla", "Trouvez la direction de la Kaaba a La Mecque depuis votre position, une ville ou des coordonnees. L'angle est mesure depuis le nord vrai."),
"duas": ("Invocations (douas) pour chaque besoin", "Dix invocations authentiques du Coran et de la Sunna, en arabe avec translitteration et traduction anglaise, pour l'anxiete, la dette, la guerison, le pardon, la subsistance, les examens, le mariage, les parents, le voyage et la protection."),
"khatmah": ("Plan de Khatmah", "Terminez la lecture du Coran en 7, 30, 60 ou 90 jours, avec les pages et le juz a lire chaque jour."),
"hijri": ("Calendrier hegirien", "La date islamique d'aujourd'hui, un convertisseur et les grandes dates de l'annee hegirienne. Les dates calculees peuvent differer d'un jour selon l'observation de la lune."),
"questions": ("Questions des musulmans en Occident", "Reponses educatives et sourcees sur la priere au travail, la nourriture halal, le hijab, les finances et les fetes. Ce ne sont pas des fatwas; consultez un savant local qualifie."),
"names": ("Les 99 noms d'Allah", "Les 99 plus beaux noms d'Allah, groupes par theme: misericorde, pardon, puissance, subsistance et justice."),
"stories": ("Histoires des prophetes", "Adam, Nuh, Ibrahim, Yusuf, Musa, Ayyub, Yunus, Isa et Muhammad: recits coraniques et lecons."),
"surahs": ("Sourates du Coran", "Trente guides de sourates avec texte arabe, traduction, themes et versets cles.")},
"de": {"tasbih": ("Tasbih-Zahler", "Zahlen Sie SubhanAllah, Alhamdulillah und Allahu Akbar. Tippen Sie auf die Schaltflache oder drucken Sie die Leertaste; Ihr Stand wird auf diesem Gerat gespeichert."),
"qibla": ("Qibla-Richtung", "Finden Sie die Richtung zur Kaaba in Mekka von Ihrem Standort, einer Stadt oder Koordinaten. Der Winkel wird von wahrem Norden gemessen."),
"duas": ("Bittgebete (Duas) fur jeden Bedarf", "Zehn authentische Bittgebete aus Koran und Sunna, auf Arabisch mit Umschrift und englischer Ubersetzung: Angst, Schulden, Heilung, Vergebung, Versorgung, Prufungen, Ehe, Eltern, Reise und Schutz."),
"khatmah": ("Khatmah-Plan", "Lesen Sie den Koran in 7, 30, 60 oder 90 Tagen zu Ende, mit Seiten und Juz fur jeden Tag."),
"hijri": ("Islamischer Kalender (Hidschri)", "Das heutige islamische Datum, ein Umrechner und die wichtigsten Daten des Hidschri-Jahres. Berechnete Daten konnen je nach Mondsichtung um einen Tag abweichen."),
"questions": ("Fragen von Muslimen im Westen", "Bildende, belegte Antworten zu Gebet bei der Arbeit, Halal-Essen, Hidschab, Finanzen und Feiertagen. Keine Fatwas; fragen Sie einen qualifizierten ortlichen Gelehrten."),
"names": ("Die 99 Namen Allahs", "Die 99 schonsten Namen Allahs, nach Themen gruppiert: Barmherzigkeit, Vergebung, Macht, Versorgung und Gerechtigkeit."),
"stories": ("Geschichten der Propheten", "Adam, Nuh, Ibrahim, Yusuf, Musa, Ayyub, Yunus, Isa und Muhammad: koranische Geschichten und Lehren."),
"surahs": ("Suren des Korans", "Dreissig Suren-Fuhrer mit arabischem Text, Ubersetzung, Themen und Schlusselversen.")},
"es": {"tasbih": ("Contador de Tasbih", "Cuenta SubhanAllah, Alhamdulillah y Allahu Akbar. Toca el boton o pulsa Espacio; tu cuenta se guarda en este dispositivo."),
"qibla": ("Direccion de la Qibla", "Encuentra la direccion de la Kaaba en La Meca desde tu ubicacion, una ciudad o coordenadas. El angulo se mide desde el norte verdadero."),
"duas": ("Suplicas (duas) para cada necesidad", "Diez suplicas autenticas del Coran y la Sunna, en arabe con transliteracion y traduccion al ingles: ansiedad, deuda, curacion, perdon, sustento, examenes, matrimonio, padres, viaje y proteccion."),
"khatmah": ("Plan de Khatmah", "Termina de leer el Coran en 7, 30, 60 o 90 dias, con las paginas y el yuz de cada dia."),
"hijri": ("Calendario islamico (hiyri)", "La fecha islamica de hoy, un conversor y las fechas clave del ano hiyri. Las fechas calculadas pueden diferir un dia segun el avistamiento lunar."),
"questions": ("Preguntas de musulmanes en Occidente", "Respuestas educativas y documentadas sobre la oracion en el trabajo, comida halal, hiyab, finanzas y fiestas. No son fatwas; consulta a un erudito local cualificado."),
"names": ("Los 99 nombres de Allah", "Los 99 nombres mas bellos de Allah, agrupados por tema: misericordia, perdon, poder, sustento y justicia."),
"stories": ("Historias de los profetas", "Adam, Nuh, Ibrahim, Yusuf, Musa, Ayyub, Yunus, Isa y Muhammad: relatos coranicos y lecciones."),
"surahs": ("Suras del Coran", "Treinta guias de suras con texto arabe, traduccion, temas y versiculos clave.")},
}
LOCALE_LINKS = {"tasbih": "/tasbih.html", "qibla": "/qibla.html", "duas": "/duas.html",
  "khatmah": "/khatmah.html", "hijri": "/hijri-calendar.html", "questions": "/questions.html",
  "names": "/names-of-allah.html", "stories": "/prophet-stories.html", "surahs": "/surahs.html"}

def gen_locales(urls):
    for lang, items in LOCALES.items():
        cards = []
        for key, (title, desc) in items.items():
            extra = ""
            if key == "tasbih":
                extra = ('<div class="card center"><p class="ar" id="dar" lang="ar" style="text-align:center"></p>'
                  '<h2 id="dname"></h2><p class="mut" id="dmean"></p><div class="big" id="count">0</div>'
                  '<p>Rounds: <b id="rounds">0</b></p><button class="btn" id="tap" style="width:160px;height:160px;border-radius:50%">Tap</button>'
                  '<p><select id="target"><option>33</option><option>99</option><option>100</option></select> '
                  '<button class="btn" id="next">Next</button> <button class="btn" id="reset">Reset</button></p></div>' + TASBIH_JS)
            elif key == "qibla":
                extra = ('<div class="card center"><button class="btn" id="geo">GPS</button> '
                  '<select id="city"><option value="">City</option><option value="48.8566,2.3522">Paris</option>'
                  '<option value="52.52,13.405">Berlin</option><option value="40.4168,-3.7038">Madrid</option></select>'
                  '<p><input id="lat" placeholder="Lat" size="9"> <input id="lon" placeholder="Lon" size="9"> '
                  '<button class="btn" id="manual">OK</button></p>'
                  '<div class="compass"><div class="needle" id="needle"></div></div><p id="out"></p>'
                  '<p class="mut" id="heading"></p><button class="btn" id="compass">Compass</button></div>' + QIBLA_JS)
            elif key == "hijri":
                extra = ('<div class="card center"><div class="big" style="font-size:2rem" id="today">...</div></div>'
                  '<p><input type="date" id="d"> <button class="btn" id="conv">OK</button> <b id="cout"></b></p>'
                  '<div id="month"></div>' + HIJRI_JS)
            elif key == "khatmah":
                extra = ('<div class="card"><select id="days"><option value="7">7</option>'
                  '<option value="30" selected>30</option><option value="60">60</option><option value="90">90</option></select> '
                  '<input type="date" id="start"> <button class="btn" id="go">OK</button><div id="out"></div></div>' + KHATMAH_JS)
            elif key == "duas":
                extra = '<div class="grid">' + "".join(
                  '<div class="card"><h3><a href="/dua-%s.html">%s</a></h3></div>' % (s, n) for s, n, *_ in DUAS) + "</div>"
            elif key == "questions":
                extra = '<div class="grid">' + "".join(
                  '<div class="card"><h3><a href="/question-%s.html">%s</a></h3></div>' % (s, q) for s, q, *_ in QUESTIONS) + "</div>"
            body = ("<h1>%s</h1><p>%s</p>%s<p><a class=\"btn\" href=\"%s\">English version</a></p>"
              "<p class=\"mut\">%s</p>") % (title, desc, extra, LOCALE_LINKS[key], DISCLAIMER)
            urls.append(write("%s/%s.html" % (lang, key),
                page("/%s/%s.html" % (lang, key), title, desc, body, lang=lang)))
            cards.append('<div class="card"><h3><a href="/%s/%s.html">%s</a></h3></div>' % (lang, key, title))
        hub = "%s/tools.html" % lang
        if not os.path.exists(os.path.join(ROOT, hub)):
            body = "<h1>HolyQuraan</h1><div class=\"grid\">" + "".join(cards) + "</div>"
            urls.append(write(hub, page("/" + hub, "HolyQuraan", "Qur'an, duas, tasbih, qibla, khatmah.", body, lang=lang)))

def update_sitemap(urls):
    path = os.path.join(ROOT, "sitemap.xml")
    existing = ""
    if os.path.exists(path):
        existing = open(path, encoding="utf-8").read()
    have = set(re.findall(r"<loc>https://holyquraan\.live([^<]*)</loc>", existing))
    add = [u for u in dict.fromkeys(urls) if u not in have]
    if not existing:
        existing = ('<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n</urlset>\n')
    entries = "".join("<url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n" % (BASE, u, TODAY) for u in add)
    existing = existing.replace("</urlset>", entries + "</urlset>")
    open(path, "w", encoding="utf-8").write(existing)
    print("sitemap: added", len(add))

def update_home_and_nav():
    marker = "<!-- expansion-hub -->"
    section = (marker + '<section class="card"><h2>Explore HolyQuraan</h2><p>'
      '<a href="/surahs.html">30 Surah guides</a> | <a href="/duas.html">Duas for every need</a> | '
      '<a href="/tasbih.html">Tasbih counter</a> | <a href="/qibla.html">Qibla finder</a> | '
      '<a href="/names-of-allah.html">99 Names of Allah</a> | <a href="/prophet-stories.html">Prophet stories</a> | '
      '<a href="/khatmah.html">Khatmah planner</a> | <a href="/hijri-calendar.html">Hijri calendar</a> | '
      '<a href="/questions.html">Muslim life in the West</a></p></section>')
    for rel in ["index.html"]:
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            s = open(p, encoding="utf-8").read()
            if marker not in s:
                s = s.replace("</main>", section + "</main>", 1) if "</main>" in s else s.replace("</body>", section + "</body>", 1)
                open(p, "w", encoding="utf-8").write(s)
    navp = os.path.join(ROOT, "assets", "global-nav.js")
    if os.path.exists(navp):
        s = open(navp, encoding="utf-8").read()
        if "expansion-nav" not in s:
            s += ("\n/* expansion-nav */(function(){var links=[['/duas.html','Duas'],['/tasbih.html','Tasbih'],"
              "['/qibla.html','Qibla'],['/names-of-allah.html','99 Names'],['/prophet-stories.html','Prophets'],"
              "['/khatmah.html','Khatmah'],['/hijri-calendar.html','Hijri'],['/questions.html','Questions']];"
              "function add(){var n=document.querySelector('nav');if(!n||n.dataset.expansion)return;n.dataset.expansion=1;"
              "links.forEach(function(l){if(!n.querySelector('a[href=\"'+l[0]+'\"]')){var a=document.createElement('a');"
              "a.href=l[0];a.textContent=l[1];n.appendChild(a);}});}"
              "if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',add);else add();})();\n")
            open(navp, "w", encoding="utf-8").write(s)

def check():
    problems = []
    surah_files = [f for f in os.listdir(ROOT) if f.startswith("surah-") and f.endswith(".html")]
    if len(surah_files) < 30:
        problems.append("only %d surah pages" % len(surah_files))
    for slug, *_ in DUAS:
        if not os.path.exists(os.path.join(ROOT, "dua-%s.html" % slug)):
            problems.append("missing dua " + slug)
    for rel in ["tasbih.html", "qibla.html", "khatmah.html", "hijri-calendar.html",
                "names-of-allah.html", "prophet-stories.html", "questions.html", "duas.html", "surahs.html"]:
        if not os.path.exists(os.path.join(ROOT, rel)):
            problems.append("missing " + rel)
    names = open(os.path.join(ROOT, "names-of-allah.html"), encoding="utf-8").read()
    if names.count("name-card") < 99:
        problems.append("99 names incomplete: %d" % names.count("name-card"))
    sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    for rel in ["/tasbih.html", "/qibla.html", "/duas.html", "/names-of-allah.html"]:
        if rel not in sm:
            problems.append("sitemap missing " + rel)
    for lang in LOCALES:
        for key in LOCALES[lang]:
            if not os.path.exists(os.path.join(ROOT, lang, key + ".html")):
                problems.append("missing %s/%s" % (lang, key))
    if problems:
        print("CHECK FAILED:", "; ".join(problems)); return 1
    print("CHECK OK: %d surahs, %d duas, %d stories, %d questions" %
          (len(surah_files), len(DUAS), len(STORIES), len(QUESTIONS)))
    return 0

def main():
    if "--check" in sys.argv:
        return check()
    urls = []
    gen_surahs(urls); gen_duas(urls); gen_stories(urls); gen_questions(urls)
    gen_tools(urls); gen_names(urls); gen_locales(urls)
    update_home_and_nav(); update_sitemap(urls)
    print("generated", len(urls), "pages")
    return check()

if __name__ == "__main__":
    sys.exit(main())
