"""Ders materyalleri icin gercek fotograflar: Wikimedia Commons (ucretsiz, acik lisansli).

Yapay zekanin urettigi gorseller bilimsel olarak hatali olabilir; bu yuzden gercek laboratuvar,
cihaz ve doga fotograflari kullanilir. Her gorselin yazari ve lisansi gosterilir.
API anahtari gerekmez; yalnizca internet gerekir.
"""
import json
import re
import urllib.parse
import urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = "EQUAL-AI-Education/1.0 (hackathon prototype; educational use)"


def _clean(html_text):
    return re.sub(r"<[^>]+>", "", html_text or "").strip()


def _fetch(params, timeout=8):
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def search(keyword, limit=4):
    """Anahtar kelime icin fotograf adaylari: [{url, page, author, license, title}]"""
    data = _fetch({"action": "query", "format": "json", "generator": "search",
                   "gsrsearch": f"{keyword} filetype:bitmap", "gsrnamespace": 6,
                   "gsrlimit": limit, "prop": "imageinfo", "iiprop": "url|extmetadata",
                   "iiurlwidth": 640})
    out = []
    pages = sorted((data.get("query") or {}).get("pages", {}).values(),
                   key=lambda p: p.get("index", 0))
    for p in pages:
        info = (p.get("imageinfo") or [{}])[0]
        url = info.get("thumburl") or info.get("url")
        if not url or not re.search(r"\.(jpe?g|png)$", url.split("?")[0], re.I):
            continue
        meta = info.get("extmetadata") or {}
        out.append({"url": url, "page": info.get("descriptionurl", ""),
                    "author": _clean((meta.get("Artist") or {}).get("value"))[:80] or "Wikimedia",
                    "license": _clean((meta.get("LicenseShortName") or {}).get("value")) or "CC",
                    "title": p.get("title", "").replace("File:", "").rsplit(".", 1)[0]})
    return out


def for_keywords(keywords, n=3):
    """Her anahtar kelimeden bir farkli fotograf; internet yoksa bos liste."""
    found, seen = [], set()
    for kw in (keywords or [])[:4]:
        try:
            for img in search(kw):
                if img["url"] not in seen:
                    seen.add(img["url"])
                    found.append({**img, "keyword": kw})
                    break
        except Exception:
            continue
        if len(found) >= n:
            break
    return found
