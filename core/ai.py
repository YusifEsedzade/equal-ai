"""EQUAL AI - Yapay zeka orkestratoru.

Dort ayri model yok: tek bir LLM API kullaniyoruz. Her modul (Access, Learning,
Ecosystem, Fair) modele kendi talimatini gonderir. Adil AI kurallari her
istege otomatik eklenir.
"""
import base64
import json
import os
import random
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote_plus

import streamlit as st
from openai import OpenAI

from core import db
from core.i18n import t

MODEL = "gpt-4o-mini"

FAIR_RULES = """ADİL YAPAY ZEKÂ KURALLARI (her zaman uy):
- Kullanıcının maddi durumu, dili, bölgesi, cinsiyeti veya engel durumu nedeniyle temel eğitim içeriğini asla kısıtlama ya da düşürme.
- Kimsenin yeteneği hakkında kesin hüküm verme; yalnızca cevaplara, test sonuçlarına ve belirtilen ihtiyaçlara göre destek öner.
- Önerilerini kısa ve anlaşılır gerekçelerle açıkla.
- Emin olmadığın bilgide bunu açıkça söyle ve kaynak kontrolü öner.
- Önemli eğitim kararlarını öğretmene ve veliye bırak.
"""


class AIUnavailable(Exception):
    """Yapay zeka servisine ulasilamadi (internet, anahtar, bakiye...)."""


def with_fallback(fn):
    """AI cagrisi basarisiz olursa hata yerine core.fallback'teki ehtiyat cevabi dondurur."""
    import functools

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as e:  # Streamlit'in rerun/stop sinyalleri BaseException'dir
            from core import fallback
            try:
                st.warning(fallback.note(fallback.code()) + " " +
                           t("Bağlantı gelince tekrar deneyin."))
            except Exception:
                pass
            try:
                db.log_ai("Ehtiyat cevap", f"{fn.__name__}: {str(e)[:120]}")
            except Exception:
                pass
            if fn.__name__ == "text_to_speech":
                return None  # sayfa tarayici sesine gecer
            if fn.__name__ == "transcribe":
                return ""
            return getattr(fallback, fn.__name__)(*args, **kwargs)
    return wrapper


def api_key():
    try:
        return st.secrets["OPENAI_API_KEY"]
    except Exception:
        return os.getenv("OPENAI_API_KEY")


def _client():
    key = api_key()
    if not key:
        raise AIUnavailable("OPENAI_API_KEY yok (.streamlit/secrets.toml)")
    # Internet takilirsa dakikalarca beklememek icin: en fazla 75 sn, 1 tekrar; sonra ehtiyat cevap
    return OpenAI(api_key=key, timeout=75, max_retries=1)


LANG_DESC = {
    "Türkçe": "Türkçe (Turkish)",
    "Azərbaycan dili": "Azərbaycan dili (Azerbaijani, Latin alphabet; NOT Turkish - "
                       "use Azerbaijani words and letters such as ə, x, q)",
    "English": "English",
    "Русский": "Русский (Russian)",
    "العربية": "العربية (Arabic)",
}


def lang_desc(name):
    return LANG_DESC.get(name or "Türkçe", name)


def _system(system, lang=None):
    if lang:
        system += (f"\n\nÇIKTI DİLİ (ÇOK ÖNEMLİ): Kullanıcıya görünen bütün metinleri "
                   f"(sorular, seçenekler, konu adları, açıklamalar, başlıklar, görevler) "
                   f"YALNIZCA şu dilde yaz: {lang_desc(lang)}. Talimatlar Türkçe olsa bile "
                   f"cevap bu dilde olmalı. JSON anahtar adlarını değiştirme.")
    return system + "\n\n" + FAIR_RULES


def ask(module, system, prompt, as_json=False, history=None, temperature=0.7, lang=None):
    """Tum moduller modele bu fonksiyonla ulasir (AI Orchestrator)."""
    messages = [{"role": "system", "content": _system(system, lang)}]
    if history:
        messages += history
    messages.append({"role": "user", "content": prompt})
    extra = {"response_format": {"type": "json_object"}} if as_json else {}
    try:
        resp = _client().chat.completions.create(
            model=MODEL, messages=messages, temperature=temperature, **extra
        )
    except Exception as e:  # ag hatasi, bakiye bitmesi vb.
        raise AIUnavailable(e)
    text = resp.choices[0].message.content
    db.log_ai(module, prompt[:160].replace("\n", " "))
    if as_json:
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            raise AIUnavailable("JSON")
    return text


def profile_text(u):
    needs = ", ".join(u.get("needs") or []) or "Belirtilmedi"
    return (f"Ad: {u['name']}; Yaş: {u.get('age')}; Kademe: {u.get('stage')}; "
            f"Sınıf/Kurs: {u.get('grade')}; Öğrenme dili: {u.get('language')}; "
            f"İnternet: {u.get('internet')}; İhtiyaçlar: {needs}; Hedef: {u.get('goal')}"
            + (f"; Bölüm/Fakülte: {u.get('faculty')}" if u.get("faculty") else "")
            + (f"; İxtisas/Meslek: {u.get('specialty')}" if u.get("specialty") else "")
            + (f"; Derece: {u.get('degree')}" if u.get("degree") else ""))


def _lang(u):
    return u.get("language") or "Türkçe"


def _ld(u):
    return lang_desc(_lang(u))


