import time

import streamlit as st

from datetime import datetime, timedelta, timezone

from core import ai, avatar, classes, db, demo, equity, ui
from core.i18n import AI_LANG, ai_lang, code_for_ai_lang, grade_label, t
from core.subjects import INTERESTS, OTHER, UNIVERSITY

uid = st.session_state.get("uid")
user = db.get_user(uid) if uid else None

STAGES = ["Okul öncesi", "İlkokul", "Ortaokul", "Lise", "Üniversite", "Yetişkin"]
LEARN_LANGS = list(AI_LANG.values())
INTERNET = ["İyi", "Sınırlı", "Çok zayıf / Yok"]
NEEDS = ["Ücretsiz kaynak", "Sınav hazırlığı", "Görme desteği", "İşitme desteği",
         "Okuma güçlüğü", "Mentor desteği"]
ROLES = ["Öğrenci", "Öğretmen", "Veli"]
AGE_DEFAULT = {"Okul öncesi": 5, "İlkokul": 8, "Ortaokul": 12, "Lise": 15, "Üniversite": 20,
               "Yetişkin": 30}
SCHOOL_GRADES = {"İlkokul": range(1, 5), "Ortaokul": range(5, 9), "Lise": range(9, 13)}
PRESCHOOL_GROUPS = ["Küçük grup (3-4 yaş)", "Orta grup (4-5 yaş)", "Büyük grup (5-6 yaş)",
                    "Hazırlık grubu (6 yaş)"]
DEGREES = {"Lisans": 6, "Yüksek lisans": 2, "Doktora": 4}  # derece -> en fazla kurs
GOAL_DEFAULT = {"Okul öncesi": "Oyunla öğrenmek", "İlkokul": "Derslerimde başarılı olmak",
                "Ortaokul": "Sınava hazırlanmak", "Lise": "Sınava hazırlanmak",
                "Üniversite": "Derslerimde başarılı olmak",
                "Yetişkin": "Yeni beceriler öğrenmek"}


def render_credentials():
    rows = demo.credentials()
    st.dataframe([{t("Kullanıcı adı"): u, t("Ad Soyad"): n, t("Rol"): t(r), t("Okul"): o}
                  for u, n, r, o in rows], hide_index=True, width="stretch")


def login(u):
    """Oturumu baslatir; onceki kullaniciya ait gecici verileri temizler."""
    for k in ("chat", "analysis", "test", "test_result", "material", "pack", "lesson", "audio"):
        st.session_state.pop(k, None)
    st.session_state["uid"] = u["id"]
    st.session_state["login_fails"] = 0
    if u.get("language"):
        st.session_state["pending_lang"] = code_for_ai_lang(u["language"])
    st.rerun()


