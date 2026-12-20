"""EQUAL AI - Cevrimdisi (internetsiz) ders paketi.

Paket tek bir HTML dosyasidir: ders anlatimi + interaktif test (+ istege bagli ses).
Telefona indirilir, internetsiz tarayicida acilir. Test bitince sonuc dosyasi (.json)
kaydedilir; internet gelince platformaya yuklenip senkronize edilir.
"""
import base64
import html
import json
import re

APP_TAG = "EQUAL-AI-OFFLINE"


# ---------------- Basit Markdown -> HTML (ek kutuphane gerektirmez) ----------------
def _inline(text):
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"`(.+?)`", r"<code>\1</code>", text)
    return text


def md_to_html(md):
    out, list_tag = [], None
    for raw in (md or "").splitlines():
        line = raw.rstrip()
        m_ul = re.match(r"^\s*[-*•]\s+(.*)", line)
        m_ol = re.match(r"^\s*\d+[.)]\s+(.*)", line)
        tag = "ul" if m_ul else "ol" if m_ol else None
        if list_tag and tag != list_tag:
            out.append(f"</{list_tag}>")
            list_tag = None
        if tag:
            if not list_tag:
                out.append(f"<{tag}>")
                list_tag = tag
            out.append(f"<li>{_inline((m_ul or m_ol).group(1))}</li>")
            continue
        h = re.match(r"^(#{1,4})\s+(.*)", line)
        if h:
            level = min(len(h.group(1)) + 1, 5)
            out.append(f"<h{level}>{_inline(h.group(2))}</h{level}>")
        elif line.strip():
            out.append(f"<p>{_inline(line)}</p>")
    if list_tag:
        out.append(f"</{list_tag}>")
    return "\n".join(out)


def md_to_plain(md):
    text = re.sub(r"[#*`>]", "", md or "")
    return re.sub(r"\n{3,}", "\n\n", text).strip()


# ---------------- Sonuc kodu ----------------
def decode_result(raw):
    """Sonuc dosyasinin icerigini veya kopyalanan kodu cozer; gecersizse None."""
    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except ValueError:
        try:
            data = json.loads(base64.b64decode(raw + "=" * (-len(raw) % 4)).decode("utf-8"))
        except Exception:
            return None
    if not isinstance(data, dict) or data.get("app") != APP_TAG:
        return None
    if not isinstance(data.get("answers"), list) or not data.get("pack"):
        return None
    return data


# ---------------- Arastirma cevabi: hafif HTML ----------------
def build_answer_html(title, question, answer_md, sources, strings, rtl=False):
    """Zayif internet icin cok kucuk (birkac KB), internetsiz okunabilen cevap sayfasi."""
    links = "".join(f'<li><a href="{html.escape(s["url"])}">{html.escape(s["title"])}</a></li>'
                    for s in sources[:8])
    return f"""<!DOCTYPE html><html dir="{'rtl' if rtl else 'ltr'}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>EQUAL AI</title>
<style>body{{font-family:system-ui,Arial,sans-serif;max-width:720px;margin:auto;padding:14px;
line-height:1.6;color:#1F2937}}h1{{font-size:1.2rem;color:#4F46E5}}.q{{background:#EEF2FF;
padding:10px;border-radius:10px}}</style></head><body>
<h1>🎓 EQUAL AI · {html.escape(title)}</h1>
<p class="q"><b>{html.escape(strings["question"])}:</b> {html.escape(question)}</p>
{md_to_html(answer_md)}
{f"<h3>📚 {html.escape(strings['sources'])}</h3><ul>{links}</ul>" if links else ""}
</body></html>"""


def build_answer_text(question, answer_md, sources, strings):
    lines = [f"{strings['question']}: {question}", "", md_to_plain(answer_md)]
    if sources:
        lines += ["", strings["sources"] + ":"] + [f"- {s['title']}: {s['url']}" for s in sources[:8]]
    return "\n".join(lines)