# ================= AI analiz & yonlendirme =================
@with_fallback
def analyze_profile(u, lang, last_result=None):
    extra = f"Son test sonucu: {last_result}" if last_result else "Henüz test çözülmedi."
    return ask(
        "Orchestrator",
        "Sen EQUAL AI'nin analiz ve yönlendirme motorusun. Kullanıcının profiline göre "
        "üç modülden hangi desteğin gerektiğini belirlersin: Engelsiz Erişim (Access), "
        "Kişisel Öğrenme Yolu (Learning), Güçlü Ekosistem (Ecosystem). "
        "Sadece JSON döndür.",
        f"Kullanıcı profili: {profile_text(u)}\n{extra}\n\n"
        f"Cevabı {lang_desc(lang)} dilinde yaz. JSON şeması: "
        '{"ozet": "2 cümlelik ihtiyaç özeti", '
        '"erisim": "Engelsiz Erişim için somut öneri (1-2 cümle)", '
        '"ogrenme": "Kişisel öğrenme yolu için somut öneri (1-2 cümle)", '
        '"ekosistem": "Öğretmen/veli için somut öneri (1-2 cümle)", '
        '"neden": "Bu önerileri neden verdiğinin şeffaf açıklaması"}',
        as_json=True,
        lang=lang,
    )


# ================= Learning AI =================
# ----- Kademeli test: 20 soru, 1. sorudan 20. soruya giderek zorlasir -----
TEST_PARTS = [
    # (baslangic no, soru sayisi, zorluk araligi, aciklama)
    (1, 10, (1, 5), "1-5. sorular KOLAY→ORTA (temel kavramlar, tek adım), 6-10. sorular "
                    "ORTA→ZOR (uygulama, iki adım). Temel ve orta düzey alt konuları kullan."),
    (11, 10, (6, 10), "11-15. sorular ZOR (çok adımlı, analiz), 16-20. sorular ÇOK ZOR: "
                      "konunun en ileri kısımları, birden fazla kavramı birleştiren, dikkat ve "
                      "derin anlama gerektiren sorular; çeldiriciler çok inandırıcı olsun. "
                      "İleri alt konuları ve konular arası birleşik problemleri kullan."),
]

UNI_NOTE = ("Bu bir ÜNİVERSİTE dersidir (Bölüm · Ders). Sorular lisans düzeyinde olsun, "
            "bölümün temel kavramlarını ve terminolojisini kullansın, gerçek mesleki "
            "durumlara uygulama içersin.\n")


def _chat_raw(client, system, prompt, lang=None, as_json=False, temperature=0.5):
    """Thread icinde guvenle calisir (Streamlit cagrisi yok); hata olursa exception firlatir."""
    extra = {"response_format": {"type": "json_object"}} if as_json else {}
    resp = client.chat.completions.create(
        model=MODEL, temperature=temperature, **extra,
        messages=[{"role": "system", "content": _system(system, lang)},
                  {"role": "user", "content": prompt}])
    text = resp.choices[0].message.content
    return json.loads(text) if as_json else text


def _test_part(client, u, subject, first, count, levels, desc):
    data = _chat_raw(
        client,
        "Sen bir ölçme-değerlendirme uzmanısın. Kademeli zorlaşan çoktan seçmeli testler "
        "hazırlarsın. Sadece JSON döndür.",
        f"Profil: {profile_text(u)}\nDers: {subject}\n"
        f"{UNI_NOTE if ' · ' in subject else ''}"
        f"Testin {first}-{first + count - 1}. sorularını hazırla ({count} soru). {desc}\n"
        f"Her soruya 1-10 arası 'zorluk' puanı ver ({levels[0]}-{levels[1]} aralığında) ve "
        "soruları zorluğa göre KÜÇÜKTEN BÜYÜĞE sırala. Sorular kullanıcının "
        f"seviyesine uygun ve {_ld(u)} dilinde olsun. Her sorunun tam 4 farklı seçeneği olsun; "
        "seçeneklerin başına harf yazma. JSON şeması: "
        '{"sorular": [{"konu": "alt konu adı", "zorluk": 1, "soru": "...", '
        '"secenekler": ["...", "...", "...", "..."], "dogru": 0, '
        '"aciklama": "doğru cevabın kısa açıklaması"}]} '
        "(dogru = doğru seçeneğin 0-3 arası sırası)",
        lang=_lang(u), as_json=True)
    qs = [q for q in data.get("sorular", [])
          if len(q.get("secenekler", [])) == 4 and q.get("dogru") in (0, 1, 2, 3)]
    for q in qs:
        try:
            z = int(q.get("zorluk", levels[0]))
        except (TypeError, ValueError):
            z = levels[0]
        q["zorluk"] = min(max(z, levels[0]), levels[1])
    qs.sort(key=lambda q: q["zorluk"])  # kolaydan zora
    return qs[:count]


@with_fallback
def generate_test(u, subject):
    """20 soruluk kademeli test. Iki parca paralel uretilir (daha hizli)."""
    client = _client()
    try:
        with ThreadPoolExecutor(max_workers=2) as ex:
            parts = list(ex.map(lambda p: _test_part(client, u, subject, *p), TEST_PARTS))
    except Exception as e:
        raise AIUnavailable(e)
    qs = parts[0] + parts[1]
    # Model dogru cevabi genelde ilk siraya koyar; secenekleri karistiriyoruz
    for q in qs:
        correct = q["secenekler"][q["dogru"]]
        random.shuffle(q["secenekler"])
        q["dogru"] = q["secenekler"].index(correct)
    db.log_ai("Learning AI", f"{len(qs)} soruluk kademeli test: {subject}")
    return qs