# ------------------------------------------------------------------ Giris
if user is None:
    # ---- Giris sayfasi: "Her yol buraya cikar" - okul defteri kagidi uzerinde dort farkli
    # yol (dort persona) ortadaki giris kartinda birlesir.
    INK, GRAPHITE, RED, MARKER, PAPER, GRID = "#1F3A93", "#3B4252", "#E5484D", "#FFE566", "#FBFCFF", "#E3EBF7"
    st.markdown(f"""<style>
.eq-land {{ text-align:center; max-width:980px; margin:0 auto; }}
.eq-land h1 {{ font-family:'Rubik','Trebuchet MS',sans-serif; font-weight:700; color:#111827;
  font-size:clamp(2rem,4.2vw,3.2rem); line-height:1.12; margin:.2em 0 .3em; }}
.eq-land .sub {{ color:{GRAPHITE}; font-size:1.12rem; max-width:46ch; margin:0 auto 14px; }}
.eq-mark {{ display:inline-block; margin:4px 5px; padding:3px 10px; color:#374151; font-size:.9rem;
  background:#fff; border:1px solid #E6E9F2; border-radius:999px; }}
.st-key-eq_login {{ background:#fff; border:1px solid #E6E9F2; border-radius:14px; padding:26px 24px 14px; }}
.eq-rule {{ max-width:760px; margin:0 auto; text-align:left; }}
.eq-rule .row {{ display:grid; grid-template-columns:52px 1fr; gap:14px; align-items:start;
  padding:16px 0; border-bottom:1px solid #E6E9F2; }}
.eq-rule .ic {{ font-size:1.5rem; text-align:center; }}
.eq-rule b {{ font-family:'Rubik','Trebuchet MS',sans-serif; color:#111827; font-size:1.12rem; }}
.eq-rule p {{ margin:2px 0 0; color:{GRAPHITE}; }}
</style>""", unsafe_allow_html=True)

    def wrap(text, n=18):
        words, lines, cur = text.split(), [], ""
        for w in words:
            if len(cur) + len(w) + 1 > n and cur:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        return lines + [cur] if cur else lines

    personas = [("🏡", "Köydeki öğrenci", "Zayıf internet, sınırlı kaynak"),
                ("🧒", "Özel desteğe ihtiyacı olan çocuk", "Farklı öğrenme ihtiyacı"),
                ("🎓", "Üniversiteye hazırlanan genç", "Özel ders imkânı yok"),
                ("👩‍🏫", "Öğretmen", "Bireysel ilgiye zaman yok")]
    svg = []
    for i, (icon, title, desc) in enumerate(personas):
        x = 125 + i * 250
        svg.append(f'<path d="M{x} 182 C{x} 262, 500 236, 500 318" fill="none" stroke="#C7CFE3" '
                   f'stroke-width="2" stroke-dasharray="5 7" stroke-linecap="round"/>')
        svg.append(f'<circle cx="{x}" cy="46" r="34" fill="#fff" stroke="#D5DCEC" stroke-width="1.5"/>'
                   f'<text x="{x}" y="58" font-size="32" text-anchor="middle">{icon}</text>')
        for j, line in enumerate(wrap(t(title))):
            svg.append(f'<text x="{x}" y="{104 + j * 19}" text-anchor="middle" font-size="16" '
                       f'font-weight="600" fill="#111827">{ui.esc(line)}</text>')
        svg.append(f'<text x="{x}" y="{104 + len(wrap(t(title))) * 19 + 8}" text-anchor="middle" '
                   f'font-size="13.5" fill="{GRAPHITE}">{ui.esc(t(desc))}</text>')
    svg.append(f'<circle cx="500" cy="318" r="6" fill="{INK}"/>')
    marks = "".join(f'<span class="eq-mark">{ui.esc(t(m))}</span>' for m in
                    ["🌐 5 dil", "📶 Zayıf internette de çalışır", "🧠 Kişiye özel yapay zekâ",
                     "⚖️ Adil ve şeffaf"])
    st.markdown(f"""<div class="eq-land">
<h1>{ui.esc(t("Her çocuğun yolu farklı."))}<br>{ui.esc(t("Fırsatı aynı olmalı."))}</h1>
<p class="sub">{ui.esc(t("Eğitim fırsatlarını herkes için erişilebilir kılan yapay zekâ ekosistemi"))}</p>
<div>{marks}</div>
<svg viewBox="0 0 1000 330" width="100%" role="img" aria-label="{ui.esc(t("Dört farklı öğrenci yolu tek platformda birleşiyor"))}"
 style="font-family:'Rubik','Trebuchet MS',sans-serif;margin-top:10px">{"".join(svg)}</svg>
</div>""", unsafe_allow_html=True)

    if "pending_ask" in st.session_state:
        st.info(t("Çevrimdışı yazdığın soruyu göndermek için giriş yap."))
    # ---- Giris / kayit (yollarin birlestigi yer): ust kisimda iki buyuk mod dugmesi
    st.session_state.setdefault("auth_mode", "login")
    auth_mode = st.session_state["auth_mode"]
    _l, mid, _r = st.columns([1, 3, 1])
    with mid:
        sw = st.container(key="eq_auth_switch")
        s1, s2 = sw.columns(2)
        if s1.button(t("Giriş yap"), key="auth_login", width="stretch", icon=":material/login:",
                     type="primary" if auth_mode == "login" else "secondary"):
            st.session_state["auth_mode"] = "login"
            st.rerun()
        if s2.button(t("Yeni profil oluştur"), key="auth_reg", width="stretch", icon=":material/person_add:",
                     type="primary" if auth_mode == "register" else "secondary"):
            st.session_state["auth_mode"] = "register"
            st.rerun()
        login_box = st.container(key="eq_login")
    st.markdown(f"""<style>
.st-key-eq_auth_switch {{ background:#fff; border-radius:12px; padding:5px; border:1px solid #E6E9F2;
  margin-bottom:20px; }}
.st-key-eq_auth_switch button {{ border-radius:9px !important; min-height:42px; }}
.st-key-eq_auth_switch button[kind="secondary"] {{ border:0 !important; background:transparent !important;
  box-shadow:none !important; }}
.eq-auth-art {{ background:{INK}; color:#fff; border-radius:12px;
  padding:24px 22px; min-height:300px; position:relative; overflow:hidden; }}
.eq-auth-art .owl {{ font-size:2.6rem; display:inline-block; position:relative; z-index:1; }}
.eq-auth-art h2 {{ color:#fff !important; font-family:'Rubik','Trebuchet MS',sans-serif; margin:8px 0 4px;
  font-size:1.45rem; font-weight:600; position:relative; z-index:1; }}
.eq-auth-art p, .eq-auth-art li {{ color:rgba(255,255,255,.92); position:relative; z-index:1; }}
.eq-auth-art ul {{ padding-left:0; list-style:none; margin-top:14px; }}
.eq-auth-art li {{ margin:8px 0; }}
.eq-step {{ display:flex; align-items:center; gap:12px; margin:18px 0 8px; }}
.eq-step .n {{ width:30px; height:30px; border-radius:50%; display:inline-flex; align-items:center;
  justify-content:center; font-weight:600; font-size:.9rem; color:{INK};
  background:#EEF2FF; flex-shrink:0; }}
.eq-step b {{ font-family:'Rubik','Trebuchet MS',sans-serif; font-size:1.1rem; color:#111827; font-weight:600; }}
.eq-step span.h {{ color:#6B7280; font-size:.9rem; }}
.st-key-role_stu button, .st-key-role_tea button, .st-key-role_par button {{ min-height:104px;
  border-radius:12px !important; white-space:normal; border:1px solid #E6E9F2 !important; }}
.st-key-role_stu button p, .st-key-role_tea button p, .st-key-role_par button p {{ font-size:1.05rem !important;
  line-height:1.35; white-space:normal !important; overflow:visible !important; text-overflow:clip !important; }}
.st-key-role_stu button div, .st-key-role_tea button div, .st-key-role_par button div {{ overflow:visible !important; }}
.st-key-role_stu button, .st-key-role_tea button, .st-key-role_par button {{ background:#fff !important; color:#374151 !important;
  transition: border-color .18s ease, background .18s ease, transform .18s ease, box-shadow .18s ease; }}
.st-key-role_stu button:hover, .st-key-role_tea button:hover, .st-key-role_par button:hover {{
  border-color:#93A8E4 !important; transform: translateY(-2px); box-shadow:0 6px 16px rgba(31,58,147,.08); }}
.stMain .st-key-role_stu button[kind="primary"], .stMain .st-key-role_tea button[kind="primary"], .stMain .st-key-role_par button[kind="primary"] {{
  background:#E8EEFC !important; border:2px solid #1F3A93 !important; color:#1F3A93 !important;
  box-shadow: 0 0 0 4px rgba(31,58,147,.08) !important; }}
.stMain .st-key-role_stu button *, .stMain .st-key-role_tea button *, .stMain .st-key-role_par button * {{ color: inherit !important; }}
.stMain .st-key-role_stu button [data-testid="stIconMaterial"], .stMain .st-key-role_tea button [data-testid="stIconMaterial"],
.stMain .st-key-role_par button [data-testid="stIconMaterial"] {{ font-size: 1.6rem; color:#1F3A93 !important; }}
.eq-auth-art .eq-art {{ display:block; margin:-6px 0 6px -10px; }}
.eq-auth-art li {{ display:flex; align-items:center; gap:10px; }}
.eq-auth-art li .eq-ic {{ font-size:20px; color:#93C5FD; }}
@media (max-width: 640px) {{ .eq-auth-art {{ min-height:auto; padding:16px 18px; }}
  .eq-auth-art ul {{ display:none; }} .eq-auth-art .owl {{ font-size:2.6rem; }}
  .eq-auth-art h2 {{ font-size:1.35rem; }} }}
</style>""", unsafe_allow_html=True)


    def step(n, title, hint="", color="#7C3AED"):
        st.markdown(f'<div class="eq-step" style="--c:{color}"><span class="n">{n}</span><div><b>'
                    f'{ui.esc(title)}</b><br><span class="h">{ui.esc(hint)}</span></div></div>',
                    unsafe_allow_html=True)


    with login_box:
        # ---------------- Giris (kullanici adi + sifre)
        if auth_mode == "login":
            art, frm = st.columns([1, 1.25], gap="medium")
            from core import art as _art
            perks = "".join(f'<li><span class="eq-ic">{ic}</span>{ui.esc(ui.plain(t(x)))}</li>' for ic, x in
                            [("target", "🎯 Kaldığın yerden devam et"),
                             ("redeem", "🎁 Puanların ve ödüllerin seni bekliyor"),
                             ("signal_cellular_alt", "📶 Zayıf internette de çalışır")])
            art.markdown(f'<div class="eq-auth-art">{_art.svg("login", 210, 121)}'
                         f'<h2>{ui.esc(t("Tekrar hoş geldin!"))}</h2>'
                         f'<p>{ui.esc(t("Kullanıcı adınla ve şifrenle giriş yap."))}</p>'
                         f'<ul>{perks}</ul></div>', unsafe_allow_html=True)
            with frm, st.form("login_form", border=False):
                st.markdown(f"### {t('Giriş yap')}")
                username = st.text_input(t("Kullanıcı adı"), autocomplete="username")
                password = st.text_input(t("Şifre"), type="password",
                                         autocomplete="current-password")
                submitted = st.form_submit_button(t("Giriş yap"), type="primary", width="stretch")
            if frm.button(t("Hesabın yok mu? Yeni profil oluştur"), key="to_reg", type="tertiary"):
                st.session_state["auth_mode"] = "register"
                st.rerun()
            if submitted and (not username.strip() or not password):
                st.warning(t("Lütfen kullanıcı adı ve şifreyi yazın."))
            elif submitted:
                remaining = db.lock_remaining(username)
                if remaining:
                    st.error(t("Bu hesap 3 hatalı şifre denemesi nedeniyle 1 saatliğine kilitlendi. "
                               "Kalan süre: {m} dakika.", m=remaining // 60 + 1))
                else:
                    u = db.authenticate(username, password)
                    if u and u.get("active", 1) == 0:
                        st.error(t("Hesabınız yönetici tarafından engellendi. Lütfen okulunuzla "
                                   "iletişime geçin."))
                        st.stop()
                    if u:
                        db.reset_fails(username)
                        login(u)
                    locked_now, left = db.register_fail(username)  # kaba kuvvete karsi
                    if locked_now:
                        st.error(t("Bu hesap 3 hatalı şifre denemesi nedeniyle 1 saatliğine "
                                   "kilitlendi. Kalan süre: {m} dakika.", m=60))
                    elif db.normalize_username(username) in db.RESERVED_USERNAMES and \
                            not db.admin_exists():
                        st.error(t("Yönetici hesabı henüz etkin değil: .streamlit/secrets.toml "
                                   "dosyasına ADMIN_USERNAME ve ADMIN_PASSWORD satırlarını ekleyin, "
                                   "kaydedin ve platformu yeniden başlatın (terminalde Ctrl+C, sonra "
                                   "tekrar çalıştırın)."))
                    else:
                        st.error(t("Kullanıcı adı veya şifre hatalı.") + " " +
                                 t("Kalan deneme hakkı: {n}", n=left))
                        st.info(t("İpucu: Girişte **Ad Soyad** değil, kayıt olurken seçtiğiniz "
                                  "**kullanıcı adını** yazın. Şifre büyük/küçük "
                                  "harfe duyarlıdır."))

            with st.expander("🧪 " + t("Sunum için örnek hesaplar")):
                st.caption(t("Sunum için hazır öğrenci, öğretmen ve veli hesapları oluşturur."))
                if st.button(t("📦 Örnek hesapları yükle")):
                    if demo.has_non_admin_users():
                        st.info(t("Platformda zaten kullanıcılar var. Demo verisini yeniden kurmak için "
                                  "Yönetim Paneli'ni kullanın."))
                    else:
                        demo.create_demo()
                        st.session_state["seeded"] = True
                if st.session_state.get("seeded"):
                    st.success(t("Demo hesaplar hazır. Tüm şifreler: equal123"))
                    render_credentials()

        # ---------------- Yeni profil
        else:
            # Form yerine normal alanlar: secime gore (okul / universite) alanlar aninda degisir
            def pick(label, keys, key, index=0, col=st, fmt=t):
                labels = [fmt(k) for k in keys]
                return keys[labels.index(col.selectbox(label, labels, index=index, key=key))]

            step(1, t("Sen kimsin?"), t("Rolünü seç; formdaki alanlar buna göre değişir."), "#7C3AED")
            role = st.session_state.get("reg_role", "Öğrenci")
            role_cards = [("Öğrenci", ":material/backpack:", "Test, plan, mentor ve oyunlar", "role_stu"),
                          ("Öğretmen", ":material/co_present:", "Sınıf jurnali ve AI ders planı", "role_tea"),
                          ("Veli", ":material/family_restroom:", "Çocuğunun gelişimini takip et", "role_par")]
            for col, (r, icon, hint, key) in zip(st.columns(3), role_cards):
                mark = ":material/check_circle: " if r == role else ""
                if col.button(f"{icon}  \n**{mark}{t(r)}**  \n{t(hint)}", key=key, width="stretch",
                              type="primary" if r == role else "secondary"):
                    st.session_state["reg_role"] = r
                    st.rerun()
            data = {"role": role}
            code = None
            missing = []  # zorunlu ama bos birakilan alanlar

            step(2, t("Hesabın"), t("Girişte kullanıcı adını ve şifreni kullanacaksın."), "#EC4899")
            with st.container(border=True):
                name = st.text_input(t("Ad Soyad"), key="reg_name")
                username = st.text_input(t("Kullanıcı adı"), autocomplete="username", key="reg_user",
                                         help=t("Küçük İngilizce harf (a-z), rakam, nokta ve alt "
                                                "çizgi; 3-20 karakter"))
                c1, c2 = st.columns(2)
                pw1 = c1.text_input(t("Şifre"), type="password", help=t("En az 6 karakter"),
                                    autocomplete="new-password", key="reg_pw1")
                pw2 = c2.text_input(t("Şifre (tekrar)"), type="password",
                                    autocomplete="new-password", key="reg_pw2")

            if role == "Öğrenci":
                step(3, t("Eğitim bilgileri"), t("Okulunu veya üniversiteni seç; sınıfını otomatik buluruz."),
                     "#38BDF8")
                with st.container(border=True):
                    c1, c2 = st.columns(2)
                    stage = pick(t("Eğitim kademesi"), STAGES, "reg_stage", index=3, col=c1)
                    data["stage"] = stage
                    data["age"] = c2.number_input(t("Yaş"), 3, 99, AGE_DEFAULT[stage],
                                                  key=f"reg_age_{stage}")
                    if stage == "Okul öncesi":
                        data["institution"] = classes.suggest(
                            t("Anaokulu / kurum adı"), classes.institutions("school"), "reg_inst_pre",
                            col=c1)
                        data["grade"] = pick(t("Grup"), PRESCHOOL_GROUPS, "reg_pre_group", col=c2)
                        data["group_no"] = ""
                    elif stage in SCHOOL_GRADES:
                        data["institution"] = classes.suggest(
                            t("Okul adı"), classes.institutions("school"), "reg_school", col=c1,
                            help=t("Listede okulun varsa onu seç; yoksa adını yaz."))
                        grades = SCHOOL_GRADES[stage]
                        data["grade"] = pick(t("Sınıf"), [f"{g}. sınıf" for g in grades],
                                             "reg_grade_" + stage, col=c2, fmt=grade_label)
                        data["group_no"] = classes.suggest(
                            t("Şube (isteğe bağlı)"),
                            classes.sections(data["institution"], data["grade"]), "reg_section",
                            col=c1)
                        if not data["institution"].strip():
                            missing.append(t("Okul adı"))
                    elif stage == "Üniversite":
                        data["institution"] = classes.suggest(
                            t("Üniversite adı"), classes.institutions("uni"), "reg_uni", col=c1,
                            help=t("Listede üniversiten varsa onu seç; yoksa adını yaz."))
                        # Bilinen bolumler (cevirili) + daha once yazilmis ozel bolumler
                        fac_labels = {t(f): f for f in UNIVERSITY}
                        fac_label = classes.suggest(
                            t("Fakülte / Bölüm"),
                            list(fac_labels) + classes.custom_faculties(UNIVERSITY), "reg_fac", col=c2)
                        fac = fac_labels.get(fac_label, fac_label)
                        data["faculty"] = fac
                        data["specialty"] = classes.suggest(
                            t("İxtisas / program"),
                            classes.uni_values("specialty", data["institution"], fac or None), "reg_spec",
                            col=c1)
                        degree = pick(t("Derece"), list(DEGREES), "reg_degree", col=c2)
                        data["degree"] = degree
                        data["grade"] = pick(t("Kurs"),
                                             [f"{k}. kurs" for k in range(1, DEGREES[degree] + 1)],
                                             "reg_course_" + degree, col=c1, fmt=grade_label)
                        data["group_no"] = classes.suggest(
                            t("Grup numarası"), classes.uni_values("group_no", data["institution"]),
                            "reg_group", col=c2,
                            help=t("Grup arkadaşların kayıt olduysa numaran listede çıkar; aynı "
                                   "numarayı seçersen aynı sınıfa yerleşirsin."))
                        for label, val in ((t("Üniversite adı"), data["institution"]),
                                           (t("Fakülte / Bölüm"), fac)):
                            if not (val or "").strip():
                                missing.append(label)
                    else:  # Yetiskin
                        data["specialty"] = c1.text_input(t("Meslek / çalıştığın alan"),
                                                          key="reg_job")
                        data["institution"] = c2.text_input(t("Kurum (isteğe bağlı)"), key="reg_org")
                        data["grade"] = "Yetişkin"
                        data["group_no"] = ""

                step(4, t("Öğrenme tercihleri"), t("Yapay zekâ seni bu bilgilere göre destekler."),
                     "#FFC53D")
                with st.container(border=True):
                    c1, c2 = st.columns(2)
                    data["language"] = c1.selectbox(t("Öğrenme dili"), LEARN_LANGS,
                                                    index=LEARN_LANGS.index(ai_lang()), key="reg_lang")
                    data["internet"] = pick(t("İnternet erişimi"), INTERNET, "reg_net", col=c2)
                    need_labels = [t(x) for x in NEEDS]
                    data["needs"] = [NEEDS[need_labels.index(x)] for x in
                                     st.multiselect(t("Öğrenme ihtiyaçları"), need_labels, placeholder=t("Seçin..."),
                                                    key="reg_needs")]
                    data["goal"] = st.text_input(t("Hedefin ne?"), t(GOAL_DEFAULT[stage]),
                                                 key=f"reg_goal_{stage}")
                    int_labels = [t(x) for x in INTERESTS]
                    chosen = st.multiselect(t("İlgi alanların"), int_labels, placeholder=t("Seçin..."), key="reg_int",
                                            help=t("İlgi alanların öğretmen ve velinin seni daha "
                                                   "iyi desteklemesine yardımcı olur."))
                    other = st.text_input(t("Başka ilgi alanların / hobilerin"), key="reg_int_other")
                    data["interests"] = {"list": [INTERESTS[int_labels.index(x)] for x in chosen],
                                         "other": other.strip()[:300]}
                    data["parent_consent"] = st.checkbox(
                        t("Velim gelişimimi görebilir (veli izni)"),
                        value=stage not in ("Üniversite", "Yetişkin"), key=f"reg_consent_{stage}")
            elif role == "Veli":
                step(3, t("Çocuğunla bağlantı"), t("Kodu çocuğunun ana sayfasında bulabilirsin."),
                     "#38BDF8")
                with st.container(border=True):
                    code = st.text_input(t("Çocuğunuzun veli bağlantı kodu"), key="reg_code",
                                         help=t("Kod, öğrencinin ana sayfasında görünür."))
                    data["language"] = ai_lang()
            else:
                step(3, t("Eğitim bilgileri"), t("Ders verdiğin okul ve sınıflar."), "#38BDF8")
                with st.container(border=True):
                    c1, c2 = st.columns(2)
                    data["institution"] = classes.suggest(
                        t("Okul / kurum adı"),
                        classes.institutions("school") + classes.institutions("uni"), "reg_t_inst",
                        col=c1)
                    data["goal"] = c2.text_input(t("Branşınız"), t("Matematik"), key="reg_t_branch")
                    data["grade"] = st.text_input(t("Ders verdiğiniz sınıflar (isteğe bağlı)"),
                                                  key="reg_t_grades")
                    data["language"] = ai_lang()

            ready_n = sum([bool(name.strip()), bool(username.strip()), len(pw1) >= 6,
                           bool(pw1) and pw1 == pw2])
            step("✓" if ready_n == 4 else "🚀", t("Hazırsın!") if ready_n == 4 else t("Neredeyse hazır"),
                 t("Hesap bilgileri: {n}/4 tamam", n=ready_n), "#10B981")
            st.progress(min(1.0, ready_n / 4))
            if st.button(t("Profili oluştur"), type="primary", key="reg_submit", width="stretch"):
                uname = db.normalize_username(username)
                child = db.user_by_link_code(code) if role == "Veli" else None
                errors = []
                if not name.strip():
                    errors.append(t("Lütfen adınızı yazın."))
                if not db.valid_username(uname):
                    errors.append(t("Kullanıcı adı geçersiz.") + " " +
                                  t("Küçük İngilizce harf (a-z), rakam, nokta ve alt çizgi; 3-20 karakter"))
                elif db.username_taken(uname):
                    errors.append(t("Bu kullanıcı adı zaten alınmış."))
                if len(pw1.strip()) < 6:
                    errors.append(t("Şifre en az 6 karakter olmalı."))
                elif pw1.strip() != pw2.strip():
                    errors.append(t("Şifreler eşleşmiyor."))
                if role == "Veli" and not child:
                    errors.append(t("Bağlantı kodu geçersiz."))
                for m in missing:
                    errors.append(t("Lütfen bu alanı doldurun: {field}", field=m))
                if errors:
                    for e in errors:
                        st.error(e)
                else:
                    data = {k: (v.strip() if isinstance(v, str) else v) for k, v in data.items()}
                    data["name"] = name.strip()
                    data["username"] = uname
                    if child:
                        data["child_id"] = child["id"]
                    new_id = db.add_user(data, pw1)
                    for k in [k for k in st.session_state if str(k).startswith("reg_")]:
                        del st.session_state[k]  # sifreler oturumda kalmasin
                    st.session_state["just_registered"] = uname
                    login(db.get_user(new_id))
            if st.button(t("Zaten hesabın var mı? Giriş yap"), key="to_login", type="tertiary"):
                st.session_state["auth_mode"] = "login"
                st.rerun()

    # ---- Uc cozum: defter satirlari gibi (kart yigini yerine)
    st.write("")
    rows = [("🌍", "Engelsiz Erişim", "Çeviri, sesli anlatım, görsel açıklama ve internetsiz ders paketleri."),
            ("🗺️", "Kişisel Öğrenme Yolu", "Kolaydan zora 20 soruluk test, kişisel plan ve AI mentor."),
            ("🤝", "Güçlü Ekosistem", "Öğretmen jurnali, veli paneli ve yapay zekâ gelişim raporları.")]
    intro = t("Hepsinin ortak sorunu: **kaliteli eğitime eşit erişim.** EQUAL AI tek platformda üç "
              "çözüm sunar: **Engelsiz Erişim**, **Kişisel Öğrenme Yolu** ve **Güçlü Ekosistem**.")
    _a, mid2, _b = st.columns([1, 3, 1])
    mid2.markdown(intro)
    st.markdown('<div class="eq-rule">' + "".join(
        f'<div class="row"><div class="ic">{icon}</div><div><b>{ui.esc(t(title))}</b>'
        f'<p>{ui.esc(t(desc))}</p></div></div>' for icon, title, desc in rows) + "</div>",
        unsafe_allow_html=True)
    st.stop()

# ------------------------------------------------------------------ Panel
first = user["name"].split()[0]
ready = db.unseen_answers(user["id"])


def rw_label(a):
    from core import rewards as rw
    return rw.category_label(a["category"], a["period"])
if st.session_state.get("just_registered") == user.get("username"):
    st.success(t("✅ Hesabın oluşturuldu! Kullanıcı adın: **@{username}**. Sonraki girişlerde "
                 "bu kullanıcı adını ve şifreni kullan.", username=user["username"]))

# ========================= OGRENCI: oyunlastirilmis, renkli =========================
if user["role"] == "Öğrenci":
    results = db.results_for(user["id"])
    plan = db.latest_plan(user["id"])
    lvl, cur, need, left = ui.level_info(user["points"])
    days = ui.streak([r["created"] for r in results] + [q["created"] for q in db.requests_for(user["id"])])
    badges = db.badges(user["points"])
    bar = (f'<div class="eq-bar"><div style="width:{int(100 * cur / max(need, 1))}%"></div></div>'
           f'<p style="margin-top:6px">{ui.esc(t("Sonraki seviyeye {n} puan kaldı", n=left))}</p>')
    ui.hero(t("Merhaba, {name} 👋", name=first), t("Bugün yeni bir şey öğrenmeye hazır mısın?"),
            avatar.html(user, 80),
            pills=[t("🏆 Seviye {n}", n=lvl), t("⭐ {n} EQUAL Puan", n=user["points"]),
                   t("🔥 {n} gün seri", n=days)] + [t(b) for b in badges[-2:]] +
                  [f"{t(rw_label(a))} · {a['period_label']}" for a in db.awards([user["id"]])[:2]],
            extra=bar)
    if ready:
        st.success(t("📨 {n} araştırma cevabın hazır!", n=ready))
        st.page_link("views/ask.py", label=t("Araştırma Kutusu"), icon=":material/arrow_forward:")

    # Gunun gorevi
    todo = None
    if plan:
        todo = next((d for d in plan["plan"].get("gunler", []) if d.get("gun") not in plan["done"]), None)
    with st.container():
        if todo:
            msg = t("Planındaki {n}. gün: {title}", n=todo.get("gun"), title=todo.get("baslik", ""))
            page, link = "views/plan.py", t("Görevi yap (+5 puan)")
        elif not results:
            msg, page, link = t("İlk seviye testini çöz ve yolculuğuna başla!"), "views/test.py", t("Teste başla")
        else:
            msg, page, link = t("Yeni bir test çöz ve puan topla!"), "views/test.py", t("Teste başla")
        mc1, mc2 = st.columns(2)
        with mc1:
            st.markdown(f'<div class="eq-mission"><b>{ui.esc(t("Günün görevi"))}</b><br>{ui.esc(msg)}</div>',
                        unsafe_allow_html=True)
            st.page_link(page, label=ui.plain(link), icon=":material/arrow_forward:")
        with mc2:
            from core import rewards as rw
            claimed = {c["reward_id"] for c in db.claims([user["id"]])}
            catalog = db.rewards()
            ready_r = [r for r in catalog if r["id"] not in claimed and user["points"] >= r["points"]]
            nr = rw.next_reward(user["points"], catalog, claimed)
            if ready_r:
                rmsg = t("{n} ödül seni bekliyor! İlki: {emoji} {title}", n=len(ready_r),
                         emoji=ready_r[0]["emoji"], title=t(ready_r[0]["title"]))
            elif nr:
                rmsg = t("Sonraki ödül: {emoji} {title} — {n} puan kaldı", emoji=nr["emoji"],
                         title=t(nr["title"]), n=nr["points"] - user["points"])
            else:
                rmsg = t("Tüm ödülleri aldın! 🎉")
            st.markdown(f'<div class="eq-mission"><b>{ui.esc(t("Ödüller"))}</b><br>{ui.esc(ui.plain(rmsg))}</div>',
                        unsafe_allow_html=True)
            st.page_link("views/rewards.py", label=t("Ödüllerimi aç"), icon=":material/arrow_forward:")

    st.write("")
    ui.tiles([("📝", t("Seviye Testi"), t("20 soru, kolaydan zora"), "views/test.py", t("Başla")),
              ("🗺️", t("Öğrenme Planım"), t("Sana özel 7 günlük yol"), "views/plan.py", t("Aç")),
              ("🤖", t("AI Mentor"), t("Takıldığın her şeyi sor"), "views/mentor.py", t("Sohbet et")),
              ("📖", t("Ders Materyalleri"), t("Gerçek hayat ve laboratuvar örnekleriyle"),
               "views/materials.py", t("Aç"))])

    st.write("")
    left_c, right_c = st.columns([3, 2])
    with left_c:
        st.markdown("#### " + t("Gelişimim"))
        if results:
            import pandas as pd
            df = pd.DataFrame([{"d": r["created"][:10], t("Başarı (%)"): round(r["score"])}
                               for r in reversed(results[:10])])
            st.line_chart(df, x="d", y=t("Başarı (%)"), x_label="")
        else:
            st.caption(t("İlk testini çözünce gelişim grafiğin burada görünecek."))
    with right_c:
        st.markdown("#### " + t("Rozetlerim"))
        all_b = [name for _, name in db.BADGES]
        st.markdown("".join(f'<span class="eq-badge" style="opacity:{1 if b in badges else .4}">'
                            f'{ui.esc(ui.plain(t(b)))}</span>' for b in all_b), unsafe_allow_html=True)
        st.caption(t("Soluk rozetler henüz kazanılmadı."))

    with st.expander("⚙️ " + t("Profil ve ayarlar")):
        c1, c2 = st.columns([2, 1])
        c1.markdown(t("🔗 Veli bağlantı kodun: **{code}**", code=user.get("link_code") or "—"))
        c1.caption(t("Velin bu kodla hesabını seninkine bağlayabilir."))
        consent = c2.toggle(t("Velim gelişimimi görebilir"), value=bool(user["parent_consent"]))
        if consent != bool(user["parent_consent"]):
            db.set_consent(user["id"], consent)
            st.rerun()
        st.markdown("**" + t("❤️ İlgi alanlarım") + "**")
        mine = user.get("interests") or {"list": [], "other": ""}
        int_labels = [t(x) for x in INTERESTS]
        chosen = st.multiselect(t("İlgi alanların"), int_labels, placeholder=t("Seçin..."),
                                default=[t(x) for x in mine.get("list", []) if x in INTERESTS])
        other = st.text_input(t("Başka ilgi alanların / hobilerin"), mine.get("other", ""))
        if st.button(t("Kaydet")):
            db.set_interests(user["id"], [INTERESTS[int_labels.index(x)] for x in chosen], other)
            st.success(t("Kaydedildi."))

    with st.expander(t("🧠 Bir kullanıcı – üç çözüm")):
        st.caption(t("Yapay zekâ profilini ve sonuçlarını analiz edip sana uygun modülleri seçer."))
        if st.button(t("AI ile profilimi analiz et"), type="primary"):
            last = (f"{results[0]['subject']}: {results[0]['topics']}" if results else None)
            with st.spinner(t("Profilin analiz ediliyor...")):
                st.session_state["analysis"] = ai.analyze_profile(user, ai_lang(), last)
        a = st.session_state.get("analysis")
        if a:
            st.success(a.get("ozet", ""))
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"**🌍 {t('Engelsiz Erişim')}**")
                st.write(a.get("erisim", ""))
                st.page_link("views/access.py", label=t("Erişim araçlarına git"), icon=":material/arrow_forward:")
            with c2:
                st.markdown(f"**🗺️ {t('Kişisel Öğrenme Yolu')}**")
                st.write(a.get("ogrenme", ""))
                st.page_link("views/test.py", label=t("Seviye testine git"), icon=":material/arrow_forward:")
            with c3:
                st.markdown(f"**🤝 {t('Güçlü Ekosistem')}**")
                st.write(a.get("ekosistem", ""))
                st.page_link("views/mentor.py", label=t("AI Mentor ile konuş"), icon=":material/arrow_forward:")
            st.caption(t("Yapay zekâ yeteneğin hakkında kesin karar vermez; yalnızca cevaplarına "
                         "ve belirttiğin ihtiyaçlara göre destek önerir."))

# ========================= OGRETMEN: profesyonel kontrol paneli =========================
elif user["role"] == "Öğretmen":
    specs = db.teacher_specs(user["id"])
    my_students = {}
    for _, sp in specs:
        for m in classes.members_of(sp):
            my_students[m["id"]] = m
    all_res = {sid: db.results_for(sid) for sid in my_students}
    scores = [r["score"] for rs in all_res.values() for r in rs]
    journal = db.journal_for(list(my_students))
    week_ago = (datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=7)).strftime("%Y-%m-%d")
    ui.hero(t("Merhaba, {name} 👋", name=user["name"]), t("Sınıflarınıza genel bakış"),
            avatar.html(user, 80),
            pills=[user.get("institution"), user.get("goal")])
    if ready:
        st.success(t("📨 {n} araştırma cevabın hazır!", n=ready))
    ui.stats([("🏫", t("Sınıflarım"), len(specs)), ("🧑‍🎓", t("Öğrenciler"), len(my_students)),
              ("📊", t("Ortalama başarı"), f"%{round(sum(scores) / len(scores))}" if scores else "—"),
              ("🗒️", t("Bu hafta jurnal kaydı"), sum(1 for j in journal if j["created"][:10] >= week_ago))])
    st.write("")
    if not specs:
        st.info(t("Jurnali görmek için önce ders verdiğiniz sınıfları ekleyin."))
    left_c, right_c = st.columns([3, 2])
    with left_c:
        st.markdown("#### " + t("Sınıflarım"))
        for _, sp in specs:
            mem = classes.members_of(sp)
            sc = [r["score"] for m in mem for r in all_res.get(m["id"], [])]
            avg = f"%{round(sum(sc) / len(sc))}" if sc else "—"
            st.markdown(f'<div class="eq-card" style="margin-bottom:8px"><b>{ui.esc(classes.spec_label(sp))}</b>'
                        f'<br><span class="eq-muted">{ui.esc(t("{n} öğrenci", n=len(mem)))} · '
                        f'{ui.esc(t("Ortalama başarı"))}: {avg}</span></div>', unsafe_allow_html=True)
        st.page_link("views/teacher.py", label=t("Sınıf jurnalini aç"), icon=":material/arrow_forward:")
        if my_students:
            eqd = equity.compute(list(my_students.values()))
            if eqd["gap_first"] is not None and eqd["gap_last"] is not None:
                msg = t("İnterneti zayıf ve iyi olan öğrencileriniz arasındaki fark: {a} → {b} puan",
                        a=round(eqd["gap_first"]), b=round(eqd["gap_last"]))
            else:
                msg = t("Sınıflarınızdaki fırsat eşitliğini takip edin.")
            st.markdown(f'<div class="eq-mission" style="margin-top:10px"><b>'
                        f'{ui.esc(t("Eşitlik Göstergeleri"))}</b><br>{ui.esc(msg)}</div>',
                        unsafe_allow_html=True)
            st.page_link("views/equity.py", label=t("Eşitlik Göstergelerini aç"), icon=":material/arrow_forward:")
    with right_c:
        st.markdown("#### " + t("Dikkat gerektiren öğrenciler"))
        flagged = []
        for sid, m in my_students.items():
            rs = all_res[sid]
            if rs and rs[0]["score"] < 50:
                flagged.append((m["name"], t("Son başarı %{n}", n=round(rs[0]["score"]))))
            elif not rs:
                flagged.append((m["name"], t("Henüz test çözmedi")))
        for name, why in flagged[:6]:
            st.markdown(f'<div class="eq-alert"><b>{ui.esc(name)}</b> · {ui.esc(why)}</div>',
                        unsafe_allow_html=True)
        if not flagged:
            st.caption(t("Şu anda dikkat gerektiren öğrenci yok. 🎉"))
        st.markdown("#### " + t("Son jurnal kayıtları"))
        for j in journal[:4]:
            val = f" · {j['value']}" if j["kind"] == "mark" else ""
            st.markdown(f'<div class="eq-note"><b>{ui.esc(j["student"])}</b>{ui.esc(val)}<br>'
                        f'<span class="eq-muted">{ui.esc(j.get("comment") or "")}</span></div>',
                        unsafe_allow_html=True)

