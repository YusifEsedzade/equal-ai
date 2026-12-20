"""EQUAL AI - Demo verisi: 10 ogrenci, 3 ogretmen, 10 veli (hepsinin sifresi: equal123).

reset_demo(): yonetici (Admin) disindaki herkesi ve tum verilerini siler, demo verisini kurar.
"""
import json
from datetime import datetime, timedelta, timezone

from core import db

PASSWORD = "equal123"

CLASS_9A = {"stage": "Lise", "institution": "Bakı 20 nömrəli məktəb", "grade": "9. sınıf",
            "group_no": "A", "faculty": ""}
CLASS_6B = {"stage": "Ortaokul", "institution": "Fatih Ortaokulu", "grade": "6. sınıf",
            "group_no": "B", "faculty": ""}
CLASS_BAGCA = {"stage": "Okul öncesi", "institution": "Bakı 5 nömrəli bağça",
               "grade": "Büyük grup (5-6 yaş)", "group_no": "", "faculty": ""}
GROUP_651 = {"stage": "Üniversite", "institution": "ADA Universiteti", "grade": None,
             "group_no": "651a2", "faculty": "Bilgisayar Mühendisliği"}

# (kullanici, ad, sinif tanimi, ek alanlar, testler [(gun_once, ders, %, konular)], veli)
STUDENTS = [
    ("ayan", "Ayan Məmmədova", CLASS_9A,
     {"age": 15, "language": "Azərbaycan dili", "internet": "İyi", "points": 260,
      "needs": ["Sınav hazırlığı"], "goal": "Buraxılış imtahanına hazırlaşmaq",
      "interests": {"list": ["Matematik ve mantık", "Teknoloji ve programlama"], "other": "Şahmat"}},
     [(25, "Matematik", 62, {"Faizlər": 75, "Tənliklər": 60, "Həndəsə": 45, "Funksiyalar": 68}),
      (20, "Matematik", 60, {"Faizlər": 80, "Tənliklər": 55, "Həndəsə": 40, "Funksiyalar": 65}),
      (6, "Matematik", 78, {"Faizlər": 90, "Tənliklər": 75, "Həndəsə": 65, "Funksiyalar": 80}),
      (3, "Fizik", 70, {"Hərəkət": 80, "Qüvvə": 70, "Enerji": 60})],
     ("nigar_m", "Nigar Məmmədova")),
    ("elvin", "Elvin Quliyev", CLASS_9A,
     {"age": 15, "language": "Azərbaycan dili", "internet": "Sınırlı", "points": 160,
      "needs": ["Ücretsiz kaynak"], "goal": "Riyaziyyatda zəif mövzuları bağlamaq",
      "interests": {"list": ["Spor", "Mühendislik ve robotik"], "other": "Futbol"}},
     [(24, "Matematik", 38, {"Faizlər": 50, "Tənliklər": 35, "Həndəsə": 25, "Funksiyalar": 42}),
      (14, "Matematik", 45, {"Faizlər": 60, "Tənliklər": 40, "Həndəsə": 30, "Funksiyalar": 50}),
      (2, "Matematik", 55, {"Faizlər": 70, "Tənliklər": 50, "Həndəsə": 40, "Funksiyalar": 60})],
     ("rauf_q", "Rauf Quliyev")),
    ("nermin", "Nərmin Əliyeva", CLASS_9A,
     {"age": 14, "language": "Azərbaycan dili", "internet": "İyi", "points": 95,
      "needs": [], "goal": "Biologiya olimpiadası",
      "interests": {"list": ["Sağlık ve tıp", "Fen ve doğa"], "other": "Həkim olmaq istəyirəm"}},
     [(22, "Biyoloji", 84, {"Hüceyrə": 90, "Genetika": 80, "Ekologiya": 80}),
      (10, "Biyoloji", 88, {"Hüceyrə": 95, "Genetika": 85, "Ekologiya": 80}),
      (4, "Kimya", 72, {"Atom quruluşu": 85, "Kimyəvi rabitə": 65, "Reaksiyalar": 60})],
     ("sevda_e", "Sevda Əliyeva")),
    ("murad", "Murad Həsənli", CLASS_9A,
     {"age": 15, "language": "Azərbaycan dili", "internet": "Çok zayıf / Yok", "points": 30,
      "needs": ["Ücretsiz kaynak", "Okuma güçlüğü"], "goal": "Dərsləri daha yaxşı anlamaq",
      "interests": {"list": ["Müzik", "Sanat ve tasarım"], "other": "Gitara"}, "share_profile": 0},
     [(25, "Matematik", 22, {"Faizlər": 35, "Tənliklər": 20, "Həndəsə": 15, "Funksiyalar": 18}),
      (13, "Matematik", 35, {"Faizlər": 50, "Tənliklər": 30, "Həndəsə": 25, "Funksiyalar": 35}),
      (4, "Matematik", 48, {"Faizlər": 60, "Tənliklər": 45, "Həndəsə": 40, "Funksiyalar": 47})],
     ("aqil_h", "Aqil Həsənli")),
    ("elif", "Elif Kaya", CLASS_6B,
     {"age": 12, "language": "Türkçe", "internet": "Sınırlı", "points": 70,
      "needs": ["Sınav hazırlığı"], "goal": "LGS'ye hazırlanmak",
      "interests": {"list": ["Fen ve doğa", "Edebiyat ve okuma"], "other": "Hayvanlar"}},
     [(23, "Fen Bilimleri", 52, {"Madde ve Değişim": 60, "Kuvvet ve Hareket": 40, "Canlılar": 55}),
      (12, "Fen Bilimleri", 65, {"Madde ve Değişim": 75, "Kuvvet ve Hareket": 55, "Canlılar": 70}),
      (3, "Türkçe", 82, {"Okuduğunu anlama": 90, "Dil bilgisi": 75, "Yazım": 80})],
     ("ayse_k", "Ayşe Kaya")),
    ("emre", "Emre Yıldız", CLASS_6B,
     {"age": 12, "language": "Türkçe", "internet": "İyi", "points": 540,
      "needs": [], "goal": "Matematikte en iyi olmak",
      "interests": {"list": ["Matematik ve mantık", "Teknoloji ve programlama"], "other": "Robotik"}},
     [(26, "Matematik", 82, {"Kesirler": 85, "Oran-orantı": 80, "Geometri": 80}),
      (15, "Matematik", 85, {"Kesirler": 90, "Oran-orantı": 85, "Geometri": 80}),
      (5, "Matematik", 92, {"Kesirler": 95, "Oran-orantı": 90, "Geometri": 90})],
     ("hakan_y", "Hakan Yıldız")),
    ("zeynep", "Zeynep Arslan", CLASS_6B,
     {"age": 11, "language": "Türkçe", "internet": "Çok zayıf / Yok", "points": 25,
      "needs": ["Okuma güçlüğü", "Görme desteği"], "goal": "Okumayı geliştirmek",
      "interests": {"list": ["Müzik", "Sanat ve tasarım"], "other": "Resim"}},
     [(22, "Türkçe", 30, {"Okuduğunu anlama": 25, "Dil bilgisi": 35, "Yazım": 30}),
      (7, "Türkçe", 48, {"Okuduğunu anlama": 40, "Dil bilgisi": 55, "Yazım": 50}),
      (2, "Türkçe", 60, {"Okuduğunu anlama": 55, "Dil bilgisi": 65, "Yazım": 60})],
     ("fatma_a", "Fatma Arslan")),
    ("resad", "Rəşad Abbasov", GROUP_651,
     {"age": 20, "grade": "2. kurs", "degree": "Lisans", "specialty": "Kompüter elmləri",
      "language": "Azərbaycan dili", "internet": "İyi", "points": 310,
      "needs": ["Mentor desteği"], "goal": "Alqoritmlərdə güclənmək",
      "interests": {"list": ["Teknoloji ve programlama", "Girişimcilik"], "other": "Mobil oyunlar"}},
     [(27, "Bilgisayar Mühendisliği · Veri Yapıları ve Algoritmalar", 58,
       {"Massivlər": 80, "Bağlı siyahılar": 60, "Ağaclar": 45, "Qraf alqoritmləri": 40}),
      (18, "Bilgisayar Mühendisliği · Veri Yapıları ve Algoritmalar", 55,
       {"Massivlər": 80, "Bağlı siyahılar": 60, "Ağaclar": 40, "Qraf alqoritmləri": 35}),
      (4, "Bilgisayar Mühendisliği · Veri Yapıları ve Algoritmalar", 72,
       {"Massivlər": 90, "Bağlı siyahılar": 75, "Ağaclar": 65, "Qraf alqoritmləri": 55})],
     ("samir_a", "Samir Abbasov")),
    ("gunel", "Günel Nəbiyeva", GROUP_651,
     {"age": 19, "grade": "2. kurs", "degree": "Lisans", "specialty": "Kompüter elmləri",
      "language": "Azərbaycan dili", "internet": "Sınırlı", "points": 215,
      "needs": ["Ücretsiz kaynak"], "goal": "Süni intellekt sahəsində ixtisaslaşmaq",
      "interests": {"list": ["Teknoloji ve programlama", "Matematik ve mantık"], "other": ""}},
     [(21, "Bilgisayar Mühendisliği · Yapay Zekâ", 60,
       {"Axtarış alqoritmləri": 70, "Maşın öyrənməsi": 55, "Neyron şəbəkələr": 50}),
      (9, "Bilgisayar Mühendisliği · Yapay Zekâ", 80,
       {"Axtarış alqoritmləri": 85, "Maşın öyrənməsi": 80, "Neyron şəbəkələr": 70})],
     ("lale_n", "Lalə Nəbiyeva")),
    ("tural", "Tural Səfərov", GROUP_651,
     {"age": 21, "grade": "2. kurs", "degree": "Lisans", "specialty": "Kompüter elmləri",
      "language": "English", "internet": "İyi", "points": 40, "parent_consent": 0,
      "needs": [], "goal": "Kibertəhlükəsizliyə keçmək",
      "interests": {"list": ["Teknoloji ve programlama", "Spor"], "other": "Basketbol"}},
     [(24, "Bilgisayar Mühendisliği · Bilgisayar Ağları", 55,
       {"OSI modeli": 65, "TCP/IP": 55, "Marşrutlaşdırma": 45}),
      (6, "Bilgisayar Mühendisliği · Bilgisayar Ağları", 58,
       {"OSI modeli": 70, "TCP/IP": 60, "Marşrutlaşdırma": 45})],
     ("vugar_s", "Vüqar Səfərov")),
    ("leman", "Ləman Rzayeva", CLASS_BAGCA,
     {"age": 5, "language": "Azərbaycan dili", "internet": "Sınırlı", "points": 35,
      "needs": ["Okuma güçlüğü"], "goal": "Oyunla öyrənmək",
      "interests": {"list": ["Müzik", "Sanat ve tasarım"], "other": "Rəsm çəkmək"}},
     [(18, "Oyun Köşesi", 40, {"Sayalım": 40}),
      (9, "Oyun Köşesi", 60, {"Renkler": 60}),
      (2, "Oyun Köşesi", 80, {"Hayvanlar": 80})],
     ("elnur_r", "Elnur Rzayev")),
]