# ----- Yanlis cevaplarin internet kaynaklariyla aciklanmasi -----
WIKI = {"Türkçe": "tr", "Azərbaycan dili": "az", "English": "en", "Русский": "ru", "العربية": "ar"}


def _search_links(topic, lang):
    q = quote_plus(topic)
    return [{"title": f"Wikipedia: {topic}",
             "url": f"https://{WIKI.get(lang, 'en')}.wikipedia.org/w/index.php?search={q}"},
            {"title": f"Khan Academy: {topic}",
             "url": f"https://www.khanacademy.org/search?page_search_query={q}"}]


def _explain_one(client, item, lang):
    z = item["zorluk"]
    depth = ("kısa ve net (yaklaşık 120 kelime)" if z <= 3 else
             "ayrıntılı, adım adım (yaklaşık 200 kelime)" if z <= 7 else
             "çok ayrıntılı, her adımı gerekçesiyle (yaklaşık 300 kelime)")
    prompt = (
        f"Ders: {item['subject']}\nAlt konu: {item['konu']}\nZorluk: {z}/10\n"
        f"Soru: {item['soru']}\nSeçenekler: {item['secenekler']}\n"
        f"Öğrencinin cevabı: {item['mine']}\nDoğru cevap: {item['right']}\n\n"
        "Öğrenci bu soruyu yanlış cevapladı. Önce internette güvenilir eğitim kaynaklarında "
        "(Wikipedia, Khan Academy, üniversite ders notları, resmi dokümantasyon vb.) bu konuyu "
        "ara ve bulduğun bilgilere dayanarak açıkla. Açıklama " + depth + " olsun ve şunları "
        "içersin: 1) Öğrencinin cevabı neden yanlış, 2) Doğru cevaba adım adım nasıl "
        "ulaşılır, 3) Konunun özü, 4) Benzer kısa bir örnek. Markdown kullan.")
    instructions = _system("Sen sabırlı, cesaretlendirici bir öğretmensin. Bilgiyi bulduğun "
                           "kaynaklara dayandır.", lang)
    try:
        resp = client.responses.create(model=MODEL, tools=[{"type": "web_search"}],
                                       instructions=instructions, input=prompt)
        sources, seen = [], set()
        for out in resp.output:
            for c in getattr(out, "content", None) or []:
                for a in getattr(c, "annotations", None) or []:
                    if getattr(a, "type", "") == "url_citation" and a.url not in seen:
                        seen.add(a.url)
                        sources.append({"title": a.title or a.url, "url": a.url})
        if resp.output_text:
            return {"text": resp.output_text, "sources": sources or _search_links(item["konu"], lang),
                    "web": bool(sources)}
    except Exception:
        pass  # internet aramasi calismazsa normal aciklama + arama baglantilari
    text = _chat_raw(client, "Sen sabırlı, cesaretlendirici bir öğretmensin.",
                     prompt.replace("Önce internette", "Bilgine dayanarak; internette"),
                     lang=lang, temperature=0.4)
    return {"text": text, "sources": _search_links(item["konu"], lang), "web": False}


def research_answer(client, profile, question, subject, syllabus, lang):
    """Arastirma kutusu: once verilen sillabus/konular, sonra internet. Thread icinde
    calisir (Streamlit cagrisi yok); hata olursa exception firlatir."""
    syl = (f"KULLANICININ VERDİĞİ SİLLABUS / KONU LİSTESİ (öncelikli kaynak):\n"
           f"{syllabus[:6000]}\n\n" if syllabus else "")
    prompt = (
        f"Profil: {profile_text(profile)}\nDers/alan: {subject or '-'}\n{syl}"
        f"SORU / İSTEK: {question}\n\n"
        "Bu isteği bir öğrenci için araştır ve açıkla. Varsa önce sillabustaki konu ve "
        "kazanımlara bağla; sonra internette güvenilir eğitim kaynaklarında (Wikipedia, "
        "Khan Academy, üniversite ders notları, resmi dokümantasyon vb.) araştır. "
        "Kullanıcının interneti zayıf olduğu için cevap metin olarak, kısa paragraflarla ve "
        "telefonda kolay okunacak şekilde olsun. Yapı: 1) Kısa cevap (2-3 cümle), "
        "2) Ayrıntılı açıklama ve örnekler, 3) Sillabusla bağlantı (varsa), "
        "4) Kendini sına: cevaplı 3 kısa soru. Markdown kullan, görsel/tablo kullanma.")
    instructions = _system("Sen titiz ve anlaşılır anlatan bir araştırma asistanı ve "
                           "öğretmensin. Bilgiyi kaynaklara dayandır.", lang)
    try:
        resp = client.responses.create(model=MODEL, tools=[{"type": "web_search"}],
                                       instructions=instructions, input=prompt)
        sources, seen = [], set()
        for out in resp.output:
            for c in getattr(out, "content", None) or []:
                for a in getattr(c, "annotations", None) or []:
                    if getattr(a, "type", "") == "url_citation" and a.url not in seen:
                        seen.add(a.url)
                        sources.append({"title": a.title or a.url, "url": a.url})
        if resp.output_text:
            return resp.output_text, sources
    except Exception:
        pass
    text = _chat_raw(client, "Sen titiz ve anlaşılır anlatan bir öğretmensin.",
                     prompt.replace("sonra internette", "sonra bilgine dayanarak; internette"),
                     lang=lang, temperature=0.4)
    return text, _search_links(subject or question[:60], lang)