# ========================= VELI: sicak ve sade =========================
else:
    child = db.get_user(user["child_id"]) if user.get("child_id") else None
    cname = child["name"].split()[0] if child else ""
    ui.hero(t("Merhaba, {name} 👋", name=first),
            t("{child} için gelişim özeti", child=cname) if child else t("Hesabınıza bağlı bir öğrenci bulunamadı."),
            avatar.html(child, 80) if child else "🏡",
            pills=[grade_label(child.get("grade")), child.get("institution")] if child else [])
    if not child:
        st.stop()
    if not child["parent_consent"]:
        st.warning(t("🔒 {name} gelişim bilgilerini veliyle paylaşmaya henüz izin vermedi. "
                     "Çocuğun verileri yalnızca izinle gösterilir.", name=child["name"]))
        st.stop()
    results = db.results_for(child["id"])
    plan = db.latest_plan(child["id"])
    journal = db.journal_for([child["id"]])
    ui.stats([("⭐", t("EQUAL Puan"), child["points"]),
              ("📝", t("Çözülen test"), len(results)),
              ("📊", t("Son başarı"), f"%{round(results[0]['score'])}" if results else "—"),
              ("🗺️", t("Plan ilerlemesi"),
               f"{len(plan['done'])}/{len(plan['plan'].get('gunler', []))}" if plan else "—")])
    st.write("")
    left_c, right_c = st.columns([3, 2])
    with left_c:
        st.markdown("#### " + t("{child} nasıl gelişiyor?", child=cname))
        if results:
            import pandas as pd
            df = pd.DataFrame([{"d": r["created"][:10], t("Başarı (%)"): round(r["score"])}
                               for r in reversed(results[:10])])
            st.line_chart(df, x="d", y=t("Başarı (%)"), x_label="")
        else:
            st.caption(t("Henüz yeterli veri yok. Öğrenci test çözdükçe ve platformu kullandıkça bu "
                         "bölüm dolacak."))
    with right_c:
        st.markdown("#### " + t("Öğretmenden notlar"))
        kinds = {"mark": t("Not"), "note": t("Yorum"), "absent": t("Devamsızlık")}
        for j in journal[:4]:
            val = f": {j['value']}" if j["kind"] == "mark" else ""
            st.markdown(f'<div class="eq-note"><b>{ui.esc(kinds.get(j["kind"], ""))}{ui.esc(val)}</b>'
                        f' · {ui.esc(j.get("subject") or "")}<br><span class="eq-muted">'
                        f'{ui.esc(j.get("comment") or "")} — {ui.esc(j.get("teacher") or "")}, '
                        f'{j["created"][:10]}</span></div>', unsafe_allow_html=True)
        if not journal:
            st.caption("—")
        # Cocugun odulleri ve onur unvanlari
        aw, cl = db.awards([child["id"]]), db.claims([child["id"]])
        if aw or cl:
            st.markdown("#### " + t("Ödüller ve unvanlar"))
            for a in aw[:3]:
                st.markdown(f'<div class="eq-note"><b>{ui.esc(t(rw_label(a)))}</b> · '
                            f'{ui.esc(a["period_label"])}</div>', unsafe_allow_html=True)
            for c in cl[:4]:
                st.markdown(f"{c['emoji']} {t(c['title'])} · <span class='eq-muted'>"
                            f"{c['created'][:10]}</span>", unsafe_allow_html=True)
    st.write("")
    ui.tiles([("📊", t("Veli Paneli"), t("Ayrıntılı sonuçlar ve öneriler"), "views/parent.py", t("Aç")),
              ("📄", t("Tam gelişim raporu"), t("Yapay zekâ ile kapsamlı rapor"), "views/parent.py", t("Hazırla")),
              ("⚖️", t("Adil Yapay Zekâ"), t("Verileriniz nasıl korunuyor?"), "views/fair.py", t("Aç"))],
             per_row=3)