TEACHERS = [
    ("sabina", "Səbinə Kərimova", "Bakı 20 nömrəli məktəb", "Riyaziyyat", "Azərbaycan dili",
     [CLASS_9A]),
    ("mehmet", "Mehmet Demir", "Fatih Ortaokulu", "Fen Bilimleri", "Türkçe", [CLASS_6B]),
    ("orxan", "Dr. Orxan Əliyev", "ADA Universiteti", "Alqoritmlər", "Azərbaycan dili",
     [GROUP_651]),
]

# (ogretmen, ogrenci, tur, ders, not, yorum, gun_once)
JOURNAL = [
    ("sabina", "ayan", "mark", "Riyaziyyat", "9", "Həndəsədə nəzərəçarpacaq irəliləyiş", 5),
    ("sabina", "ayan", "note", "Riyaziyyat", "", "Sinifdə fəal iştirak edir", 2),
    ("sabina", "elvin", "mark", "Riyaziyyat", "6", "Tənliklərdə əlavə məşq lazımdır", 4),
    ("sabina", "elvin", "absent", "Riyaziyyat", "", "Dərsə gəlmədi", 9),
    ("sabina", "nermin", "mark", "Riyaziyyat", "8", "", 3),
    ("sabina", "murad", "mark", "Riyaziyyat", "4", "Oflayn paketlə evdə çalışması tövsiyə olundu", 6),
    ("sabina", "murad", "note", "Riyaziyyat", "", "İnterneti zəifdir, çap materialı verildi", 6),
    ("mehmet", "elif", "mark", "Fen Bilimleri", "8", "Deneylere ilgili", 4),
    ("mehmet", "emre", "mark", "Fen Bilimleri", "10", "Sınıfın en iyisi", 3),
    ("mehmet", "zeynep", "mark", "Fen Bilimleri", "5", "Sesli anlatım desteği faydalı oldu", 2),
    ("mehmet", "zeynep", "note", "Fen Bilimleri", "", "Büyük puntolu materyal hazırlandı", 2),
    ("orxan", "resad", "mark", "Alqoritmlər", "8", "Qraf alqoritmlərində irəliləyiş var", 3),
    ("orxan", "gunel", "mark", "Alqoritmlər", "9", "", 2),
    ("orxan", "tural", "mark", "Alqoritmlər", "6", "Laboratoriya işini gecikdirdi", 5),
    ("orxan", "tural", "absent", "Alqoritmlər", "", "", 8),
]


