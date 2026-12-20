"""EQUAL AI - SQLite veritabani islemleri."""
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "equal_ai.db"

BADGES = [
    (10, "🌱 İlk Adım"),
    (50, "🔥 Azimli Öğrenci"),
    (100, "🧭 Bilgi Kaşifi"),
    (200, "⭐ EQUAL Yıldızı"),
]

USERNAME_RE = re.compile(r"^[a-z0-9._]{3,20}$")


def _conn():
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c


def init():
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT, role TEXT, age INTEGER, stage TEXT, grade TEXT,
                language TEXT, internet TEXT, needs TEXT, goal TEXT,
                parent_consent INTEGER DEFAULT 1, child_id INTEGER,
                points INTEGER DEFAULT 0,
                created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS results(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, subject TEXT, score REAL, topics TEXT,
                created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS plans(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, subject TEXT, plan TEXT, done TEXT DEFAULT '[]',
                created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS offline_packs(
                id TEXT PRIMARY KEY, user_id INTEGER, subject TEXT, topic TEXT,
                questions TEXT, synced INTEGER DEFAULT 0, score REAL,
                created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS requests(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, question TEXT, subject TEXT, syllabus TEXT, lang TEXT,
                status TEXT DEFAULT 'pending', answer TEXT, sources TEXT,
                attempts INTEGER DEFAULT 0, error TEXT, seen INTEGER DEFAULT 0,
                client_id TEXT UNIQUE,
                created TEXT DEFAULT CURRENT_TIMESTAMP, updated TEXT);
            CREATE TABLE IF NOT EXISTS insight_reports(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, audience TEXT, lang TEXT, report TEXT,
                created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS teacher_classes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                teacher_id INTEGER, spec TEXT,
                created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS login_fail(
                username TEXT PRIMARY KEY, fails INTEGER DEFAULT 0, locked_until REAL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS journal(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                teacher_id INTEGER, student_id INTEGER, kind TEXT, subject TEXT,
                value TEXT, comment TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS usage(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, kind TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS points_log(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, n INTEGER, reason TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS rewards(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT, partner TEXT, kind TEXT, points INTEGER, emoji TEXT,
                description TEXT, code_prefix TEXT, active INTEGER DEFAULT 1,
                created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS reward_claims(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reward_id INTEGER, user_id INTEGER, code TEXT, status TEXT, expires TEXT,
                handled_by INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP, updated TEXT,
                UNIQUE(reward_id, user_id));
            CREATE TABLE IF NOT EXISTS awards(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER, class_key TEXT, class_label TEXT, period TEXT,
                period_label TEXT, category TEXT, score REAL, approved_by INTEGER,
                created TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(class_key, period_label, category));
            CREATE TABLE IF NOT EXISTS photos(
                user_id INTEGER PRIMARY KEY, data BLOB, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS plan_research(
                plan_id INTEGER, day INTEGER, lang TEXT, content TEXT, sources TEXT,
                created TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(plan_id, day, lang));
            CREATE TABLE IF NOT EXISTS ai_cache(
                key TEXT PRIMARY KEY, data TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
            CREATE TABLE IF NOT EXISTS ai_log(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module TEXT, summary TEXT,
                created TEXT DEFAULT CURRENT_TIMESTAMP);
            """
        )
        # Eski veritabanlarina yeni sutunlari ekle (guvenli giris icin)
        cols = {r[1] for r in c.execute("PRAGMA table_info(users)")}
        for col in ("username", "pw_hash", "link_code", "interests", "institution", "faculty",
                    "specialty", "degree", "group_no", "avatar", "a11y"):
            if col not in cols:
                c.execute(f"ALTER TABLE users ADD COLUMN {col} TEXT")
        if "active" not in cols:  # yonetici hesaplari engelleyebilir
            c.execute("ALTER TABLE users ADD COLUMN active INTEGER DEFAULT 1")
        if "share_profile" not in cols:  # sinif arkadaslari bilgilerimi gorebilir mi
            c.execute("ALTER TABLE users ADD COLUMN share_profile INTEGER DEFAULT 1")
        rcols = {r[1] for r in c.execute("PRAGMA table_info(results)")}
        if "level" not in rcols:
            c.execute("ALTER TABLE results ADD COLUMN level TEXT")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_username ON users(username)")
        # Sunucu yeniden basladiysa yarida kalan arastirmalar tekrar kuyruga girer
        c.execute("UPDATE requests SET status='pending' WHERE status='working'")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_link ON users(link_code)")
    ensure_default_rewards()


# ---------- Sifreleme (sifreler asla acik metin saklanmaz) ----------
def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000).hex()
    return f"{salt}${digest}"


def check_password(password, stored):
    if not stored or "$" not in stored:
        return False
    salt = stored.split("$", 1)[0]
    return hmac.compare_digest(hash_password(password, salt), stored)


def normalize_username(u):
    return (u or "").strip().lower()


RESERVED_USERNAMES = {"admin", "administrator", "root", "yonetici", "superuser"}


def valid_username(u):
    return bool(USERNAME_RE.match(u)) and u not in RESERVED_USERNAMES


def username_taken(u):
    with _conn() as c:
        return c.execute("SELECT 1 FROM users WHERE username=?", (u,)).fetchone() is not None


def authenticate(username, password):
    with _conn() as c:
        r = c.execute("SELECT * FROM users WHERE username=?",
                      (normalize_username(username),)).fetchone()
    if not r or not password:
        return None
    # Bas/son bosluklar (telefon klavyesi, kopyala-yapistir) girisi bozmasin
    for candidate in {password, password.strip()}:
        if candidate and check_password(candidate, r["pw_hash"]):
            return _user_row(r)
    return None


# ---------- Giris kilidi: 3 hatali sifre -> o hesap 1 saat kilitlenir ----------
MAX_FAILS, LOCK_SECONDS = 3, 3600


def lock_remaining(username):
    """Kilitliyse kalan saniye, degilse 0."""
    import time
    with _conn() as c:
        r = c.execute("SELECT locked_until FROM login_fail WHERE username=?",
                      (normalize_username(username),)).fetchone()
    return max(0, int(r["locked_until"] - time.time())) if r else 0


def register_fail(username):
    """Hatali denemeyi sayar; kilitlendiyse True dondurur."""
    import time
    u = normalize_username(username)
    with _conn() as c:
        c.execute("INSERT INTO login_fail(username, fails) VALUES(?, 0) "
                  "ON CONFLICT(username) DO NOTHING", (u,))
        c.execute("UPDATE login_fail SET fails = fails + 1 WHERE username=?", (u,))
        fails = c.execute("SELECT fails FROM login_fail WHERE username=?", (u,)).fetchone()[0]
        if fails >= MAX_FAILS:
            c.execute("UPDATE login_fail SET fails=0, locked_until=? WHERE username=?",
                      (time.time() + LOCK_SECONDS, u))
            return True, 0
    return False, MAX_FAILS - fails


def reset_fails(username):
    with _conn() as c:
        c.execute("DELETE FROM login_fail WHERE username=?", (normalize_username(username),))


def locked_accounts():
    import time
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT username, locked_until FROM login_fail WHERE locked_until > ?",
            (time.time(),)).fetchall()]


def _new_link_code():
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(6))


def user_by_link_code(code):
    with _conn() as c:
        r = c.execute("SELECT * FROM users WHERE link_code=? AND role='Öğrenci'",
                      ((code or "").strip().upper(),)).fetchone()
    return _user_row(r)


# ---------- Kullanicilar ----------
def add_user(u: dict, password: str) -> int:
    link = _new_link_code() if u.get("role") == "Öğrenci" else None
    interests = json.dumps(u.get("interests") or {"list": [], "other": ""}, ensure_ascii=False)
    with _conn() as c:
        cur = c.execute(
            """INSERT INTO users(name, role, age, stage, grade, language, internet,
                                 needs, goal, parent_consent, child_id, points,
                                 username, pw_hash, link_code, interests, institution,
                                 faculty, specialty, degree, group_no)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                u.get("name"), u.get("role"), u.get("age"), u.get("stage"),
                u.get("grade"), u.get("language", "Türkçe"), u.get("internet"),
                json.dumps(u.get("needs", []), ensure_ascii=False), u.get("goal"),
                int(u.get("parent_consent", 1)), u.get("child_id"), u.get("points", 0),
                normalize_username(u.get("username")), hash_password(password.strip()), link,
                interests, u.get("institution"), u.get("faculty"), u.get("specialty"),
                u.get("degree"), u.get("group_no"),
            ),
        )
        return cur.lastrowid


def _user_row(r):
    if r is None:
        return None
    d = dict(r)
    d["needs"] = json.loads(d["needs"] or "[]")
    d["interests"] = json.loads(d.get("interests") or '{"list": [], "other": ""}')
    d.pop("pw_hash", None)  # sifre ozeti uygulamanin geri kalanina hic gitmez
    return d


def get_user(uid):
    with _conn() as c:
        return _user_row(c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone())


def list_users(role=None):
    with _conn() as c:
        if role:
            rows = c.execute("SELECT * FROM users WHERE role=? ORDER BY name", (role,)).fetchall()
        else:
            rows = c.execute("SELECT * FROM users ORDER BY name").fetchall()
        return [_user_row(r) for r in rows]


def set_interests(uid, items: list, other: str = ""):
    with _conn() as c:
        c.execute("UPDATE users SET interests=? WHERE id=?",
                  (json.dumps({"list": items, "other": other[:300]}, ensure_ascii=False), uid))


def ensure_admin(username, password):
    """Yonetici hesabi kayitla degil, secrets.toml'daki bilgilerle olusturulur.
    Sifre degistirilirse bir sonraki baslatmada guncellenir."""
    username = normalize_username(username)
    if not username or not password:
        return
    with _conn() as c:
        r = c.execute("SELECT id, role FROM users WHERE username=?", (username,)).fetchone()
        if r and r["role"] != "Admin":
            # Bu ad daha once normal bir hesapla alinmissa o hesap yeniden adlandirilir
            c.execute("UPDATE users SET username=? WHERE id=?", (f"{username}_{r['id']}", r["id"]))
            r = None
        if r and r["role"] == "Admin":
            c.execute("UPDATE users SET pw_hash=? WHERE id=?",
                      (hash_password(password.strip()), r["id"]))
        elif not r:
            c.execute("INSERT INTO users(name, role, language, username, pw_hash, needs) "
                      "VALUES(?,?,?,?,?,?)",
                      ("Yönetici", "Admin", "Türkçe", username,
                       hash_password(password.strip()), "[]"))


# ---------- Ogretmen jurnali ----------
def add_journal(teacher_id, student_id, kind, subject, value, comment):
    with _conn() as c:
        c.execute("INSERT INTO journal(teacher_id, student_id, kind, subject, value, comment) "
                  "VALUES(?,?,?,?,?,?)", (teacher_id, student_id, kind, subject, value, comment))


def journal_for(student_ids):
    ids = list(student_ids)
    if not ids:
        return []
    marks = ",".join("?" * len(ids))
    with _conn() as c:
        return [dict(r) for r in c.execute(
            f"SELECT j.*, s.name AS student, tch.name AS teacher FROM journal j "
            f"LEFT JOIN users s ON s.id=j.student_id LEFT JOIN users tch ON tch.id=j.teacher_id "
            f"WHERE j.student_id IN ({marks}) ORDER BY j.id DESC", ids).fetchall()]


def delete_journal(entry_id, teacher_id):
    with _conn() as c:
        c.execute("DELETE FROM journal WHERE id=? AND teacher_id=?", (entry_id, teacher_id))


def set_share(uid, share: bool):
    with _conn() as c:
        c.execute("UPDATE users SET share_profile=? WHERE id=?", (int(share), uid))


def update_class_info(uid, institution, grade, group_no, faculty=None, specialty=None):
    with _conn() as c:
        c.execute("UPDATE users SET institution=?, grade=?, group_no=?, faculty=COALESCE(?, faculty), "
                  "specialty=COALESCE(?, specialty) WHERE id=?",
                  (institution, grade, group_no, faculty, specialty, uid))


def assign_class(uid, stage, institution, grade, group_no, faculty=None):
    """Ogretmen bir ogrenciyi sinifa/gruba yerlestirir."""
    with _conn() as c:
        c.execute("UPDATE users SET stage=?, institution=?, grade=COALESCE(?, grade), "
                  "group_no=?, faculty=COALESCE(?, faculty) WHERE id=? AND role='Öğrenci'",
                  (stage, institution, grade, group_no, faculty, uid))


def remove_from_class(uid):
    with _conn() as c:
        c.execute("UPDATE users SET group_no=NULL, institution=NULL WHERE id=? AND role='Öğrenci'",
                  (uid,))


def teacher_specs(tid):
    with _conn() as c:
        return [(r["id"], json.loads(r["spec"])) for r in c.execute(
            "SELECT id, spec FROM teacher_classes WHERE teacher_id=? ORDER BY id", (tid,))]


def all_teacher_specs():
    with _conn() as c:
        return [(r["teacher_id"], json.loads(r["spec"])) for r in c.execute(
            "SELECT teacher_id, spec FROM teacher_classes").fetchall()]


def add_teacher_spec(tid, spec):
    with _conn() as c:
        c.execute("INSERT INTO teacher_classes(teacher_id, spec) VALUES(?,?)",
                  (tid, json.dumps(spec, ensure_ascii=False)))


def remove_teacher_spec(row_id, tid):
    with _conn() as c:
        c.execute("DELETE FROM teacher_classes WHERE id=? AND teacher_id=?", (row_id, tid))


def set_active(uid, active: bool):
    with _conn() as c:
        c.execute("UPDATE users SET active=? WHERE id=? AND role!='Admin'", (int(active), uid))


def update_profile(uid, name, grade):
    with _conn() as c:
        c.execute("UPDATE users SET name=?, grade=? WHERE id=?", (name, grade, uid))


def set_parent_link(parent_id, child_id):
    with _conn() as c:
        c.execute("UPDATE users SET child_id=? WHERE id=? AND role='Veli'", (child_id, parent_id))


def delete_user(uid):
    """Hesabi ve ona ait tum verileri kalici olarak siler (yonetici hesaplari silinemez)."""
    with _conn() as c:
        r = c.execute("SELECT role FROM users WHERE id=?", (uid,)).fetchone()
        if not r or r["role"] == "Admin":
            return False
        for table in ("results", "plans", "offline_packs", "requests", "insight_reports",
                      "usage", "points_log", "reward_claims", "awards", "photos"):
            c.execute(f"DELETE FROM {table} WHERE user_id=?", (uid,))
        c.execute("DELETE FROM plan_research WHERE plan_id NOT IN (SELECT id FROM plans)")
        c.execute("UPDATE users SET child_id=NULL WHERE child_id=?", (uid,))
        c.execute("DELETE FROM users WHERE id=?", (uid,))
        return True


def admin_exists():
    with _conn() as c:
        return c.execute("SELECT 1 FROM users WHERE role='Admin'").fetchone() is not None


def set_password(uid, password):
    with _conn() as c:
        c.execute("UPDATE users SET pw_hash=? WHERE id=?", (hash_password(password.strip()), uid))


def all_results():
    with _conn() as c:
        rows = c.execute("SELECT r.*, u.name AS student FROM results r "
                         "JOIN users u ON u.id = r.user_id ORDER BY r.id DESC").fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["topics"] = json.loads(d["topics"])
        out.append(d)
    return out


def counts():
    with _conn() as c:
        q = lambda sql: c.execute(sql).fetchone()[0]
        return {"packs": q("SELECT COUNT(*) FROM offline_packs"),
                "requests": q("SELECT COUNT(*) FROM requests"),
                "ai": q("SELECT COUNT(*) FROM ai_log")}


def set_consent(uid, value: bool):
    with _conn() as c:
        c.execute("UPDATE users SET parent_consent=? WHERE id=?", (int(value), uid))


def add_points(uid, n, reason="", daily_cap=None):
    """Puan ekler ve kaydeder. daily_cap: ayni sebepten gunde en fazla bu kadar puan
    (odul sisteminde puan 'hilesini' onlemek icin). Eklenen puani dondurur."""
    with _conn() as c:
        if daily_cap is not None:
            got = c.execute("SELECT COALESCE(SUM(n),0) FROM points_log WHERE user_id=? AND "
                            "reason=? AND date(created)=date('now')", (uid, reason)).fetchone()[0]
            n = max(0, min(n, daily_cap - got))
        if n <= 0:
            return 0
        c.execute("UPDATE users SET points = points + ? WHERE id=?", (n, uid))
        c.execute("INSERT INTO points_log(user_id, n, reason) VALUES(?,?,?)", (uid, n, reason))
    return n


def points_log(user_ids=None, since=None):
    q, args = "SELECT user_id, n, reason, created FROM points_log WHERE 1=1", []
    if since:
        q += " AND created >= ?"
        args.append(since)
    with _conn() as c:
        rows = [dict(r) for r in c.execute(q, args)]
    if user_ids is not None:
        ids = set(user_ids)
        rows = [r for r in rows if r["user_id"] in ids]
    return rows


# ---------- Odul sistemi ----------
def rewards(active_only=True):
    with _conn() as c:
        q = "SELECT * FROM rewards" + (" WHERE active=1" if active_only else "") + \
            " ORDER BY points, id"
        return [dict(r) for r in c.execute(q)]


def save_reward(r: dict, rid=None):
    cols = ("title", "partner", "kind", "points", "emoji", "description", "code_prefix", "active")
    with _conn() as c:
        if rid:
            c.execute(f"UPDATE rewards SET {', '.join(k + '=?' for k in cols)} WHERE id=?",
                      tuple(r.get(k) for k in cols) + (rid,))
            return rid
        cur = c.execute(f"INSERT INTO rewards({', '.join(cols)}) VALUES({', '.join('?' * len(cols))})",
                        tuple(r.get(k, 1 if k == "active" else None) for k in cols))
        return cur.lastrowid


def claims(user_ids=None, status=None):
    q = ("SELECT rc.*, r.title, r.partner, r.kind, r.emoji, r.points AS need, u.name AS student "
         "FROM reward_claims rc JOIN rewards r ON r.id = rc.reward_id "
         "JOIN users u ON u.id = rc.user_id WHERE 1=1")
    args = []
    if status:
        q += " AND rc.status=?"
        args.append(status)
    with _conn() as c:
        rows = [dict(r) for r in c.execute(q + " ORDER BY rc.id DESC", args)]
    if user_ids is not None:
        ids = set(user_ids)
        rows = [r for r in rows if r["user_id"] in ids]
    return rows


def claim_reward(uid, reward):
    """Puan esigine ulasan ogrenci odulu alir (her odul bir kez). Promokod hemen uretilir;
    kitap/aksesuar ogretmen onayina gider."""
    from datetime import datetime, timedelta, timezone
    with _conn() as c:
        pts = c.execute("SELECT points FROM users WHERE id=?", (uid,)).fetchone()
        if not pts or pts[0] < reward["points"]:
            return None
        if c.execute("SELECT 1 FROM reward_claims WHERE reward_id=? AND user_id=?",
                     (reward["id"], uid)).fetchone():
            return None
        code, expires, status = None, None, "pending"
        if reward["kind"] == "promo":
            code = f"{(reward.get('code_prefix') or 'EQ').upper()}-{secrets.token_hex(3).upper()}"
            expires = (datetime.now(timezone.utc) + timedelta(days=180)).strftime("%Y-%m-%d")
            status = "ready"
        c.execute("INSERT INTO reward_claims(reward_id, user_id, code, status, expires, updated) "
                  "VALUES(?,?,?,?,?,CURRENT_TIMESTAMP)", (reward["id"], uid, code, status, expires))
    return code or status


def set_claim_status(claim_id, status, handled_by):
    with _conn() as c:
        c.execute("UPDATE reward_claims SET status=?, handled_by=?, updated=CURRENT_TIMESTAMP "
                  "WHERE id=?", (status, handled_by, claim_id))


def awards(user_ids=None):
    with _conn() as c:
        rows = [dict(r) for r in c.execute(
            "SELECT a.*, u.name AS student FROM awards a JOIN users u ON u.id=a.user_id "
            "ORDER BY a.id DESC")]
    if user_ids is not None:
        ids = set(user_ids)
        rows = [r for r in rows if r["user_id"] in ids]
    return rows


def give_award(uid, class_key, class_label, period, period_label, category, score, approved_by):
    """class_key: sinifin dilden bagimsiz kimligi (str); class_label: gosterilen ad."""
    with _conn() as c:
        try:
            c.execute("INSERT INTO awards(user_id, class_key, class_label, period, period_label, "
                      "category, score, approved_by) VALUES(?,?,?,?,?,?,?,?)",
                      (uid, str(class_key), class_label, period, period_label, category, score,
                       approved_by))
            return True
        except sqlite3.IntegrityError:
            return False


DEFAULT_REWARDS = [  # metinler Turkce anahtardir (arayuzde 5 dile cevrilir)
    {"title": "EQUAL anahtarlık", "partner": "EQUAL AI", "kind": "accessory", "points": 100,
     "emoji": "🔑", "description": "Okulda öğretmenin teslim eder", "code_prefix": ""},
    {"title": "Seçtiğin bir kitap", "partner": "BookHouse (demo)", "kind": "book", "points": 200,
     "emoji": "📚", "description": "Yaşına uygun bir kitap seçersin", "code_prefix": ""},
    {"title": "EQUAL rozet ve çıkartma seti", "partner": "EQUAL AI", "kind": "accessory",
     "points": 300, "emoji": "📛", "description": "Okulda öğretmenin teslim eder",
     "code_prefix": ""},
    {"title": "Kafede %50 indirim", "partner": "Coffee Corner (demo)", "kind": "promo",
     "points": 500, "emoji": "☕", "description": "Herhangi bir içeceğe %50 indirim",
     "code_prefix": "CC50"},
    {"title": "Kitapçıda %40 indirim", "partner": "BookHouse (demo)", "kind": "promo",
     "points": 500, "emoji": "🛍️", "description": "Bir kitaba %40 indirim", "code_prefix": "BH40"},
    {"title": "Sinema biletine %30 indirim", "partner": "Star Cinema (demo)", "kind": "promo",
     "points": 750, "emoji": "🎬", "description": "Bir bilete %30 indirim", "code_prefix": "SC30"},
    {"title": "Bilim deney seti", "partner": "EQUAL AI", "kind": "accessory", "points": 1000,
     "emoji": "🔬", "description": "Evde deneyler için set", "code_prefix": ""},
]


def ensure_default_rewards():
    with _conn() as c:
        if c.execute("SELECT COUNT(*) FROM rewards").fetchone()[0]:
            return
    for r in DEFAULT_REWARDS:
        save_reward(r)


def badges(points):
    return [name for limit, name in BADGES if points >= limit]


# ---------- Test sonuclari ----------
def save_result(uid, subject, score, topics: dict, level=None):
    with _conn() as c:
        c.execute(
            "INSERT INTO results(user_id, subject, score, topics, level) VALUES(?,?,?,?,?)",
            (uid, subject, score, json.dumps(topics, ensure_ascii=False), level),
        )


def results_for(uid):
    with _conn() as c:
        rows = c.execute(
            "SELECT * FROM results WHERE user_id=? ORDER BY id DESC", (uid,)
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["topics"] = json.loads(d["topics"])
        out.append(d)
    return out


# ---------- Planlar ----------
def save_plan(uid, subject, plan: dict) -> int:
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO plans(user_id, subject, plan) VALUES(?,?,?)",
            (uid, subject, json.dumps(plan, ensure_ascii=False)),
        )
        return cur.lastrowid


def latest_plan(uid):
    with _conn() as c:
        r = c.execute(
            "SELECT * FROM plans WHERE user_id=? ORDER BY id DESC LIMIT 1", (uid,)
        ).fetchone()
    if r is None:
        return None
    d = dict(r)
    d["plan"] = json.loads(d["plan"])
    d["done"] = json.loads(d["done"])
    return d


def set_done(plan_id, done: list):
    with _conn() as c:
        c.execute("UPDATE plans SET done=? WHERE id=?", (json.dumps(done), plan_id))


# ---------- Cevrimdisi paketler ----------
def save_pack(uid, subject, topic, questions) -> str:
    pack_id = secrets.token_hex(4).upper()
    with _conn() as c:
        c.execute("INSERT INTO offline_packs(id, user_id, subject, topic, questions) "
                  "VALUES(?,?,?,?,?)",
                  (pack_id, uid, subject, topic, json.dumps(questions, ensure_ascii=False)))
    log_usage(uid, "offline")
    return pack_id


def get_pack(pack_id):
    with _conn() as c:
        r = c.execute("SELECT * FROM offline_packs WHERE id=?", (str(pack_id),)).fetchone()
    if r is None:
        return None
    d = dict(r)
    d["questions"] = json.loads(d["questions"])
    return d


def packs_for(uid):
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT id, subject, topic, synced, score, created FROM offline_packs "
            "WHERE user_id=? ORDER BY created DESC", (uid,)).fetchall()]


def mark_pack_synced(pack_id, score):
    with _conn() as c:
        c.execute("UPDATE offline_packs SET synced=1, score=? WHERE id=?", (score, pack_id))


# ---------- Arastirma kutusu (zayif internet icin asenkron istekler) ----------
def add_request(uid, question, subject, syllabus, lang, client_id=None):
    """Istek tek kucuk kayit olarak saklanir; client_id ayni istegin iki kez
    gonderilmesini engeller (zayif internette tekrar denemeler)."""
    with _conn() as c:
        if client_id:
            r = c.execute("SELECT id FROM requests WHERE client_id=?", (client_id,)).fetchone()
            if r:
                return r["id"]
        cur = c.execute(
            "INSERT INTO requests(user_id, question, subject, syllabus, lang, client_id, updated) "
            "VALUES(?,?,?,?,?,?,CURRENT_TIMESTAMP)",
            (uid, question, subject, syllabus, lang, client_id))
        rid = cur.lastrowid
    log_usage(uid, "research")
    return rid


def _req_row(r):
    d = dict(r)
    d["sources"] = json.loads(d["sources"] or "[]")
    return d


def requests_for(uid):
    with _conn() as c:
        return [_req_row(r) for r in c.execute(
            "SELECT * FROM requests WHERE user_id=? ORDER BY id DESC", (uid,)).fetchall()]


def claim_next_request():
    """Bekleyen en eski istegi 'working' yapip dondurur (tek isci)."""
    with _conn() as c:
        r = c.execute("SELECT * FROM requests WHERE status='pending' ORDER BY id LIMIT 1").fetchone()
        if not r:
            return None
        c.execute("UPDATE requests SET status='working', attempts=attempts+1, "
                  "updated=CURRENT_TIMESTAMP WHERE id=?", (r["id"],))
        return _req_row(r)


def finish_request(rid, answer, sources):
    with _conn() as c:
        c.execute("UPDATE requests SET status='done', answer=?, sources=?, error=NULL, "
                  "updated=CURRENT_TIMESTAMP WHERE id=?",
                  (answer, json.dumps(sources, ensure_ascii=False), rid))


def fail_request(rid, error):
    with _conn() as c:
        c.execute("UPDATE requests SET status='error', error=?, updated=CURRENT_TIMESTAMP "
                  "WHERE id=?", (str(error)[:300], rid))


def retry_request(rid):
    with _conn() as c:
        c.execute("UPDATE requests SET status='pending', error=NULL WHERE id=?", (rid,))


def mark_requests_seen(uid):
    with _conn() as c:
        c.execute("UPDATE requests SET seen=1 WHERE user_id=? AND status='done'", (uid,))


def unseen_answers(uid):
    with _conn() as c:
        return c.execute("SELECT COUNT(*) FROM requests WHERE user_id=? AND status='done' "
                         "AND seen=0", (uid,)).fetchone()[0]


# ---------- Yetenek / ilgi raporlari (yalnizca ogretmen ve veli gorur) ----------
def save_report(uid, audience, lang, report):
    with _conn() as c:
        c.execute("INSERT INTO insight_reports(user_id, audience, lang, report) VALUES(?,?,?,?)",
                  (uid, audience, lang, report))


def latest_report(uid, audience, lang):
    with _conn() as c:
        r = c.execute("SELECT report, created FROM insight_reports WHERE user_id=? AND "
                      "audience=? AND lang=? ORDER BY id DESC LIMIT 1",
                      (uid, audience, lang)).fetchone()
    return dict(r) if r else None


# ---------- Seffaflik kaydi ----------
def log_ai(module, summary):
    with _conn() as c:
        c.execute("INSERT INTO ai_log(module, summary) VALUES(?,?)", (module, summary))


def recent_logs(n=20):
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT module, summary, created FROM ai_log ORDER BY id DESC LIMIT ?", (n,)
        ).fetchall()]


# ---------- Ornek hesaplar ----------
SAMPLE_PASSWORD = "equal123"


def seed_demo():
    """Sunum icin hazir ornek hesaplar olusturur (sifre: equal123)."""
    pw = SAMPLE_PASSWORD
    if not username_taken("kamran"):  # universite ogrencisi ornegi
        kamran = add_user({
            "username": "kamran", "name": "Kamran Həsənov", "role": "Öğrenci", "age": 20,
            "stage": "Üniversite", "grade": "2. kurs", "language": "Azərbaycan dili",
            "internet": "İyi", "needs": ["Ücretsiz kaynak", "Mentor desteği"],
            "goal": "Bilgisayar mühendisliğinde algoritmaları güçlendirmek", "points": 40,
            "institution": "Azərbaycan Texniki Universiteti", "faculty": "Bilgisayar Mühendisliği",
            "specialty": "Kompüter elmləri", "degree": "Lisans", "group_no": "651a2",
            "interests": {"list": ["Teknoloji ve programlama", "Girişimcilik"],
                          "other": "Mobil oyun geliştirmek"},
        }, pw)
        save_result(kamran, "Bilgisayar Mühendisliği · Veri Yapıları ve Algoritmalar", 50,
                    {"Diziler": 80, "Bağlı Listeler": 60, "Ağaçlar": 35, "Graf Algoritmaları": 25},
                    "Zor")
    if not username_taken("zeynep"):  # Ayse ile ayni sinif; bilgilerini gizlemis
        zid = add_user({
            "username": "zeynep", "name": "Zeynep Arslan", "role": "Öğrenci", "age": 15,
            "stage": "Lise", "grade": "9. sınıf", "language": "Türkçe", "internet": "İyi",
            "institution": "Atatürk Anadolu Lisesi", "group_no": "A", "points": 30,
            "goal": "Sınava hazırlanmak",
            "interests": {"list": ["Spor", "Müzik"], "other": ""},
        }, pw)
        set_share(zid, False)
    if username_taken("ayse"):
        return
    ayse = add_user({
        "username": "ayse", "name": "Ayşe Yılmaz", "role": "Öğrenci", "age": 15,
        "stage": "Lise", "grade": "9. sınıf", "language": "Türkçe", "internet": "Sınırlı",
        "needs": ["Ücretsiz kaynak", "Sınav hazırlığı"],
        "goal": "Matematikte eksiklerimi kapatıp sınava hazırlanmak",
        "parent_consent": 1, "points": 65,
        "institution": "Atatürk Anadolu Lisesi", "group_no": "A",
        "interests": {"list": ["Matematik ve mantık", "Sanat ve tasarım", "Yabancı diller"],
                      "other": "Resim çizmek, satranç"},
    }, pw)
    elif_ = add_user({
        "username": "elif", "name": "Elif Kaya", "role": "Öğrenci", "age": 12,
        "stage": "Ortaokul", "grade": "6. sınıf", "language": "Azərbaycan dili",
        "internet": "Çok zayıf / Yok", "needs": ["Okuma güçlüğü"],
        "goal": "Fen derslerini daha iyi anlamak", "parent_consent": 0, "points": 20,
        "interests": {"list": ["Fen ve doğa", "Müzik"], "other": "Hayvanlar"},
    }, pw)
    mehmet = add_user({"username": "mehmet", "name": "Mehmet Demir", "role": "Öğretmen",
                       "language": "Türkçe", "goal": "Matematik",
                       "institution": "Atatürk Anadolu Lisesi"}, pw)
    # Ornek jurnal: Mehmet ogretmen 9-A sinifina ders veriyor
    add_teacher_spec(mehmet, {"stage": "Lise", "institution": "Atatürk Anadolu Lisesi",
                              "grade": "9. sınıf", "group_no": "A", "faculty": ""})
    add_journal(mehmet, ayse, "mark", "Matematik", "9", "Derse aktif katıldı")
    add_journal(mehmet, ayse, "note", "Matematik", "", "Geometride ek çalışma önerildi")
    add_user({"username": "fatma", "name": "Fatma Yılmaz", "role": "Veli",
              "language": "Türkçe", "child_id": ayse}, pw)
    save_result(ayse, "Matematik", 56,
                {"Yüzdeler": 85, "Denklemler": 45, "Geometri": 30, "Fonksiyonlar": 65}, "Orta")
    save_result(ayse, "İngilizce", 85,
                {"Kelime bilgisi": 90, "Dilbilgisi": 80, "Okuduğunu anlama": 85}, "Kademeli")
    save_result(elif_, "Fen Bilimleri", 60,
                {"Madde ve Değişim": 70, "Kuvvet ve Hareket": 50, "Canlılar": 60}, "Kolay")
    pid = save_plan(ayse, "Matematik", {
        "neden": "Geometri (%30) ve Denklemler (%45) en düşük konular olduğu için öncelik verildi.",
        "gunler": [
            {"gun": 1, "baslik": "Geometrinin temel kavramları", "gorevler": ["Nokta, doğru, düzlem tanımlarını oku", "5 kısa alıştırma çöz"]},
            {"gun": 2, "baslik": "Açılar ve şekiller", "gorevler": ["Açı türlerini öğren", "Üçgen ve dörtgen özelliklerini tekrar et"]},
            {"gun": 3, "baslik": "Geometri problemleri", "gorevler": ["8 problem çöz", "Yanlışlarını AI Mentor ile incele"]},
            {"gun": 4, "baslik": "Denklemler tekrarı", "gorevler": ["Birinci dereceden denklemler", "10 soru çöz"]},
            {"gun": 5, "baslik": "Karışık pratik", "gorevler": ["Geometri + denklem karışık 10 soru"]},
            {"gun": 6, "baslik": "Deneme testi", "gorevler": ["Seviye testini tekrar çöz"]},
            {"gun": 7, "baslik": "Sonuç analizi", "gorevler": ["Gelişimini incele", "Yeni planını oluştur"]},
        ],
    })
    set_done(pid, [1, 2])


# ---------- Destek araclarinin kullanimi (Esitlik paneli icin) ----------
USAGE_KINDS = ("offline", "tts", "research", "voice", "factcheck", "a11y", "subtitle")


def log_usage(uid, kind):
    if not uid:
        return
    with _conn() as c:
        c.execute("INSERT INTO usage(user_id, kind) VALUES(?,?)", (uid, kind))


def usage_rows(user_ids=None):
    with _conn() as c:
        rows = [dict(r) for r in c.execute("SELECT user_id, kind, created FROM usage")]
    if user_ids is not None:
        ids = set(user_ids)
        rows = [r for r in rows if r["user_id"] in ids]
    return rows


# ---------- Profil sekli / avatar ----------
# users.avatar: "photo" (fotograf yuklendi), "emoji:🦊|#7C3AED" (avatar) veya bos (bas harfler)
def set_avatar(uid, value):
    with _conn() as c:
        c.execute("UPDATE users SET avatar=? WHERE id=?", (value, uid))


def save_photo(uid, jpeg_bytes):
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO photos(user_id, data, created) "
                  "VALUES(?,?,CURRENT_TIMESTAMP)", (uid, sqlite3.Binary(jpeg_bytes)))
        c.execute("UPDATE users SET avatar='photo' WHERE id=?", (uid,))


def get_photo(uid):
    with _conn() as c:
        r = c.execute("SELECT data FROM photos WHERE user_id=?", (uid,)).fetchone()
    return bytes(r[0]) if r else None


def remove_avatar(uid):
    with _conn() as c:
        c.execute("DELETE FROM photos WHERE user_id=?", (uid,))
        c.execute("UPDATE users SET avatar=NULL WHERE id=?", (uid,))


# ---------- Plan gunu arastirmasi (bir kez arastirilir, sonra kayittan gosterilir) ----------
def get_day_research(plan_id, day, lang):
    with _conn() as c:
        r = c.execute("SELECT content, sources FROM plan_research WHERE plan_id=? AND day=? AND "
                      "lang=?", (plan_id, day, lang)).fetchone()
    return {"text": r["content"], "sources": json.loads(r["sources"] or "[]")} if r else None


def save_day_research(plan_id, day, lang, text, sources):
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO plan_research(plan_id, day, lang, content, sources) "
                  "VALUES(?,?,?,?,?)", (plan_id, day, lang, text,
                                        json.dumps(sources, ensure_ascii=False)))


# ---------- Paylasilan yapay zeka onbellegi (ders materyalleri, konu listeleri) ----------
# Ayni ders/konu/dil icin uretilen icerik tum ogrencilerle paylasilir; tekrar para harcanmaz.
def cache_get(key):
    with _conn() as c:
        r = c.execute("SELECT data FROM ai_cache WHERE key=?", (key,)).fetchone()
    return json.loads(r["data"]) if r else None


def cache_set(key, data):
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO ai_cache(key, data, created) VALUES(?,?,CURRENT_TIMESTAMP)",
                  (key, json.dumps(data, ensure_ascii=False)))


def cache_delete(key):
    with _conn() as c:
        c.execute("DELETE FROM ai_cache WHERE key=?", (key,))


# ---------- Erisilebilirlik ayarlari (kullanici kapatana kadar her giriste gecerli) ----------
def set_a11y(uid, prefs: dict):
    with _conn() as c:
        c.execute("UPDATE users SET a11y=? WHERE id=?", (json.dumps(prefs), uid))
