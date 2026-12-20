"""EQUAL AI - Arka plan iscisi (Arastirma Kutusu).

Kullanicinin istegi veritabanina kucuk bir kayit olarak yazilir. Bu isci sunucuda,
kullanicinin baglantisindan bagimsiz calisir: istegi alir, arastirir, cevabi kaydeder.
Kullanici sayfayi kapatsa veya interneti kopsa bile arastirma devam eder.
"""
import threading
import time

import streamlit as st
from openai import OpenAI

from core import ai, db

MAX_ATTEMPTS = 3
MAX_REQUEUE = 30      # en fazla ~30 tur (yaklasik yarim saat)
REQUEUE_WAIT = 30     # saniye


def _process(client, req):
    user = db.get_user(req["user_id"]) or {"name": "-"}
    profile = {**user, "language": req["lang"]}
    last_error = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            text, sources = ai.research_answer(client, profile, req["question"],
                                               req["subject"], req["syllabus"], req["lang"])
            db.finish_request(req["id"], text, sources)
            db.log_ai("Araştırma Kutusu", req["question"][:160])
            return
        except Exception as e:  # ag/servis hatasi: bekleyip tekrar dene
            last_error = e
            time.sleep(5 * (attempt + 1))
    if (req.get("attempts") or 0) + 1 < MAX_REQUEUE:
        # Internet/servis yok: soru kaybolmaz, kuyruga geri doner ve sonra tekrar denenir
        db.retry_request(req["id"])
        time.sleep(REQUEUE_WAIT)
    else:
        db.fail_request(req["id"], last_error)


def _loop():
    while True:
        try:
            key = ai.api_key()
            req = db.claim_next_request() if key else None
            if req is None:
                time.sleep(3)
                continue
            _process(OpenAI(api_key=key), req)
        except Exception:
            time.sleep(5)


@st.cache_resource
def start():
    """Sunucu basina tek bir isci baslatir."""
    th = threading.Thread(target=_loop, daemon=True, name="equal-ai-worker")
    th.start()
    return th
