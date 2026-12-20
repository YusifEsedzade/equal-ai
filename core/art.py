"""EQUAL AI illustrasyonlari: platform renklerinde (lacivert / mavi tonlari) hafif SVG cizimler.

Hepsi lacivert zemin (#1F3A93) uzerinde gorunmek icin tasarlandi: beyaz, acik mavi ve gok mavisi.
Kucuk hareketli parcalar (eq-float, eq-twinkle, eq-bub, eq-blink) CSS ile yavasca hareket eder;
goz rahatligi modunda ve "hareketi azalt" ayarinda durur.
Dis baglanti yok: internetsiz de calisir.
"""

W, L1, L2, M, S, N = "#FFFFFF", "#E8EDF8", "#C7D2F0", "#7B93E0", "#93C5FD", "#1F3A93"

_DECO = ('<circle cx="215" cy="26" r="46" fill="#fff" opacity=".06"/>'
         '<circle cx="28" cy="132" r="30" fill="#fff" opacity=".05"/>')


def _star(x, y, r=5, cls="eq-twinkle", delay=0):
    p = f"M{x} {y - r} L{x + r * .3} {y - r * .3} L{x + r} {y} L{x + r * .3} {y + r * .3} " \
        f"L{x} {y + r} L{x - r * .3} {y + r * .3} L{x - r} {y} L{x - r * .3} {y - r * .3} Z"
    return f'<path class="{cls}" style="animation-delay:{delay}s" d="{p}" fill="{S}"/>'


