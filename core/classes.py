"""EQUAL AI - Siniflar / gruplar.

Ayni okul + sinif + sube (veya ayni universite + grup numarasi) ogrenciler otomatik olarak
ayni sinifa yerlesir. Kayitta daha once girilen okul, grup, ixtisas adlari secenek olarak
sunulur; boylece herkes ayni yazimi kullanir ve dogru sinifa duser.
"""
import streamlit as st

from core import db
from core.i18n import grade_label, t
from core.subjects import UNIVERSITY as UNIVERSITY_FIELDS

SCHOOL_STAGES = ("Okul öncesi", "İlkokul", "Ortaokul", "Lise")


def norm(x):
    return " ".join(str(x or "").casefold().split())


def class_key(u):
    if not u or u.get("role") != "Öğrenci" or not norm(u.get("institution")):
        return None
    inst, stage = norm(u["institution"]), u.get("stage")
    if stage in SCHOOL_STAGES:
        if not u.get("grade"):
            return None
        return ("S", inst, norm(u["grade"]), norm(u.get("group_no")))
    if stage == "Üniversite":
        if norm(u.get("group_no")):  # grup numarasi universite icinde tekildir
            return ("U", inst, norm(u["group_no"]))
        if not norm(u.get("faculty")):
            return None
        return ("U", inst, norm(u["faculty"]), norm(u.get("specialty")), norm(u.get("grade")))
    return None


def class_label(u):
    if u.get("stage") in SCHOOL_STAGES:
        sec = f" {u['group_no']}" if u.get("group_no") else ""
        return f"{u['institution']} · {grade_label(u.get('grade'))}{sec}"
    if u.get("group_no"):
        return f"{u['institution']} · {t(u.get('faculty') or '')} · {t('Grup')} {u['group_no']}"
    parts = [u["institution"], t(u.get("faculty") or ""), u.get("specialty") or "",
             grade_label(u.get("grade"))]
    return " · ".join(p for p in parts if p)


def classmates(u):
    key = class_key(u)
    if not key:
        return []
    return [s for s in db.list_users("Öğrenci") if class_key(s) == key and s.get("active", 1)]


def all_classes():
    """{anahtar: (gorunen ad, [ogrenciler])}"""
    out = {}
    for s in db.list_users("Öğrenci"):
        k = class_key(s)
        if k:
            out.setdefault(k, [class_label(s), []])[1].append(s)
    return out


# ---------------- Kayit kolayligi: daha once girilen degerler ----------------
def _distinct(values):
    seen, out = set(), []
    for v in values:
        v = " ".join(str(v or "").split())
        if v and norm(v) not in seen:
            seen.add(norm(v))
            out.append(v)
    return sorted(out, key=norm)


def institutions(kind):
    users = db.list_users()
    if kind == "uni":
        return _distinct(u.get("institution") for u in users if u.get("stage") == "Üniversite")
    return _distinct(u.get("institution") for u in users
                     if u.get("stage") in SCHOOL_STAGES or u.get("role") == "Öğretmen")


def sections(institution, grade):
    return _distinct(u.get("group_no") for u in db.list_users("Öğrenci")
                     if norm(u.get("institution")) == norm(institution)
                     and norm(u.get("grade")) == norm(grade) and u.get("stage") in SCHOOL_STAGES)


def uni_values(field, institution, faculty=None):
    return _distinct(u.get(field) for u in db.list_users("Öğrenci")
                     if u.get("stage") == "Üniversite"
                     and norm(u.get("institution")) == norm(institution)
                     and (faculty is None or norm(u.get("faculty")) == norm(faculty)))


def custom_faculties(known):
    known_n = {norm(k) for k in known}
    return _distinct(u.get("faculty") for u in db.list_users("Öğrenci")
                     if u.get("stage") == "Üniversite" and u.get("faculty")
                     and norm(u["faculty"]) not in known_n)


def suggest(label, options, key, col=st, placeholder=None, help=None, default=None):
    """Onceki degerlerden secim veya yeni deger yazma (ayni yazimi tesvik eder)."""
    opts = list(options)
    if default and norm(default) not in {norm(o) for o in opts}:
        opts.append(default)
    idx = next((i for i, o in enumerate(opts) if default and norm(o) == norm(default)), None)
    v = col.selectbox(label, opts, index=idx, key=key, accept_new_options=True,
                      placeholder=placeholder or t("Seçin veya yeni yazın"), help=help)
    return " ".join(str(v or "").split())


# ---------------- Ogretmen jurnali: sinif tanimlari (spec) ----------------
def stage_for_grade(n):
    return "İlkokul" if n <= 4 else "Ortaokul" if n <= 8 else "Lise"


def spec_from_user(u):
    """Bir ogrencinin sinifini tanimlayan alanlar (jurnala eklemek icin)."""
    return {"stage": u.get("stage"), "institution": u.get("institution"),
            "grade": u.get("grade"), "group_no": u.get("group_no") or "",
            "faculty": u.get("faculty") or ""}


def spec_key(spec):
    return class_key({"role": "Öğrenci", **spec})


def spec_label(spec):
    return class_label({"role": "Öğrenci", **spec})


def members_of(spec):
    key = spec_key(spec)
    return [s for s in db.list_users("Öğrenci") if key and class_key(s) == key]


def assign(uid, spec):
    db.assign_class(uid, spec["stage"], spec["institution"], spec.get("grade"),
                    spec.get("group_no") or "", spec.get("faculty") or None)