# Destek araclarinin ornek kullanimi: (ogrenci, tur, gun_once)
USAGE = [
    ("murad", "offline", 22), ("murad", "offline", 15), ("murad", "offline", 8),
    ("murad", "tts", 20), ("murad", "tts", 9), ("murad", "research", 11), ("murad", "a11y", 21),
    ("zeynep", "tts", 21), ("zeynep", "tts", 14), ("zeynep", "tts", 6), ("zeynep", "voice", 10),
    ("zeynep", "voice", 3), ("zeynep", "offline", 12), ("zeynep", "a11y", 21),
    ("elvin", "offline", 18), ("elvin", "research", 12), ("elvin", "research", 5),
    ("elif", "offline", 16), ("elif", "factcheck", 4), ("gunel", "research", 15),
    ("gunel", "offline", 10), ("ayan", "factcheck", 3), ("emre", "voice", 6),
    ("resad", "research", 7), ("nermin", "factcheck", 5), ("leman", "a11y", 17),
]


def _ago(days):
    return (datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")


def wipe_except_admin():
    with db._conn() as c:
        for table in ("results", "plans", "offline_packs", "requests", "insight_reports",
                      "journal", "teacher_classes", "login_fail", "ai_log", "usage",
                      "points_log", "reward_claims", "awards", "photos"):
            c.execute(f"DELETE FROM {table}")
        c.execute("DELETE FROM users WHERE role != 'Admin'")


def create_demo():
    ids = {}
    for uname, name, cls, extra, tests, _parent in STUDENTS:
        data = {"username": uname, "name": name, "role": "Öğrenci", "stage": cls["stage"],
                "institution": cls["institution"], "grade": cls["grade"],
                "group_no": cls["group_no"], "faculty": cls["faculty"] or None,
                "parent_consent": 1, **extra}
        share = data.pop("share_profile", 1)
        uid = db.add_user(data, PASSWORD)
        db.set_share(uid, bool(share))
        ids[uname] = uid
        with db._conn() as c:
            for days, subject, score, topics in tests:
                c.execute("INSERT INTO results(user_id, subject, score, topics, level, created) "
                          "VALUES(?,?,?,?,?,?)", (uid, subject, score,
                                                  json.dumps(topics, ensure_ascii=False),
                                                  "Kademeli", _ago(days)))
        # Son testin en zayif konularina gore ornek 7 gunluk plan
        last = tests[-1]
        weak = sorted(last[3], key=last[3].get)[:2]
        pid = db.save_plan(uid, last[1], {
            "neden": f"En düşük konular: {', '.join(weak)}; önce bunlar çalışılacak.",
            "gunler": [{"gun": i + 1, "baslik": (weak * 5)[i] if i < 5 else
                        ("Deneme testi" if i == 5 else "Genel tekrar"),
                        "gorevler": ["Konu özetini oku", "5 alıştırma çöz"]} for i in range(7)]})
        db.set_done(pid, list(range(1, 1 + min(6, extra.get("points", 0) // 90))))  # 7 gunden en az 1 gun kalsin
    for uname, name, inst, branch, lang, specs in TEACHERS:
        tid = db.add_user({"username": uname, "name": name, "role": "Öğretmen",
                           "institution": inst, "goal": branch, "language": lang}, PASSWORD)
        ids[uname] = tid
        for spec in specs:
            db.add_teacher_spec(tid, spec)
    for uname, name, *_rest in STUDENTS:
        p_user, p_name = _rest[-1]
        lang = next(s[3]["language"] for s in STUDENTS if s[0] == uname)
        db.add_user({"username": p_user, "name": p_name, "role": "Veli",
                     "child_id": ids[uname], "language": lang}, PASSWORD)
    with db._conn() as c:
        for tname, sname, kind, subject, value, comment, days in JOURNAL:
            c.execute("INSERT INTO journal(teacher_id, student_id, kind, subject, value, comment, "
                      "created) VALUES(?,?,?,?,?,?,?)",
                      (ids[tname], ids[sname], kind, subject, value, comment, _ago(days)))
        # Puan gecmisi: her ogrencinin puani son ~80 gune dagitilir (donem odulleri icin)
        import random as _r
        for uname, *_x in STUDENTS:
            uid = ids[uname]
            total = c.execute("SELECT points FROM users WHERE id=?", (uid,)).fetchone()[0]
            rng = _r.Random(uid)
            while total > 0:
                n = min(total, rng.choice([1, 2, 5, 5, 10, 15, 20]))
                reason = rng.choice(["test", "plan", "mentor", "lab", "factcheck", "offline"])
                c.execute("INSERT INTO points_log(user_id, n, reason, created) VALUES(?,?,?,?)",
                          (uid, n, reason, _ago(rng.randint(0, 80))))
                total -= n
        for sname, kind, days in USAGE:
            c.execute("INSERT INTO usage(user_id, kind, created) VALUES(?,?,?)",
                      (ids[sname], kind, _ago(days)))
    # Ornek avatarlar (bazi kullanicilar avatar secmis, digerleri bas harfle gorunur)
    for uname, av in [("ayan", "emoji:🦊|#7C3AED"), ("emre", "emoji:🚀|#1D4ED8"),
                      ("leman", "emoji:🐰|#EC4899"), ("nermin", "emoji:🦉|#0F766E"),
                      ("elif", "emoji:🐼|#F59E0B"), ("resad", "emoji:🎸|#334155"),
                      ("sabina", "emoji:🌟|#0F766E")]:
        db.set_avatar(ids[uname], av)
    # Ornek alinmis oduller (Emre'nin 500 puanlik promokodu canli demoda alinabilir)
    cat = {r["points"]: r for r in db.rewards()}
    for uname, pts_needed, status in [("ayan", 100, "delivered"), ("ayan", 200, "pending"),
                                      ("emre", 100, "delivered"), ("emre", 200, "delivered"),
                                      ("resad", 100, "pending"), ("gunel", 100, "pending")]:
        r = cat.get(pts_needed)
        if r:
            db.claim_reward(ids[uname], r)
            if status == "delivered":
                with db._conn() as c:
                    c.execute("UPDATE reward_claims SET status='delivered' WHERE user_id=? AND "
                              "reward_id=?", (ids[uname], r["id"]))
    return ids


def reset_demo():
    wipe_except_admin()
    return create_demo()


def has_non_admin_users():
    return any(u["role"] != "Admin" for u in db.list_users())


# Giris bilgileri tablosu (yonetim panelinde gosterilir)
def credentials():
    rows = [(s[0], s[1], "Öğrenci", s[2]["institution"]) for s in STUDENTS]
    rows += [(t_[0], t_[1], "Öğretmen", t_[2]) for t_ in TEACHERS]
    rows += [(s[5][0], s[5][1], "Veli", s[1]) for s in STUDENTS]
    return rows