ART = {
    "test": f"""{_DECO}
<rect x="66" y="24" width="96" height="116" rx="10" fill="{L1}"/>
<rect x="94" y="15" width="40" height="17" rx="6" fill="{M}"/>
<rect x="80" y="48" width="15" height="15" rx="4" fill="#fff" stroke="{M}" stroke-width="2"/>
<path d="M83 55 l4 4 l7 -8" stroke="{N}" stroke-width="2.6" fill="none" stroke-linecap="round"/>
<rect x="103" y="52" width="46" height="7" rx="3.5" fill="{L2}"/>
<rect x="80" y="76" width="15" height="15" rx="4" fill="#fff" stroke="{M}" stroke-width="2"/>
<path d="M83 83 l4 4 l7 -8" stroke="{N}" stroke-width="2.6" fill="none" stroke-linecap="round"/>
<rect x="103" y="80" width="38" height="7" rx="3.5" fill="{L2}"/>
<rect x="80" y="104" width="15" height="15" rx="4" fill="#fff" stroke="{M}" stroke-width="2"/>
<rect x="103" y="108" width="42" height="7" rx="3.5" fill="{L2}"/>
<g class="eq-float"><circle cx="188" cy="102" r="26" fill="{S}"/><circle cx="188" cy="102" r="19" fill="#fff"/>
<rect x="183" y="70" width="10" height="7" rx="2" fill="{S}"/>
<path d="M188 102 V90 M188 102 l8 5" stroke="{N}" stroke-width="3" stroke-linecap="round"/></g>
{_star(48, 40)}{_star(214, 58, 4, delay=1.2)}""",

    "plan": f"""{_DECO}
<path d="M18 128 C 70 128, 58 76, 116 80 S 172 34, 222 36" stroke="{L2}" stroke-width="5"
 fill="none" stroke-dasharray="2 11" stroke-linecap="round"/>
<circle cx="18" cy="128" r="9" fill="#fff"/><circle cx="18" cy="128" r="4" fill="{N}"/>
<circle cx="116" cy="80" r="10" fill="{S}"/><circle cx="116" cy="80" r="4" fill="#fff"/>
<circle cx="70" cy="110" r="6" fill="{L2}"/><circle cx="168" cy="52" r="6" fill="{L2}"/>
<g class="eq-float"><line x1="224" y1="10" x2="224" y2="40" stroke="#fff" stroke-width="3" stroke-linecap="round"/>
<path d="M224 10 L248 17 L224 25 Z" fill="{S}"/></g>
<circle cx="224" cy="40" r="6" fill="#fff"/>
{_star(60, 40)}{_star(190, 112, 4, delay=1)}""",

    "mentor": f"""{_DECO}
<g class="eq-float"><line x1="78" y1="34" x2="78" y2="48" stroke="#fff" stroke-width="3"/>
<circle cx="78" cy="30" r="6" fill="{S}"/>
<rect x="38" y="48" width="80" height="66" rx="20" fill="{L1}"/>
<rect x="50" y="62" width="56" height="30" rx="12" fill="{N}" opacity=".9"/>
<circle class="eq-blink" cx="66" cy="77" r="5" fill="{S}"/><circle class="eq-blink" cx="90" cy="77" r="5" fill="{S}"/>
<rect x="62" y="100" width="32" height="5" rx="2.5" fill="{M}"/></g>
<rect x="134" y="28" width="100" height="36" rx="14" fill="#fff"/>
<path d="M140 58 l-10 12 l18 -6 Z" fill="#fff"/>
<rect x="148" y="40" width="58" height="6" rx="3" fill="{L2}"/><rect x="148" y="50" width="40" height="6" rx="3" fill="{L2}"/>
<rect x="150" y="78" width="84" height="32" rx="14" fill="{S}"/>
<rect x="164" y="89" width="50" height="6" rx="3" fill="#fff"/><rect x="164" y="99" width="30" height="5" rx="2.5" fill="#fff" opacity=".8"/>""",

    "access": f"""{_DECO}
<circle cx="84" cy="36" r="13" fill="#fff"/>
<path d="M50 62 H118" stroke="#fff" stroke-width="9" stroke-linecap="round"/>
<path d="M84 60 V96 M84 96 L64 130 M84 96 L104 130" stroke="#fff" stroke-width="9" stroke-linecap="round" fill="none"/>
<g class="eq-float"><path d="M150 66 h14 l18 -16 v58 l-18 -16 h-14 z" fill="{S}"/>
<path d="M194 64 q10 14 0 28" stroke="{L2}" stroke-width="5" fill="none" stroke-linecap="round"/>
<path d="M206 54 q20 24 0 48" stroke="{L2}" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/></g>
{_star(140, 30)}{_star(224, 124, 4, delay=1.4)}""",

    "teacher": f"""{_DECO}
<rect x="30" y="20" width="152" height="98" rx="10" fill="{L1}"/>
<rect x="30" y="20" width="152" height="98" rx="10" fill="none" stroke="#fff" stroke-width="4"/>
<rect x="52" y="78" width="18" height="26" rx="4" fill="{M}"/>
<rect x="80" y="62" width="18" height="42" rx="4" fill="{S}"/>
<rect x="108" y="48" width="18" height="56" rx="4" fill="{N}"/>
<rect x="136" y="36" width="18" height="68" rx="4" fill="{M}"/>
<path d="M48 70 L90 50 L118 40 L156 26" stroke="{N}" stroke-width="2.5" fill="none" stroke-dasharray="3 5"/>
<path d="M80 118 L70 140 M132 118 L142 140" stroke="#fff" stroke-width="5" stroke-linecap="round"/>
<g class="eq-float"><circle cx="214" cy="62" r="14" fill="#fff"/>
<path d="M192 122 q0 -40 22 -40 q22 0 22 40 z" fill="{S}"/></g>""",

    "parent": f"""{_DECO}
<path d="M34 72 L92 28 L150 72 Z" fill="{S}"/>
<rect x="48" y="70" width="88" height="64" rx="4" fill="{L1}"/>
<rect x="82" y="96" width="22" height="38" rx="3" fill="{M}"/>
<rect x="58" y="82" width="16" height="16" rx="3" fill="#fff"/><rect x="112" y="82" width="16" height="16" rx="3" fill="#fff"/>
<g class="eq-float"><path d="M196 54 c-12 -16 -36 -4 -24 16 l24 22 l24 -22 c12 -20 -12 -32 -24 -16 z" fill="#fff"/></g>
<path d="M164 128 L184 112 L204 118 L230 96" stroke="{S}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="230" cy="96" r="5" fill="#fff"/>
{_star(40, 32)}""",

    "fair": f"""{_DECO}
<rect x="126" y="34" width="8" height="92" rx="4" fill="{L1}"/>
<rect x="94" y="124" width="72" height="11" rx="5.5" fill="{L1}"/>
<circle cx="130" cy="30" r="9" fill="{S}"/>
<g class="eq-float"><rect x="52" y="38" width="156" height="7" rx="3.5" fill="#fff"/>
<path d="M70 44 L54 86 M70 44 L86 86 M190 44 L174 86 M190 44 L206 86" stroke="{L2}" stroke-width="2"/>
<path d="M48 86 h44 q-4 18 -22 18 q-18 0 -22 -18 z" fill="{S}"/>
<path d="M168 86 h44 q-4 18 -22 18 q-18 0 -22 -18 z" fill="{L2}"/></g>
{_star(34, 30)}{_star(226, 124, 4, delay=1)}""",

    "ask": f"""{_DECO}
<rect x="44" y="34" width="84" height="102" rx="8" fill="{L2}" transform="rotate(-7 86 85)"/>
<rect x="54" y="26" width="84" height="104" rx="8" fill="{L1}"/>
<rect x="66" y="44" width="56" height="7" rx="3.5" fill="{M}"/>
<rect x="66" y="60" width="48" height="6" rx="3" fill="{L2}"/><rect x="66" y="72" width="54" height="6" rx="3" fill="{L2}"/>
<rect x="66" y="84" width="40" height="6" rx="3" fill="{L2}"/>
<g class="eq-float"><circle cx="164" cy="84" r="30" fill="#fff" fill-opacity=".14" stroke="{S}" stroke-width="8"/>
<path d="M186 106 L214 134" stroke="#fff" stroke-width="11" stroke-linecap="round"/></g>
{_star(214, 34)}""",

    "classroom": f"""{_DECO}
<circle cx="70" cy="56" r="15" fill="#fff"/><path d="M44 118 q0 -40 26 -40 q26 0 26 40 z" fill="{L1}"/>
<g class="eq-float"><circle cx="130" cy="48" r="16" fill="{S}"/><path d="M102 118 q0 -46 28 -46 q28 0 28 46 z" fill="{S}" opacity=".85"/></g>
<circle cx="190" cy="56" r="15" fill="{L1}"/><path d="M164 118 q0 -40 26 -40 q26 0 26 40 z" fill="#fff" opacity=".9"/>
<rect x="28" y="116" width="204" height="9" rx="4.5" fill="{L2}"/>
{_star(36, 30)}{_star(226, 30, 4, delay=1.3)}""",

    "equity": f"""{_DECO}
<line x1="24" y1="40" x2="236" y2="40" stroke="{L2}" stroke-width="2" stroke-dasharray="4 6"/>
<circle cx="62" cy="52" r="11" fill="#fff"/><path d="M44 132 q0 -66 18 -66 q18 0 18 66 z" fill="{L1}"/>
<rect x="100" y="112" width="44" height="22" rx="3" fill="{M}"/>
<circle cx="122" cy="52" r="11" fill="{S}"/><path d="M106 112 q0 -46 16 -46 q16 0 16 46 z" fill="{S}"/>
<rect x="164" y="92" width="44" height="42" rx="3" fill="{M}"/>
<g class="eq-float"><circle cx="186" cy="52" r="11" fill="#fff"/><path d="M172 92 q0 -26 14 -26 q14 0 14 26 z" fill="#fff"/></g>""",

    "factcheck": f"""{_DECO}
<rect x="58" y="20" width="98" height="120" rx="9" fill="{L1}"/>
<rect x="72" y="38" width="62" height="8" rx="4" fill="{M}"/>
<rect x="72" y="56" width="70" height="6" rx="3" fill="{L2}"/><rect x="72" y="68" width="58" height="6" rx="3" fill="{L2}"/>
<rect x="72" y="80" width="66" height="6" rx="3" fill="{L2}"/><rect x="72" y="92" width="44" height="6" rx="3" fill="{L2}"/>
<g class="eq-float"><circle cx="170" cy="104" r="27" fill="{S}"/>
<path d="M158 104 l9 9 l16 -18" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>
{_star(208, 40)}{_star(40, 120, 4, delay=1)}""",

    "three": f"""{_DECO}
<path d="M64 76 C 110 76, 130 32, 186 32 M64 76 H196 M64 76 C 110 76, 130 120, 186 120"
 stroke="{L2}" stroke-width="4" fill="none" stroke-linecap="round"/>
<circle cx="64" cy="76" r="20" fill="#fff"/><circle cx="64" cy="76" r="8" fill="{N}"/>
<g class="eq-float"><circle cx="190" cy="32" r="15" fill="{S}"/></g>
<circle cx="200" cy="76" r="15" fill="{L1}"/>
<g class="eq-float" style="animation-delay:1s"><circle cx="190" cy="120" r="15" fill="{M}"/></g>
{_star(120, 22, 4)}{_star(124, 132, 4, delay=1.2)}""",

    "lab": f"""{_DECO}
<path d="M108 18 H152 V28 H145 V62 L180 124 Q185 136 171 136 H89 Q75 136 80 124 L115 62 V28 H108 Z" fill="{L1}"/>
<path d="M97 98 H163 L180 124 Q185 136 171 136 H89 Q75 136 80 124 Z" fill="{S}"/>
<circle class="eq-bub" cx="118" cy="118" r="5" fill="#fff"/>
<circle class="eq-bub" style="animation-delay:.9s" cx="138" cy="122" r="4" fill="#fff"/>
<circle class="eq-bub" style="animation-delay:1.7s" cx="150" cy="114" r="3.5" fill="#fff"/>
<rect x="196" y="70" width="14" height="66" rx="7" fill="{L2}"/><rect x="196" y="104" width="14" height="32" rx="7" fill="{M}"/>
{_star(56, 40)}{_star(214, 36, 4, delay=1)}""",

    "profile": f"""{_DECO}
<rect x="46" y="34" width="168" height="98" rx="14" fill="{L1}"/>
<circle cx="92" cy="80" r="24" fill="{S}"/>
<circle cx="92" cy="73" r="9" fill="#fff"/><path d="M76 98 q0 -14 16 -14 q16 0 16 14 z" fill="#fff"/>
<rect x="128" y="62" width="64" height="8" rx="4" fill="{M}"/>
<rect x="128" y="78" width="52" height="6" rx="3" fill="{L2}"/><rect x="128" y="90" width="58" height="6" rx="3" fill="{L2}"/>
<g class="eq-float"><circle cx="210" cy="36" r="13" fill="#fff"/>
<path d="M204 36 l4 4 l8 -9" stroke="{N}" stroke-width="3" fill="none" stroke-linecap="round"/></g>""",

    "materials": f"""{_DECO}
<path d="M130 40 Q100 28 54 34 V124 Q100 118 130 130 Z" fill="{L1}"/>
<path d="M130 40 Q160 28 206 34 V124 Q160 118 130 130 Z" fill="#fff"/>
<line x1="130" y1="40" x2="130" y2="130" stroke="{M}" stroke-width="2"/>
<rect x="68" y="54" width="46" height="6" rx="3" fill="{L2}"/><rect x="68" y="68" width="40" height="6" rx="3" fill="{L2}"/>
<rect x="68" y="82" width="44" height="6" rx="3" fill="{L2}"/>
<rect x="146" y="54" width="44" height="26" rx="4" fill="{S}"/>
<rect x="146" y="88" width="40" height="6" rx="3" fill="{L2}"/><rect x="146" y="100" width="34" height="6" rx="3" fill="{L2}"/>
{_star(60, 22, 6)}{_star(214, 20, 5, delay=.8)}{_star(232, 70, 4, delay=1.6)}""",

    "admin": f"""{_DECO}
<path d="M130 18 L182 36 V76 Q182 116 130 138 Q78 116 78 76 V36 Z" fill="{L1}"/>
<path d="M130 32 L170 46 V78 Q170 106 130 124 Q90 106 90 78 V46 Z" fill="{S}"/>
<path d="M112 78 l13 13 l25 -27" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
{_star(54, 40)}{_star(208, 110, 4, delay=1)}""",

    "rewards": f"""{_DECO}
<g class="eq-float"><rect x="80" y="72" width="100" height="62" rx="6" fill="{L1}"/>
<rect x="72" y="56" width="116" height="20" rx="5" fill="{S}"/>
<rect x="124" y="56" width="12" height="78" fill="{M}"/>
<path d="M130 56 q-28 -26 -30 -6 q2 10 30 6 z M130 56 q28 -26 30 -6 q-2 10 -30 6 z" fill="#fff"/></g>
{_star(52, 40, 7)}{_star(212, 34, 6, delay=.7)}{_star(220, 110, 4, delay=1.4)}{_star(44, 118, 4, delay=2)}""",

    "kids": f"""{_DECO}
<rect x="52" y="92" width="42" height="42" rx="6" fill="{S}"/><rect x="98" y="92" width="42" height="42" rx="6" fill="{L1}"/>
<g class="eq-float"><rect x="75" y="48" width="42" height="42" rx="6" fill="#fff"/></g>
<text x="73" y="122" font-size="22" font-weight="700" fill="{N}" text-anchor="middle" font-family="sans-serif">A</text>
<text x="119" y="122" font-size="22" font-weight="700" fill="{N}" text-anchor="middle" font-family="sans-serif">B</text>
<text x="96" y="78" font-size="22" font-weight="700" fill="{N}" text-anchor="middle" font-family="sans-serif">C</text>
<g class="eq-float" style="animation-delay:.8s"><ellipse cx="196" cy="50" rx="20" ry="24" fill="{S}"/>
<path d="M196 74 q-6 18 4 40" stroke="#fff" stroke-width="2" fill="none"/></g>
{_star(160, 28)}""",

    # Giris paneli: kitaplar ve mezuniyet kepi
    "login": f"""
<rect x="40" y="100" width="124" height="18" rx="4" fill="{S}"/>
<rect x="52" y="82" width="104" height="18" rx="4" fill="{L1}"/>
<rect x="46" y="64" width="114" height="18" rx="4" fill="{M}"/>
<g class="eq-float"><path d="M102 22 L156 42 L102 62 L48 42 Z" fill="#fff"/>
<path d="M72 50 V60 q30 14 60 0 V50 L102 62 Z" fill="{L2}"/>
<path d="M150 44 V66" stroke="{S}" stroke-width="3"/><circle cx="150" cy="68" r="4" fill="{S}"/></g>
{_star(186, 30, 6)}{_star(20, 52, 4, delay=1)}{_star(190, 96, 4, delay=1.6)}""",
}

# Sayfa basligindaki emoji -> cizim
EMOJI_ART = {"📝": "test", "🗺️": "plan", "🤖": "mentor", "🌍": "access", "👩‍🏫": "teacher",
             "👨‍👩‍👧": "parent", "⚖️": "fair", "📨": "ask", "👥": "classroom", "📊": "equity",
             "🔎": "factcheck", "🚀": "three", "🧪": "lab", "👤": "profile", "📖": "materials",
             "🛡️": "admin", "🎁": "rewards", "🎈": "kids", "🧸": "kids"}


def svg(key, width=260, height=150, label=""):
    body = ART.get(key)
    if not body:
        return ""
    aria = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (f'<svg class="eq-art" viewBox="0 0 260 150" width="{width}" height="{height}" {aria} '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')


def key_for(text):
    """Basliktaki ilk emojiye gore cizim anahtari."""
    s = str(text or "").strip()
    for e, k in EMOJI_ART.items():
        if s.startswith(e) or s.endswith(e):
            return k
    return ""