# ---------------- HTML paketi ----------------
def build_html(pack_id, username, title, lesson_md, questions, strings, rtl=False,
               audio_bytes=None, app_url=""):
    """Internetsiz calisan tek dosyalik ders + test sayfasi."""
    qs = [{"soru": q["soru"], "konu": q.get("konu", ""), "secenekler": q["secenekler"],
           "dogru": q["dogru"], "aciklama": q.get("aciklama", "")} for q in questions]
    audio_html = ""
    if audio_bytes:
        b64 = base64.b64encode(audio_bytes).decode()
        audio_html = (f'<div class="card"><h3>{html.escape(strings["audio"])}</h3>'
                      f'<audio controls style="width:100%" src="data:audio/mp3;base64,{b64}">'
                      f'</audio></div>')
    data = json.dumps({"pack": pack_id, "user": username, "qs": qs, "s": strings,
                       "app": app_url}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="tr" dir="{'rtl' if rtl else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EQUAL AI · {html.escape(title)}</title>
<style>
  body {{ font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
         margin: 0; background: #F3F4FB; color: #1F2937; line-height: 1.55; }}
  header {{ background: #4F46E5; color: #fff; padding: 18px 16px; }}
  header h1 {{ margin: 0; font-size: 1.25rem; }}
  header p {{ margin: 4px 0 0; opacity: .9; font-size: .9rem; }}
  main {{ max-width: 760px; margin: 0 auto; padding: 14px; }}
  .card {{ background: #fff; border-radius: 14px; padding: 16px; margin: 12px 0;
           box-shadow: 0 1px 3px rgba(0,0,0,.08); }}
  .opt {{ display: block; padding: 12px; margin: 8px 0; border: 2px solid #E5E7EB;
          border-radius: 10px; cursor: pointer; }}
  .opt.sel {{ border-color: #4F46E5; background: #EEF2FF; }}
  button {{ background: #4F46E5; color: #fff; border: 0; border-radius: 10px;
            padding: 12px 16px; font-size: 1rem; width: 100%; margin-top: 10px; }}
  button.sec {{ background: #fff; color: #4F46E5; border: 2px solid #4F46E5; }}
  .bar {{ height: 8px; background: #E5E7EB; border-radius: 9px; overflow: hidden; }}
  .bar div {{ height: 100%; background: #4F46E5; }}
  .muted {{ color: #6B7280; font-size: .9rem; }}
  .ok {{ color: #059669; }} .bad {{ color: #DC2626; }}
  textarea {{ width: 100%; height: 90px; font-size: .8rem; }}
  .warn {{ color: #B45309; }}
</style>
</head>
<body>
<header><h1>🎓 EQUAL AI · {html.escape(title)}</h1>
<p>✈️ {html.escape(strings["offline"])}</p></header>
<main>
  {audio_html}
  <div class="card"><h2>📖 {html.escape(strings["lesson"])}</h2>{md_to_html(lesson_md)}</div>
  <div class="card" id="quiz"></div>
  <div class="card" id="askbox"></div>
</main>
<script>
const D = {data};
const S = D.s, KEY = "equalai_" + D.pack;
let st = {{i: 0, answers: [], started: false}};
try {{ const saved = JSON.parse(localStorage.getItem(KEY)); if (saved) st = saved; }} catch (e) {{}}
const save = () => {{ try {{ localStorage.setItem(KEY, JSON.stringify(st)); }} catch (e) {{}} }};
const L = "ABCD", el = document.getElementById("quiz");
const esc = s => String(s).replace(/[&<>"]/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]));
let pick = null;

function render() {{
  if (!st.started) {{
    el.innerHTML = `<h2>📝 ${{esc(S.quiz)}}</h2><p class="muted">${{esc(S.rules)}}</p>
      <button onclick="st.started=true;save();render()">${{esc(S.start)}}</button>`;
    return;
  }}
  if (st.i >= D.qs.length) return result();
  const q = D.qs[st.i], n = D.qs.length; pick = null;
  el.innerHTML = `<div class="muted">${{esc(S.qn.replace("{{i}}", st.i + 1).replace("{{n}}", n))}}</div>
    <div class="bar"><div style="width:${{100 * st.i / n}}%"></div></div>
    <h3>${{st.i + 1}}. ${{esc(q.soru)}}</h3>
    ${{q.secenekler.map((o, k) => `<label class="opt" id="o${{k}}" onclick="sel(${{k}})">${{L[k]}}) ${{esc(o)}}</label>`).join("")}}
    <p class="warn" id="w"></p>
    <button onclick="next()">${{esc(st.i === n - 1 ? S.finish : S.next)}}</button>`;
}}
function sel(k) {{
  pick = k;
  document.querySelectorAll(".opt").forEach((e, j) => e.classList.toggle("sel", j === k));
}}
function next() {{
  if (pick === null) {{ document.getElementById("w").textContent = S.choose; return; }}
  st.answers.push(pick); st.i += 1; save(); render(); window.scrollTo(0, el.offsetTop - 10);
}}
function result() {{
  const n = D.qs.length;
  const correct = D.qs.reduce((a, q, j) => a + (st.answers[j] === q.dogru ? 1 : 0), 0);
  const payload = {{app: "{APP_TAG}", pack: D.pack, user: D.user, answers: st.answers,
                   finished: new Date().toISOString()}};
  const code = btoa(unescape(encodeURIComponent(JSON.stringify(payload))));
  el.innerHTML = `<h2>📊 ${{esc(S.result)}}</h2>
    <h3>${{esc(S.correct)}}: ${{correct}} / ${{n}} (%${{Math.round(100 * correct / n)}})</h3>
    <button onclick="dl()">💾 ${{esc(S.save)}}</button>
    <p class="muted">${{esc(S.sync)}}</p>
    <p class="muted">${{esc(S.orcode)}}</p><textarea readonly onclick="this.select()">${{code}}</textarea>
    <hr>` + D.qs.map((q, j) => {{
      const ok = st.answers[j] === q.dogru;
      return `<p><b class="${{ok ? "ok" : "bad"}}">${{ok ? "✅" : "❌"}} ${{j + 1}}. ${{esc(q.soru)}}</b><br>
        ${{esc(S.yours)}}: ${{L[st.answers[j]]}}) ${{esc(q.secenekler[st.answers[j]])}}<br>
        ${{esc(S.right)}}: <b>${{L[q.dogru]}}) ${{esc(q.secenekler[q.dogru])}}</b><br>
        <span class="muted">${{esc(q.aciklama)}}</span></p>`;
    }}).join("");
  window._payload = payload;
}}
function dl() {{
  const blob = new Blob([JSON.stringify(window._payload)], {{type: "application/json"}});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = "equal_ai_sonuc_" + D.pack + ".json";
  document.body.appendChild(a); a.click(); a.remove();
}}
// ----- Internetsiz soru kuyrugu: internet gelince platforma gonderilir -----
const AK = "equalai_ask";
let asks = []; try {{ asks = JSON.parse(localStorage.getItem(AK)) || []; }} catch (e) {{}}
const saveAsks = () => {{ try {{ localStorage.setItem(AK, JSON.stringify(asks)); }} catch (e) {{}} }};
function renderAsk() {{
  const box = document.getElementById("askbox");
  if (!D.app) {{ box.style.display = "none"; return; }}
  box.innerHTML = `<h2>✉️ ${{esc(S.askTitle)}}</h2><p class="muted">${{esc(S.askHelp)}}</p>
    <textarea id="askq" style="height:80px"></textarea>
    <button class="sec" onclick="addAsk()">${{esc(S.askAdd)}}</button>
    ${{asks.length ? `<h3>${{esc(S.askPending)}}</h3>` : ""}}
    ${{asks.map((a, k) => `<p>${{esc(a.q)}}<br><a href="${{D.app}}?ask=${{encodeURIComponent(a.q)}}&cid=${{a.id}}"
       onclick="setTimeout(()=>{{asks.splice(${{k}},1);saveAsks();renderAsk();}},500)"><button>${{esc(S.askSend)}}</button></a></p>`).join("")}}`;
}}
function addAsk() {{
  const v = document.getElementById("askq").value.trim();
  if (!v) return;
  asks.push({{q: v.slice(0, 1500), id: D.pack + "-" + Date.now().toString(36)}});
  saveAsks(); renderAsk();
}}
render(); renderAsk();
</script>
</body>
</html>"""
