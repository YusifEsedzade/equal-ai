"""EQUAL AI - Odul sistemi: puan esikli oduller ve sinif bazinda donem odulleri.

Donem odulu (3 ay / 12 ay) puanlamasi seffaftir ve sinif icinde hesaplanir:
  %30 toplanan puan  + %25 test dogrulugu (az hata) + %20 duzenlilik (aktif gun)
  + %15 ogrenme etkinligi (okuma, test, plan) + %10 ilerleme (ilk test -> son test)
'Ilerleme' kategorisi, baslangicta geride olan ogrencinin de odul alabilmesi icindir
(firsat esitligi). Odul otomatik verilmez: ogretmen onaylar.
"""
import html as _html
from datetime import datetime, timedelta, timezone

from core import db

WEIGHTS = {"points": .30, "accuracy": .25, "days": .20, "activity": .15, "improvement": .10}
CATEGORIES = [  # (anahtar, etiket, olcut)
    ("overall", None, "score"),
    ("reading", "📚 En çok okuyan", "activity"),
    ("accuracy", "🎯 En az hata yapan", "accuracy"),
    ("consistent", "🔥 En düzenli çalışan", "days"),
    ("improved", "📈 En çok ilerleyen", "improvement"),
]
OVERALL = {"quarter": "🏆 3 ayın en başarılı öğrencisi", "year": "🏆 Yılın öğrencisi"}
KIND = {"promo": "🎟️ Promokod", "book": "📚 Kitap", "accessory": "🎁 Hediye"}


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def period_info(period):
    n = now()
    if period == "year":
        return 365, str(n.year)
    return 90, f"{n.year} Q{(n.month - 1) // 3 + 1}"


def category_label(key, period):
    return OVERALL[period] if key == "overall" else dict((k, l) for k, l, _ in CATEGORIES)[key]


def standings(members, period="quarter"):
    """Sinif uyeleri icin donem gostergeleri ve bilesik puan (yuksekten dusuge)."""
    days, _ = period_info(period)
    since = (now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    ids = [m["id"] for m in members]
    plog = db.points_log(ids, since)
    res = [r for r in db.all_results() if r["user_id"] in set(ids) and r["created"] >= since]
    rows = []
    for m in members:
        pl = [p for p in plog if p["user_id"] == m["id"]]
        rs = sorted((r for r in res if r["user_id"] == m["id"]), key=lambda r: r["created"])
        active = {p["created"][:10] for p in pl} | {r["created"][:10] for r in rs}
        rows.append({
            "id": m["id"], "name": m["name"],
            "points": sum(p["n"] for p in pl),
            "activity": len(pl) + len(rs),
            "days": len(active),
            "tests": len(rs),
            "accuracy": round(sum(r["score"] for r in rs) / len(rs), 1) if rs else None,
            "improvement": round(rs[-1]["score"] - rs[0]["score"], 1) if len(rs) >= 2 else None,
        })
    tops = {k: max([max(r[k] or 0, 0) for r in rows] or [0]) for k in WEIGHTS}
    for r in rows:
        r["score"] = round(100 * sum(
            w * (max(r[k] or 0, 0) / tops[k] if tops[k] else 0) for k, w in WEIGHTS.items()), 1) \
            if r["tests"] else 0.0
    return sorted(rows, key=lambda r: -r["score"])


def winners(rows):
    """Her kategori icin aday: {anahtar: satir} (olcutu 0 olanlar aday olamaz)."""
    out = {}
    for key, _, metric in CATEGORIES:
        pool = [r for r in rows if (r[metric] or 0) > 0]
        if key == "accuracy":
            pool = [r for r in pool if r["tests"] >= 2]
        if pool:
            out[key] = max(pool, key=lambda r: (r[metric], r["score"]))
    return out


def next_reward(points, catalog, claimed_ids):
    left = [r for r in catalog if r["id"] not in claimed_ids and r["points"] > points]
    return min(left, key=lambda r: r["points"]) if left else None


def certificate_html(name, title, class_label, period_label, strings):
    e = _html.escape
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{e(title)}</title>
<style>
body{{margin:0;font-family:Georgia,serif;background:#f5f3ff}}
.c{{width:900px;margin:30px auto;background:#fff;border:14px solid #7C3AED;border-radius:18px;
padding:50px 60px;text-align:center;box-shadow:0 10px 40px rgba(0,0,0,.15)}}
h1{{font-size:44px;color:#3B0764;margin:10px 0}} .n{{font-size:40px;color:#7C3AED;margin:24px 0;
border-bottom:2px solid #ddd;display:inline-block;padding:0 30px 8px}}
.t{{font-size:28px;margin:10px 0}} .m{{color:#555;font-size:18px}}
.f{{display:flex;justify-content:space-between;margin-top:50px;color:#555}}
button{{margin:20px;padding:10px 20px;font-size:16px}} @media print{{button{{display:none}}}}
</style></head><body><div style="text-align:center"><button onclick="print()">🖨️ {e(strings['print'])}</button></div>
<div class="c"><div style="font-size:60px">🏆</div><h1>{e(strings['cert'])}</h1>
<div class="m">{e(strings['given'])}</div><div class="n">{e(name)}</div>
<div class="t">{e(title)}</div><div class="m">{e(class_label)} · {e(period_label)}</div>
<div class="f"><span>🎓 EQUAL AI</span><span>{e(strings['teacher'])}: ______________</span></div>
</div></body></html>"""