FACT_KEYS = ("karar", "guven", "ozet", "aciklama", "isaretler", "nasil_kontrol", "dogru_bilgi")


def _parse_json_block(text):
    import re as _re
    m = _re.search(r"\{.*\}", text or "", _re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


@with_fallback
def fact_check(text, lang):
    """Dijital okuryazarlik: bir iddia/metin internette kontrol edilir; karar, aciklama,
    yanlis bilgi isaretleri ve kaynaklar dondurulur."""
    client = _client()
    prompt = (
        f"KONTROL EDİLECEK METİN / İDDİA:\n\"\"\"{text[:4000]}\"\"\"\n\n"
        "Bir öğrenci bu bilgiyi internette veya sosyal medyada gördü ve doğru olup olmadığını "
        "soruyor. İnternette güvenilir kaynaklarda (resmi kurumlar, bilimsel kuruluşlar, "
        "ansiklopediler, doğrulama siteleri, güvenilir haber kaynakları) araştır. Öğrenciye hem "
        "sonucu söyle hem de bir dahaki sefere kendisinin nasıl kontrol edebileceğini öğret. "
        "Emin değilsen 'belirsiz' de. YALNIZCA şu JSON'u döndür: "
        '{"karar": "dogru | yanlis | kismen | belirsiz", "guven": 0-100 arası sayı, '
        '"ozet": "tek cümlelik sonuç", "aciklama": "2-4 cümlelik açıklama, kaynaklara dayalı", '
        '"isaretler": ["metindeki yanlış bilgi / manipülasyon işaretleri (abartılı dil, kaynak '
        'yok, duygusal baskı, tarih yok vb.); yoksa boş liste"], '
        '"nasil_kontrol": ["öğrencinin bu tür bilgiyi kendisi kontrol etmesi için 3 kısa adım"], '
        '"dogru_bilgi": "bilgi yanlış veya kısmen doğruysa doğrusu; değilse boş"}')
    instructions = _system("Sen tarafsız bir bilgi doğrulama uzmanı ve dijital okuryazarlık "
                           "öğretmenisin. Kararını kaynaklara dayandırırsın.", lang)
    data, sources = None, []
    try:
        resp = client.responses.create(model=MODEL, tools=[{"type": "web_search"}],
                                       instructions=instructions, input=prompt)
        seen = set()
        for out in resp.output:
            for c in getattr(out, "content", None) or []:
                for a in getattr(c, "annotations", None) or []:
                    if getattr(a, "type", "") == "url_citation" and a.url not in seen:
                        seen.add(a.url)
                        sources.append({"title": a.title or a.url, "url": a.url})
        data = _parse_json_block(resp.output_text)
    except Exception:
        data = None
    if not data:  # internet aramasi calismazsa: modelin bilgisi + arama baglantilari
        try:
            data = _chat_raw(client, "Sen tarafsız bir bilgi doğrulama uzmanı ve dijital "
                             "okuryazarlık öğretmenisin.", prompt, lang=lang, as_json=True,
                             temperature=0.2)
        except Exception as e:
            raise AIUnavailable(e)
        q = quote_plus(text[:120])
        sources = sources or [
            {"title": "Google", "url": f"https://www.google.com/search?q={q}"},
            {"title": "Google Fact Check Explorer",
             "url": f"https://toolbox.google.com/factcheck/explorer/search/{q}"},
            {"title": "Wikipedia",
             "url": f"https://{WIKI.get(lang, 'en')}.wikipedia.org/w/index.php?search={q}"}]
    data = {k: data.get(k) for k in FACT_KEYS}
    data["karar"] = str(data.get("karar") or "belirsiz").lower().strip()
    data["sources"] = sources
    db.log_ai("Fair AI - Bilgi kontrolü", text[:160].replace("\n", " "))
    return data


@with_fallback
def transcribe(audio_bytes, filename="soru.wav"):
    """Mikrofonla kaydedilen sesi yaziya cevirir (sesle soru sorma)."""
    client = _client()
    for model in ("gpt-4o-mini-transcribe", "whisper-1"):
        try:
            r = client.audio.transcriptions.create(model=model, file=(filename, audio_bytes))
            db.log_ai("Access AI", "Sesli soru yazıya çevrildi")
            return (r.text or "").strip()
        except Exception as e:
            err = e
    raise AIUnavailable(err)


def _srt_to_text(srt):
    import re as _re
    lines = [ln.strip() for ln in (srt or "").splitlines()]
    keep = [ln for ln in lines if ln and not ln.isdigit() and "-->" not in ln]
    return _re.sub(r"\s+", " ", " ".join(keep)).strip()


@with_fallback
def make_subtitles(file_bytes, filename):
    """Isitme destegi: ses/video dosyasindan zaman damgali .srt altyazi ve duz metin uretir."""
    client = _client()
    try:
        srt = client.audio.transcriptions.create(model="whisper-1", file=(filename, file_bytes),
                                                 response_format="srt")
    except Exception as e:
        raise AIUnavailable(e)
    srt = srt if isinstance(srt, str) else getattr(srt, "text", str(srt))
    db.log_ai("Access AI", f"Altyazı oluşturuldu: {filename}")
    return srt, _srt_to_text(srt)


@with_fallback
def explain_mistakes(items, lang):
    """Her yanlis soru icin (paralel) kaynakli ayrintili aciklama dondurur."""
    if not items:
        return []
    client = _client()
    try:
        with ThreadPoolExecutor(max_workers=5) as ex:
            out = list(ex.map(lambda it: _explain_one(client, it, lang), items))
    except Exception as e:
        raise AIUnavailable(e)
    db.log_ai("Learning AI", f"{len(items)} yanlış cevap internet kaynaklarıyla açıklandı")
    return out


@with_fallback
def make_plan(u, subject, topics: dict, done_days=None, days=7):
    progress = f"Önceki planda tamamlanan günler: {done_days}" if done_days else ""
    long_note = (" Uzun plan: her 7. gün deneme testi ve tekrar olsun; her günde en fazla 2 "
                 "kısa görev yaz." if days > 7 else "")
    return ask(
        "Learning AI",
        "Sen kişisel öğrenme planı hazırlayan bir eğitim koçusun. Zayıf konulara öncelik "
        "verir, güçlü konuları tekrarla pekiştirirsin. Sadece JSON döndür.",
        f"Profil: {profile_text(u)}\nDers: {subject}\nKonu bazlı başarı (%): {topics}\n"
        f"{progress}\n{days} günlük plan hazırla (tam {days} gün).{long_note} {_ld(u)} dilinde "
        "yaz. İnternet erişimi "
        "zayıfsa çevrimdışı yapılabilecek görevler öner. JSON şeması: "
        '{"neden": "planı neden böyle kurduğunun kısa açıklaması", '
        '"gunler": [{"gun": 1, "baslik": "...", "gorevler": ["...", "..."]}]}',
        as_json=True,
        lang=_lang(u),
    )


@with_fallback
def plan_day_research(u, subject, title, tasks, lang):
    """Plan gununun konusunu internette arastirir: kisa anlatim + guvenilir kaynaklar +
    kendini sina. Sonuc veritabaninda saklanir (ayni gun tekrar arastirilmaz)."""
    client = _client()
    prompt = (
        f"Profil: {profile_text(u)}\nDers: {subject}\nBugünün konusu: {title}\n"
        f"Bugünün görevleri: {'; '.join(tasks or [])}\n\n"
        "Bu öğrenci bugün bu konuyu çalışacak. İnternette güvenilir eğitim kaynaklarında (Khan "
        "Academy, Wikipedia, resmî eğitim siteleri, üniversite ders notları, eğitim videoları) "
        "araştır ve öğrencinin seviyesine uygun hazırla. Markdown, şu başlıklarla:\n"
        "### Kısa konu anlatımı (5-8 cümle, basit örnekle)\n### Önemli noktalar (3-5 madde)\n"
        "### Önerilen kaynaklar (2-4 kaynak; her biri için bağlantı ve neden faydalı olduğu, "
        "1 cümle)\n### Kendini sına (3 kısa soru, cevapları en sonda)\n"
        "Görsel ve tablo kullanma; telefonda kolay okunsun.")
    instructions = _system("Sen öğrenciye günlük çalışma rehberi hazırlayan, bilgiyi kaynaklara "
                           "dayandıran bir öğretmensin.", lang)
    try:
        resp = client.responses.create(model=MODEL, tools=[{"type": "web_search"}],
                                       instructions=instructions, input=prompt)
        sources, seen = [], set()
        for out in resp.output:
            for c in getattr(out, "content", None) or []:
                for a in getattr(c, "annotations", None) or []:
                    if getattr(a, "type", "") == "url_citation" and a.url not in seen:
                        seen.add(a.url)
                        sources.append({"title": a.title or a.url, "url": a.url})
        if resp.output_text:
            db.log_ai("Learning AI - Plan", f"Gün araştırması: {subject} / {title}")
            return {"text": resp.output_text, "sources": sources, "web": True}
    except Exception:
        pass
    text = _chat_raw(client, "Sen öğrenciye günlük çalışma rehberi hazırlayan bir öğretmensin.",
                     prompt.replace("İnternette güvenilir", "Bilgine dayanarak; güvenilir"),
                     lang=lang, temperature=0.4)
    db.log_ai("Learning AI - Plan", f"Gün rehberi (web yok): {subject} / {title}")
    return {"text": text, "sources": _search_links(title, lang), "web": False}


# ================= Ders materyalleri =================
@with_fallback
def topic_list(subject, level, lang):
    """Ders ve seviye icin mufredata uygun konu listesi (12 konu)."""
    data = ask(
        "Learning AI - Materyal",
        "Sen müfredat uzmanı bir öğretmensin. Sadece JSON döndür.",
        f"Ders / alan: {subject}\nSeviye: {level}\n"
        "Bu ders ve seviye için müfredata uygun, öğrenme sırasına göre 12 konu başlığı yaz "
        "(her biri en fazla 6 kelime). JSON: {\"konular\": [\"...\"]}",
        as_json=True, lang=lang, temperature=0.3)
    topics = [str(x).strip() for x in data.get("konular", []) if str(x).strip()]
    if not topics:
        raise AIUnavailable("bos konu listesi")
    return topics[:12]


@with_fallback
def study_material(subject, topic, level, lang):
    """Konu anlatimi + gercek hayat ornekleri + laboratuvar/uygulama + gorsel anahtar kelimeleri."""
    data = ask(
        "Learning AI - Materyal",
        "Sen konuları gerçek hayattan ve laboratuvardan örneklerle anlatan, öğrenciyi meraklandıran "
        "bir öğretmensin. Bilgiler doğru ve seviyeye uygun olmalı. Sadece JSON döndür.",
        f"Ders / alan: {subject}\nKonu: {topic}\nSeviye: {level}\n\n"
        "Bu konu için ders materyali hazırla. JSON şeması:\n"
        '{"baslik": "konu başlığı", "giris": "merak uyandıran 2 cümle", '
        '"anlatim": "Markdown konu anlatımı: tanımlar, kurallar, formüller varsa, 1 çözümlü örnek '
        '(300-450 kelime)", '
        '"gercek_hayat": [{"baslik": "...", "aciklama": "konunun günlük hayatta/meslekte nerede '
        'kullanıldığı, 2-3 cümle"}] (tam 3 örnek), '
        '"uygulama": {"tur": "laboratuvar | saha | bilgisayar | sınıf etkinliği", "baslik": "...", '
        '"malzemeler": ["..."], "adimlar": ["..."], "gozlem": "ne gözlenir ve neden", '
        '"guvenlik": "güvenlik notu"}, '
        '"gorsel_anahtar": ["English image search keywords, 2-4 words each"] (tam 3; gerçek '
        'laboratuvar, cihaz, doğa veya uygulama fotoğrafı bulunabilecek kelimeler), '
        '"ozet": ["..."] (4 madde), '
        '"sorular": [{"soru": "...", "cevap": "..."}] (3 soru)}\n'
        "Uygulama bölümü okulda/evde güvenle yapılabilecek basit bir deney veya etkinlik olsun; "
        "tehlikeli kimyasal, ateş, yüksek gerilim veya keskin alet gerektirmesin; gerekiyorsa "
        "öğretmen gözetimini belirt. Fen dışı derslerde saha çalışması, bilgisayar uygulaması "
        "veya sınıf etkinliği öner.",
        as_json=True, lang=lang, temperature=0.5)
    if not data.get("anlatim"):
        raise AIUnavailable("bos materyal")
    data["sources"] = _search_links(topic, lang)
    return data


@with_fallback
def mentor_reply(u, history, message, topics=None):
    ctx = f"Son test konuları (%): {topics}" if topics else ""
    return ask(
        "Learning AI - Mentor",
        f"Sen EQUAL AI'nin sabırlı ve cesaretlendirici AI mentorusun. Kullanıcı profili: "
        f"{profile_text(u)}. {ctx}\nKonuları kullanıcının seviyesine göre adım adım, "
        f"basit örneklerle anlat. Cevabı doğrudan vermek yerine düşündürmeye çalış. "
        f"{_ld(u)} dilinde cevap ver. Gerekirse insan mentora yönlendirilebileceğini söyle.",
        message,
        history=history,
        lang=_lang(u),
    )


# ================= Access AI =================
@with_fallback
def transform_text(text, target_lang, simplify):
    how = ("Metni hedef dile çevir; terimleri koru, terimlerin yanında parantez içinde "
           "orijinal terimi yaz.")
    if simplify:
        how += " Ardından metni kısa cümlelerle, okuma güçlüğü olan biri için sadeleştir."
    return ask(
        "Access AI",
        "Sen eğitim materyallerini erişilebilir hâle getiren bir uzmansın.",
        f"{how}\nHedef dil: {lang_desc(target_lang)}\n\nMetin:\n{text}",
        temperature=0.3,
        lang=target_lang,
    )


@with_fallback
def alt_text(image_bytes, mime, lang="Türkçe"):
    b64 = base64.b64encode(image_bytes).decode()
    content = [
        {"type": "text", "text": f"Bu eğitim görselini görme engelli bir öğrenci için "
                                 f"{lang_desc(lang)} dilinde ayrıntılı ama anlaşılır şekilde açıkla. "
                                 "Önce 1 cümlelik kısa alternatif metin, sonra ayrıntılı açıklama yaz."},
        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
    ]
    try:
        resp = _client().chat.completions.create(
            model=MODEL, messages=[{"role": "user", "content": content}]
        )
    except Exception as e:
        raise AIUnavailable(e)
    db.log_ai("Access AI", "Görsel için alternatif metin oluşturuldu")
    return resp.choices[0].message.content


# Dil bazli seslendirme talimatlari: dogal, akici, ana dili gibi
TTS_STYLE = {
    "Türkçe": "Ana dili Türkçe olan, İstanbul Türkçesiyle konuşan sıcak ve doğal bir öğretmen gibi oku.",
    "Azərbaycan dili": ("Read in native, natural Azerbaijani (Baku accent) — NOT Turkish "
                        "pronunciation. Pronounce ə, x, q, ğ correctly, like a warm native "
                        "Azerbaijani teacher."),
    "English": "Read like a warm, natural native English-speaking teacher.",
    "Русский": "Читай как тёплый, естественный учитель, для которого русский — родной язык.",
    "العربية": "اقرأ بالعربية الفصحى بنطق طبيعي وواضح كمعلم دافئ لغته الأم العربية.",
}
TTS_COMMON = ("Sound like a real human, not a robot: natural intonation and rhythm, short "
              "pauses at commas and full stops, friendly and encouraging tone, moderate pace. "
              "Read numbers, formulas and abbreviations the way a teacher would say them aloud.")


def _tts_chunks(text, limit=3500):
    """Uzun metni cumle sinirlarindan bolerek parcalara ayirir."""
    import re as _re
    parts, cur = [], ""
    for sent in _re.split(r"(?<=[.!?…\n])\s+", text.strip()):
        if len(cur) + len(sent) + 1 > limit and cur:
            parts.append(cur)
            cur = ""
        cur = (cur + " " + sent).strip()
    if cur:
        parts.append(cur)
    return parts[:4]  # en fazla ~14 000 karakter


@with_fallback
def text_to_speech(text, voice="marin", lang=None):
    """Metni OpenAI'nin en dogal ses modeliyle (ChatGPT sesleri gibi) MP3'e cevirir."""
    client = _client()
    style = TTS_STYLE.get(lang or "", "Read in the text's own language like a native speaker.")
    audio = b""
    for chunk in _tts_chunks(text):
        try:
            resp = client.audio.speech.create(
                model="gpt-4o-mini-tts", voice=voice, input=chunk, response_format="mp3",
                instructions=f"{style} {TTS_COMMON}")
        except Exception:
            try:  # yedek model
                resp = client.audio.speech.create(model="tts-1-hd", voice="nova", input=chunk,
                                                  response_format="mp3")
            except Exception as e:
                raise AIUnavailable(e)
        audio += resp.content  # MP3 parcalari arka arkaya eklenebilir
    db.log_ai("Access AI", "Metin OpenAI ses modeliyle sese dönüştürüldü")
    return audio


@with_fallback
def offline_pack_full(u, subject, topic):
    """Cevrimdisi paket icin ders anlatimi + 10 soruluk alistirma testi (paralel)."""
    client = _client()
    lesson_prompt = (
        f"Profil: {profile_text(u)}\nDers: {subject}\nKonu: {topic}\n"
        f"{_ld(u)} dilinde, internetsiz okunacak bir konu anlatımı yaz: başlıklar, basit "
        "örnekler, önemli kurallar ve kısa bir özet. Markdown kullan (başlık, kalın, liste). "
        "Yaklaşık 500-700 kelime.")
    desc = (f"Konu: {topic}. Bu konu anlatımına dayanan alıştırma soruları; 1. sorudan "
            "10. soruya kolaydan zora. Her sorunun 'aciklama' alanında çözümü 2-3 cümleyle "
            "açıkla.")
    try:
        with ThreadPoolExecutor(max_workers=2) as ex:
            f_lesson = ex.submit(_chat_raw, client,
                                 "Sen internetsiz ortamda çalışılabilecek ders paketleri "
                                 "hazırlayan bir öğretmensin.", lesson_prompt, _lang(u))
            f_qs = ex.submit(_test_part, client, u, subject, 1, 10, (1, 10), desc)
            lesson, qs = f_lesson.result(), f_qs.result()
    except Exception as e:
        raise AIUnavailable(e)
    for q in qs:
        correct = q["secenekler"][q["dogru"]]
        random.shuffle(q["secenekler"])
        q["dogru"] = q["secenekler"].index(correct)
    db.log_ai("Access AI", f"Çevrimdışı paket: {subject} / {topic}")
    return lesson, qs


@with_fallback
def offline_pack(u, subject, topic):
    return ask(
        "Access AI",
        "Sen internetsiz ortamda çalışılabilecek ders paketleri hazırlayan bir öğretmensin.",
        f"Profil: {profile_text(u)}\nDers: {subject}\nKonu: {topic}\n"
        f"{_ld(u)} dilinde, yazdırılabilir bir ders paketi hazırla: 1) Konu anlatımı "
        "(basit örneklerle), 2) 5 alıştırma sorusu, 3) En sonda cevap anahtarı. "
        "Markdown kullan.",
        lang=_lang(u),
    )


# ================= Sanal laboratuvar =================
LAB_DESC = {"ohm": "Ohm yasası deneyi (basit devre: pil + direnç + ampul)",
            "ph": "Asit-baz deneyi (pH ve evrensel indikatör rengi)",
            "pendulum": "Basit sarkaç deneyi (farklı gezegenlerde)"}


@with_fallback
def lab_explain(kind, params, lang):
    """Ogrencinin degistirdigi degiskenlere gore deneyin sonucunu aciklar."""
    return ask(
        "Access AI - Sanal Laboratuvar",
        "Sen deneyleri merak uyandırarak anlatan bir fen öğretmenisin.",
        f"Deney: {LAB_DESC[kind]}\nÖğrencinin seçtiği değerler ve gözlenen sonuç: {params}\n\n"
        "Öğrenciye kısa ve anlaşılır açıkla (Markdown, en fazla 150 kelime): 1) Ne gözlendi ve "
        "neden, 2) Formül veya kural ve bu değerlerle hesap, 3) Günlük hayattan bir örnek, "
        "4) 'Şimdi şunu dene' diye bir değişkeni değiştirme önerisi ve ne bekleneceği.",
        lang=lang, temperature=0.5)


# ================= Ecosystem AI =================
@with_fallback
def teacher_lesson(topic, grade, minutes, levels, lang):
    return ask(
        "Ecosystem AI - Öğretmen",
        "Sen öğretmenlere yardım eden bir ders planı asistanısın.",
        f"Konu: {topic}\nSınıf: {grade}\nSüre: {minutes} dakika\n"
        f"{lang_desc(lang)} dilinde hazırla (Markdown):\n1) Kazanımlar\n2) Dakika dakika ders akışı\n"
        f"3) Konuyu 2 farklı yöntemle anlatma önerisi\n"
        f"4) {', '.join(levels)} seviyelerinde ayrı ayrı 2'şer etkinlik\n"
        "5) Cevap anahtarlı 5 soruluk mini test",
        lang=lang,
    )


@with_fallback
def class_summary(rows, lang):
    return ask(
        "Ecosystem AI - Öğretmen",
        "Sen öğretmene sınıf analizi sunan bir asistansın.",
        f"Öğrenci sonuçları: {rows}\n{lang_desc(lang)} dilinde: sınıfın genel durumu, en çok "
        "zorlanılan konular, ek destek gerekebilecek öğrenciler ve öğretmene 3 somut öneri. "
        "Öğrenciler hakkında kesin yargı kullanma. Markdown kullan.",
        lang=lang,
    )


@with_fallback
def full_report(student, data, audience, lang):
    """Ogrencinin tum verilerinden ogretmen/veli icin kapsamli ozet rapor."""
    who = ("öğretmen için: sınıf içi destek, farklılaştırılmış öğretim ve takip önerileri"
           if audience == "teacher" else
           "veli için: sade, sıcak ve suçlayıcı olmayan dille; evde yapılabilecek öneriler")
    return ask(
        "Ecosystem AI - Rapor",
        "Sen öğrencinin tüm eğitim verilerini toplayıp öğretmen ve veliye anlaşılır, dengeli "
        "ve kanıta dayalı gelişim raporu hazırlayan bir eğitim uzmanısın. Kesin hüküm vermez, "
        "etiketlemezsin; güçlü yönleri de mutlaka vurgularsın.",
        f"Öğrenci verileri:\n{data}\n\n"
        f"Raporu {who} hazırla. Markdown, şu başlıklarla:\n"
        "## Genel durum (3-4 cümle)\n## Akademik sonuçlar (derslere göre, varsa tarih sırasıyla "
        "gelişim)\n## Güçlü yönler\n## Desteğe ihtiyaç duyulan alanlar\n"
        "## Platform kullanımı ve çalışma alışkanlıkları\n## Öğretmen değerlendirmeleri (jurnal; "
        "varsa)\n## İlgi alanları\n## Öneriler ve sonraki adımlar (somut, 4-6 madde)\n"
        "Veri olmayan başlıkta bunu kısaca belirt.",
        lang=lang,
    )


@with_fallback
def talent_report(student, summary, audience, lang):
    """Ogretmen veya veli icin guclu yonler, ilgi alanlari ve kesfedilecek yonler."""
    who = ("ÖĞRETMEN: sınıfta bu öğrencinin güçlü yönlerini nasıl kullanabileceğine ve "
           "hangi etkinliklerle destekleyebileceğine dair 3-4 somut öneri"
           if audience == "teacher" else
           "VELİ: evde, günlük hayatta ve ücretsiz imkânlarla çocuğun ilgi ve güçlü "
           "yönlerini nasıl destekleyebileceğine dair 3-4 somut, sıcak ve sade öneri")
    return ask(
        "Ecosystem AI - Yetenek",
        "Sen öğrencilerin güçlü yönlerini ve ilgi alanlarını keşfetmeye yardım eden bir "
        "eğitim danışmanısın. Asla kesin hüküm vermez, etiketlemez; yalnızca verilere "
        "dayanarak olasılıkları ve fırsatları gösterirsin.",
        f"Öğrenci: {student['name']}; Kademe: {student.get('stage')}; Sınıf: "
        f"{student.get('grade')}; Hedef: {student.get('goal')}\n"
        f"Platform verileri:\n{summary}\n\n"
        "Markdown ile şu başlıklarla yaz (kısa ve net):\n"
        "1) Güçlü yönler (verilere dayanarak)\n"
        "2) İlgi alanları (en çok çalıştığı konulardan)\n"
        "3) Keşfedilebilecek alanlar ve meslek yönleri (2-3 seçenek, her biri için neden; "
        "bunların kesin değil, keşif önerisi olduğunu belirt)\n"
        f"4) Öneriler – {who}\n"
        "Veri azsa bunu açıkça söyle ve daha fazla veri toplamak için ne yapılabileceğini öner.",
        lang=lang,
    )


@with_fallback
def parent_advice(child, results, plan_progress, lang):
    return ask(
        "Ecosystem AI - Veli",
        "Sen velilere çocuklarının eğitimini nasıl destekleyebileceklerini anlatan, "
        "sıcak ve sade dilli bir asistansın.",
        f"Çocuk: {child['name']}, {child.get('grade')}\nSonuçlar: {results}\n"
        f"Plan ilerlemesi: {plan_progress}\n{lang_desc(lang)} dilinde: kısa gelişim özeti ve evde "
        "yapılabilecek, günde 15 dakikalık 3 somut öneri yaz. Suçlayıcı olma.",
        lang=lang,
    )
