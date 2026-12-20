"""EQUAL AI - Esitlik gostergeleri: platform firsat esitsizligini olcer mi, azaltir mi?

Hesaplar yalnizca platformda zaten toplanan verilerden yapilir (yapay zeka gerekmez):
- Interneti iyi olanlar ile zayif/sinirli olanlar arasindaki ortalama sonuc farki ve zamanla degisimi
- Ozel ihtiyaci olan ogrencilerin ilerlemesi
- Destek araclarinin (cevrimdisi paket, sesli dinleme, arastirma kutusu...) kimin tarafindan kullanildigi
"""
from datetime import datetime, timedelta, timezone

from core import db

WEAK_NET = ("Sınırlı", "Çok zayıf / Yok")
SPECIAL_NEEDS = ("Görme desteği", "İşitme desteği", "Okuma güçlüğü")
COLOR_GOOD, COLOR_WEAK = "#257de0", "#f47230"  # dogrulanmis kategorik renkler (mavi, turuncu)


def _avg(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 1) if xs else None


def is_weak(u):
    return (u.get("internet") or "") in WEAK_NET


def is_special(u):
    return any(n in SPECIAL_NEEDS for n in (u.get("needs") or []))


def _results_by_student(ids):
    by = {i: [] for i in ids}
    for r in db.all_results():
        if r["user_id"] in by:
            by[r["user_id"]].append((r["created"], r["score"]))
    for i in by:
        by[i].sort()
    return by


def compute(students):
    """students: ogrenci sozlukleri listesi. Panel icin tum sayilari dondurur."""
    ids = [s["id"] for s in students]
    res = _results_by_student(ids)
    usage = db.usage_rows(ids)
    use_count = {i: 0 for i in ids}
    for u in usage:
        use_count[u["user_id"]] += 1

    rows = []
    for s in students:
        r = res.get(s["id"], [])
        first = r[0][1] if r else None
        last = r[-1][1] if r else None
        rows.append({"id": s["id"], "name": s["name"], "weak": is_weak(s),
                     "special": is_special(s), "internet": s.get("internet") or "-",
                     "needs": s.get("needs") or [], "tests": len(r), "first": first,
                     "last": last,
                     "change": (last - first) if len(r) >= 2 else None,
                     "support": use_count.get(s["id"], 0)})

    def group(pred):
        g = [x for x in rows if pred(x) and x["tests"]]
        return {"n": len([x for x in rows if pred(x)]), "tested": len(g),
                "first": _avg([x["first"] for x in g]), "last": _avg([x["last"] for x in g]),
                "gain": _avg([x["change"] for x in g])}

    good, weak = group(lambda x: not x["weak"]), group(lambda x: x["weak"])
    other, special = group(lambda x: not x["special"]), group(lambda x: x["special"])

    def gap(a, b, key):
        return round(a[key] - b[key], 1) if a[key] is not None and b[key] is not None else None

    # Haftalik kontrol noktalari: her tarihte her ogrencinin o gune kadarki son sonucu
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    dates = [r[0] for v in res.values() for r in v]
    trend = []
    if dates:
        start = datetime.fromisoformat(min(dates)[:19])
        weeks = max(1, min(8, (now - start).days // 7 + 1))
        for w in range(weeks, -1, -1):
            point = now - timedelta(days=7 * w)
            cut = point.strftime("%Y-%m-%d %H:%M:%S")
            vals = {True: [], False: []}
            for s in students:
                upto = [sc for d, sc in res.get(s["id"], []) if d <= cut]
                if upto:
                    vals[is_weak(s)].append(upto[-1])
            if vals[True] and vals[False]:
                trend.append({"date": point.strftime("%Y-%m-%d"), "good": _avg(vals[False]),
                              "weak": _avg(vals[True])})

    # Destek araclarinin kullanimi (grup bazinda)
    kinds = {k: {"weak": 0, "good": 0} for k in db.USAGE_KINDS}
    weak_ids = {x["id"] for x in rows if x["weak"]}
    for u in usage:
        if u["kind"] in kinds:
            kinds[u["kind"]]["weak" if u["user_id"] in weak_ids else "good"] += 1
    weak_rows = [x for x in rows if x["weak"]]
    reached = len([x for x in weak_rows if x["support"] > 0])

    attention = [x for x in rows if (x["weak"] or x["special"]) and
                 (x["support"] == 0 or (x["last"] is not None and x["last"] < 50) or not x["tests"])]

    return {"rows": rows, "good": good, "weak": weak, "other": other, "special": special,
            "gap_first": gap(good, weak, "first"), "gap_last": gap(good, weak, "last"),
            "sgap_first": gap(other, special, "first"), "sgap_last": gap(other, special, "last"),
            "trend": trend, "kinds": kinds, "reached": reached, "weak_total": len(weak_rows),
            "attention": attention, "total_uses": len(usage)}
