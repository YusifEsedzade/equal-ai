"""Odullerim: puan esikli oduller (promokod, kitap, hediye) ve sinif onur unvanlari."""
import streamlit as st

from core import classes, db, rewards, ui
from core.i18n import t

user = db.get_user(st.session_state["uid"])
catalog = db.rewards()
my_claims = {c["reward_id"]: c for c in db.claims([user["id"]])}
pts = user["points"]
nxt = rewards.next_reward(pts, catalog, set(my_claims))

ui.page_header("🎁 " + t("Ödüllerim"))
bar = ""
if nxt:
    prev = max([r["points"] for r in catalog if r["points"] <= pts] or [0])
    pct = int(100 * (pts - prev) / max(nxt["points"] - prev, 1))
    bar = (f'<div class="eq-bar"><div style="width:{pct}%"></div></div><p style="margin-top:6px">'
           f'{ui.esc(t("Sonraki ödül: {emoji} {title} — {n} puan kaldı", emoji=nxt["emoji"], title=t(nxt["title"]), n=nxt["points"] - pts))}</p>')
ui.hero(t("⭐ {n} EQUAL Puan", n=pts), t("Öğrendikçe puan topla, puanlarınla ödül kazan!"), "🎁",
        pills=[t("{n} ödül alındı", n=len(my_claims))], extra=bar, light=True)

tab_cat, tab_hon, tab_how = st.tabs(["🎁 " + t("Ödül kataloğu"), "🏆 " + t("Onur unvanları"),
                                     "❓ " + t("Puan nasıl kazanılır?")])

# ------------------------------------------------------------------ katalog
with tab_cat:
    cols = st.columns(3)
    for i, r in enumerate(catalog):
        cl = my_claims.get(r["id"])
        with cols[i % 3].container(border=True):
            st.markdown(f"<div style='font-size:2.4rem'>{r['emoji'] or '🎁'}</div>"
                        f"<b>{ui.esc(t(r['title']))}</b><br>"
                        f"<span class='eq-muted'>{ui.esc(r['partner'] or '')} · "
                        f"{ui.esc(t(rewards.KIND.get(r['kind'], '🎁')))}</span><br>"
                        f"<span class='eq-muted'>{ui.esc(t(r['description'] or ''))}</span>",
                        unsafe_allow_html=True)
            st.markdown(f"**⭐ {r['points']}**")
            if cl:
                if r["kind"] == "promo":
                    st.success("🎟️ " + t("Promokodun:"))
                    st.code(cl["code"], language=None)
                    st.caption(t("Son kullanma tarihi: {d}. Kasada bu kodu göster.", d=cl["expires"]))
                elif cl["status"] == "delivered":
                    st.success("✅ " + t("Teslim edildi"))
                else:
                    st.info("⏳ " + t("Öğretmenin hediyeni teslim edecek"))
            elif pts >= r["points"]:
                if st.button("🎁 " + t("Ödülü al"), key=f"claim_{r['id']}", type="primary",
                             width="stretch"):
                    db.claim_reward(user["id"], r)
                    st.balloons()
                    st.rerun()
            else:
                st.progress(min(1.0, pts / max(r["points"], 1)),
                            text=t("{n} puan kaldı", n=r["points"] - pts))
    st.caption(t("Puanların harcanmaz: her ödül bir hedeftir ve her ödülü bir kez alabilirsin. "
                 "'(demo)' işaretli iş ortakları örnektir; gerçek iş ortakları yönetici "
                 "tarafından eklenir."))

# ------------------------------------------------------------------ onur unvanlari
with tab_hon:
    mine = db.awards([user["id"]])
    if mine:
        st.markdown("#### 🏅 " + t("Kazandığım unvanlar"))
        strings = {"print": t("Yazdır"), "cert": t("Başarı Sertifikası"),
                   "given": t("Bu sertifika şu öğrenciye verilmiştir:"), "teacher": t("Öğretmen")}
        for a in mine:
            title = t(rewards.category_label(a["category"], a["period"]))
            with st.container(border=True):
                c1, c2 = st.columns([3, 1])
                c1.markdown(f"**{title}**  \n{a['class_label']} · {a['period_label']}")
                c2.download_button("📜 " + t("Sertifika"), rewards.certificate_html(
                    user["name"], title, a["class_label"], a["period_label"], strings),
                    f"sertifika_{a['id']}.html", "text/html", key=f"cert_{a['id']}")
    key = classes.class_key(user)
    if key:
        wall = [a for a in db.awards() if a["class_key"] == str(key)]
        st.markdown("#### 🏫 " + t("Sınıfımın onur panosu"))
        if wall:
            for a in wall[:8]:
                st.markdown(f'<div class="eq-note"><b>{ui.esc(t(rewards.category_label(a["category"], a["period"])))}</b>'
                            f' · {ui.esc(a["period_label"])}<br>{ui.esc(a["student"])}</div>',
                            unsafe_allow_html=True)
        else:
            st.caption(t("Henüz onur unvanı verilmedi."))
        # Kendi donem gostergelerim (yalnizca kendi verim gosterilir)
        me = next((r for r in rewards.standings(classes.classmates(user), "quarter")
                   if r["id"] == user["id"]), None)
        if me:
            st.markdown("#### 📊 " + t("Son 3 aydaki göstergelerim"))
            ui.stats([("⭐", t("Toplanan puan"), me["points"]),
                      ("📚", t("Öğrenme etkinliği"), me["activity"]),
                      ("🔥", t("Aktif gün"), me["days"]),
                      ("🎯", t("Test ortalaması"), f"%{me['accuracy']:.0f}" if me["accuracy"] is not None else "—"),
                      ("📈", t("İlerleme"), f"{me['improvement']:+.0f}" if me["improvement"] is not None else "—")],
                     small=True)
    with st.expander("⚖️ " + t("Unvanlar nasıl belirlenir?")):
        st.markdown(t(
            "- Her sınıfta son **3 ay** (3 ayın en başarılı öğrencisi) ve son **12 ay** (yılın "
            "öğrencisi) ayrı hesaplanır.\n"
            "- Puan: **%30** toplanan puan, **%25** test doğruluğu (az hata), **%20** düzenli "
            "çalışma (aktif gün), **%15** öğrenme etkinliği (okuma, test, plan), **%10** ilerleme.\n"
            "- Ayrıca: 📚 En çok okuyan, 🎯 En az hata yapan, 🔥 En düzenli çalışan ve "
            "📈 **En çok ilerleyen** unvanları verilir. Başlangıçta geride olan öğrenci de ödül "
            "kazanabilir.\n"
            "- Unvanı yapay zekâ değil, **öğretmen onaylar**. Diğer öğrencilerin puanları "
            "gösterilmez."))

# ------------------------------------------------------------------ puan kazanma
with tab_how:
    st.markdown(t(
        "| Etkinlik | Puan |\n|---|---|\n"
        "| Seviye testi (20 soru) | 5 + doğru cevap başına puan (günde en fazla 100) |\n"
        "| Planındaki bir günü tamamlamak | 5 |\n"
        "| Bir kullanıcı – üç çözüm | 10 (günde 1 kez) |\n"
        "| AI Mentor'a soru | 1 (günde en fazla 10) |\n"
        "| Bilgi kontrolü / Sanal laboratuvar | 2 (günde en fazla 10) |\n"
        "| Çevrimdışı paket testini senkronize etmek | doğru cevaplara göre |\n"
        "| Oyun Köşesi | 1 (günde en fazla 30) |"))
    st.caption(t("Günlük sınırlar, puanların gerçekten öğrenerek kazanılması içindir."))
