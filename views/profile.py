"""Profilim: profil sekli (galeriden / kamerayla) veya avatar secimi."""
import streamlit as st

from core import avatar, db, ui
from core.i18n import t

user = db.get_user(st.session_state["uid"])
ui.page_header("👤 " + t("Profilim"))

left, right = st.columns([1, 2])
with left:
    st.markdown(f'<div style="text-align:center">{avatar.html(user, 150)}'
                f'<h3 style="margin:12px 0 0">{ui.esc(user["name"])}</h3>'
                f'<div class="eq-muted">@{ui.esc(user.get("username") or "")} · '
                f'{ui.esc(t(user["role"]))}</div></div>', unsafe_allow_html=True)
    if user.get("avatar"):
        st.write("")
        if st.button("🗑️ " + t("Profil şeklini kaldır"), width="stretch"):
            db.remove_avatar(user["id"])
            st.toast(t("Profil şeklin kaldırıldı."))
            st.rerun()
    if user["role"] == "Öğrenci":
        st.caption("🔒 " + t("Fotoğrafını yalnızca öğretmenin, velin ve (bilgilerini paylaşıyorsan) "
                            "sınıf arkadaşların görür. Uygunsuz fotoğraflar yönetici tarafından "
                            "kaldırılabilir."))
    else:
        st.caption("🔒 " + t("Uygunsuz fotoğraflar yönetici tarafından kaldırılabilir."))


def save_photo(raw, source):
    if len(raw) > avatar.MAX_BYTES:
        st.error(t("Dosya çok büyük (en fazla 8 MB)."))
        return
    try:
        jpeg = avatar.process_photo(raw)
    except Exception:
        st.error(t("Bu dosya açılamadı. Lütfen JPG veya PNG bir fotoğraf seçin."))
        return
    db.save_photo(user["id"], jpeg)
    db.log_ai("Profil", f"@{user.get('username')} profil fotoğrafı ekledi ({source})")
    st.toast(t("Profil şeklin kaydedildi! 🎉"))
    st.rerun()


with right:
    tab_gal, tab_cam, tab_av = st.tabs(["🖼️ " + t("Galeriden yükle"), "📷 " + t("Fotoğraf çek"),
                                        "🙂 " + t("Avatar seç")])
    with tab_gal:
        st.caption(t("Telefonda bu düğme galeriyi veya fotoğraflar klasörünü açar."))
        up = st.file_uploader(t("Fotoğraf seç"), type=["jpg", "jpeg", "png", "webp"],
                              key="pf_upload")
        if up:
            st.image(up, width=180)
            if st.button("💾 " + t("Bu fotoğrafı kaydet"), type="primary", key="pf_save_up"):
                save_photo(up.getvalue(), "galeri")
    with tab_cam:
        st.caption(t("Kamera izni istenirse 'İzin ver'e bas. Fotoğraf ortadan kare olarak kırpılır."))
        shot = st.camera_input(t("Fotoğraf çek"), key="pf_camera")
        if shot and st.button("💾 " + t("Bu fotoğrafı kaydet"), type="primary", key="pf_save_cam"):
            save_photo(shot.getvalue(), "kamera")
    with tab_av:
        st.caption(t("Kendi fotoğrafını koymak istemiyorsan bir avatar seç."))
        cur = avatar.parse(user.get("avatar")) or (avatar.EMOJIS[0], avatar.COLORS[0])
        st.session_state.setdefault("pf_emoji", cur[0])
        st.session_state.setdefault("pf_color", cur[1])
        grid = st.columns(10)
        for i, em in enumerate(avatar.EMOJIS):
            if grid[i % 10].button(em, key=f"pf_em_{i}", width="stretch",
                                   type="primary" if st.session_state["pf_emoji"] == em else "secondary"):
                st.session_state["pf_emoji"] = em
                st.rerun()
        dots = st.columns(len(avatar.COLORS))
        for i, (col, dot) in enumerate(zip(avatar.COLORS, avatar.COLOR_DOTS)):
            if dots[i].button(dot, key=f"pf_col_{i}", width="stretch",
                              type="primary" if st.session_state["pf_color"] == col else "secondary"):
                st.session_state["pf_color"] = col
                st.rerun()
        value = f"emoji:{st.session_state['pf_emoji']}|{st.session_state['pf_color']}"
        c1, c2 = st.columns([1, 3])
        c1.markdown(avatar.html({**user, "avatar": value}, 90), unsafe_allow_html=True)
        if c2.button("💾 " + t("Bu avatarı kaydet"), type="primary", key="pf_save_av"):
            db.remove_avatar(user["id"])  # varsa eski fotograf silinir
            db.set_avatar(user["id"], value)
            st.toast(t("Avatarın kaydedildi! 🎉"))
            st.rerun()
