"""Profil sekli ve avatar: fotograf kirpma/kucultme ve her yerde ayni gorunen yuvarlak avatar."""
import base64
import html as _html
import io

from core import db

EMOJIS = ["🦊", "🐼", "🐯", "🦁", "🐸", "🐵", "🐨", "🐰", "🦄", "🐙", "🐧", "🦉",
          "🚀", "⚽", "🎨", "🎸", "📚", "🌟", "🌈", "🤖"]
COLORS = ["#7C3AED", "#E11D48", "#1D4ED8", "#16A34A", "#EAB308", "#EA580C", "#334155", "#92400E"]
COLOR_DOTS = ["🟣", "🔴", "🔵", "🟢", "🟡", "🟠", "⚫", "🟤"]  # renk secimi dugmeleri
MAX_BYTES = 8 * 1024 * 1024  # yuklenen dosya en fazla 8 MB
SIZE = 320                   # kaydedilen kare fotograf (piksel)


def process_photo(raw: bytes) -> bytes:
    """Fotografi dogru yone cevirir, ortadan kare kirpar, 320x320 JPEG olarak kucultur."""
    from PIL import Image, ImageOps
    img = Image.open(io.BytesIO(raw))
    img = ImageOps.exif_transpose(img).convert("RGB")
    side = min(img.size)
    left, top = (img.width - side) // 2, (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side)).resize((SIZE, SIZE), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=85)
    return out.getvalue()


def parse(value):
    """'emoji:🦊|#7C3AED' -> ('🦊', '#7C3AED')"""
    if value and value.startswith("emoji:"):
        emoji, _, color = value[6:].partition("|")
        return emoji or "🙂", color or COLORS[0]
    return None


def _initials(name):
    parts = [p for p in (name or "?").split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "?"


def html(user, size=40, show_photo=True):
    """Yuvarlak avatar HTML'i. show_photo=False: gizlilik nedeniyle fotograf yerine bas harfler."""
    style = (f"width:{size}px;height:{size}px;border-radius:50%;display:inline-flex;"
             f"align-items:center;justify-content:center;flex-shrink:0;overflow:hidden;"
             f"vertical-align:middle;box-shadow:0 2px 6px rgba(0,0,0,.15);")
    av = (user or {}).get("avatar")
    if av == "photo" and show_photo:
        data = db.get_photo(user["id"])
        if data:
            b64 = base64.b64encode(data).decode()
            return (f'<span style="{style}"><img src="data:image/jpeg;base64,{b64}" '
                    f'style="width:100%;height:100%;object-fit:cover" alt=""></span>')
    em = parse(av)
    if em:
        return (f'<span style="{style}background:{em[1]};font-size:{int(size * .55)}px">'
                f'{em[0]}</span>')
    color = COLORS[(user or {}).get("id", 0) % len(COLORS)]
    return (f'<span style="{style}background:{color};color:#fff;font-weight:700;'
            f'font-family:sans-serif;font-size:{int(size * .4)}px">'
            f'{_html.escape(_initials((user or {}).get("name")))}</span>')
