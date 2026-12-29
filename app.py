import os
# ===== เว็บสั่งเครื่องดื่ม ร้านน้ำป้าเล็ก (Python + Flask) =====
from datetime import datetime
from html import escape
from flask import Flask, request, session, redirect, url_for, flash, get_flashed_messages

app = Flask(__name__)
app.secret_key = "pa-lek-secret-key"  # ใช้สำหรับ session (ตะกร้า) และข้อความแจ้งเตือน

# ================= ตัวแปร =================
SHOP_NAME = "ร้านน้ำป้าเล็ก"
SLOGAN = "ชา กาแฟ โบราณ • เครื่องดื่มเย็นชื่นใจ"
SWEET_LEVELS = [25, 50, 100]
order_count = 0  # เลขที่ออร์เดอร์

MENU = [
    {
        "name": "น้ำผลไม้", "kind": "juice", "tint": "#FDE7EC",
        "items": [
            {"name": "น้ำมะพร้าว",   "price": 30, "color": "#F3EFE3", "garnish": "coconut"},
            {"name": "น้ำแตงโม",     "price": 30, "color": "#FF9EAE", "garnish": "watermelon"},
            {"name": "น้ำส้ม",       "price": 30, "color": "#FFC46B", "garnish": "orange"},
            {"name": "น้ำกระเจี๊ยบ", "price": 25, "color": "#E0607E", "garnish": "flower"},
            {"name": "น้ำอ้อย",      "price": 25, "color": "#E4E8A8", "garnish": "cane"},
        ],
    },
    {
        "name": "เมนูเย็น", "kind": "iced", "tint": "#E3F4EC",
        "items": [
            {"name": "โกโก้",     "price": 35, "color": "#A1887F", "layer": "#F3E5D8", "garnish": "cocoa"},
            {"name": "นมสด",     "price": 35, "color": "#FFFDF8", "garnish": "drop"},
            {"name": "นมเย็น",    "price": 35, "color": "#FFB3C4", "layer": "#FFF0F4", "garnish": "drop"},
            {"name": "ชาเขียว",   "price": 40, "color": "#B9DB9F", "layer": "#F4F1E4", "garnish": "leaf"},
            {"name": "ชาไทย",    "price": 40, "color": "#F4A460", "layer": "#FFF1E0", "garnish": "leaf"},
            {"name": "คาปูชิโน่", "price": 40, "color": "#B89478", "layer": "#F6E8DA", "garnish": "bean"},
        ],
    },
    {
        "name": "เมนูปั่น", "kind": "frappe", "tint": "#EEE8FA",
        "items": [
            {"name": "น้ำมะพร้าวปั่นนมสด", "price": 45, "color": "#F7F2E6", "garnish": "coconut", "seed_option": True},
            {"name": "น้ำแตงโมปั่น",      "price": 40, "color": "#FFA5B4", "garnish": "watermelon"},
            {"name": "น้ำส้มปั่น",        "price": 40, "color": "#FFCB7A", "garnish": "orange"},
            {"name": "น้ำอ้อยปั่น",       "price": 35, "color": "#E6EBB0", "garnish": "cane"},
            {"name": "โกโก้ปั่น",         "price": 45, "color": "#A1887F", "crumbs": "#6D4C41", "garnish": "cocoa"},
            {"name": "นมสดปั่น",         "price": 40, "color": "#FFFDF8", "garnish": "drop"},
            {"name": "นมเย็นปั่น",        "price": 40, "color": "#FFB8C8", "garnish": "drop"},
            {"name": "ชาเขียวปั่น",       "price": 45, "color": "#B9DB9F", "crumbs": "#8BC34A", "garnish": "leaf"},
            {"name": "คาปูชิโน่ปั่น",     "price": 45, "color": "#B89478", "crumbs": "#8D6E63", "garnish": "bean"},
            {"name": "นมสดโอริโอ้ปั่น",   "price": 50, "color": "#E9E4E0", "crumbs": "#4E423D", "garnish": "oreo"},
        ],
    },
]

# ================= หน้าตาเว็บ (CSS โทนพาสเทล มินิมอล) =================
CSS = """
@font-face {
  font-family: 'TH SarabunPSK';
  src: local('TH SarabunPSK Bold'), local('THSarabunPSK-Bold'),
       url('/static/fonts/THSarabunPSK-Bold.ttf') format('truetype');
  font-weight: 700;
}
:root {
  --bg: #FFFBF5; --line: #F1E6DC; --cream: #FFF4E0; --peach: #FFE3D3; --mint: #DDF2E9;
  --text: #6B4F3F; --muted: #A68F80; --accent: #F4A79B; --accent-dark: #E8877C;
}
* {
  font-family: 'TH SarabunPSK', 'TH Sarabun New', 'Sarabun', sans-serif;
  font-weight: 700 !important; box-sizing: border-box;
}
html { font-size: 20px; }
body { margin: 0; background: var(--bg); color: var(--text); }
a { color: inherit; text-decoration: none; }

.hero { text-align: center; padding: 28px 16px 6px; }
.logo { width: 150px; height: 150px; object-fit: contain; border-radius: 50%;
        background: #fff; box-shadow: 0 6px 24px rgba(240,190,160,.25); }
.hero h1 { font-size: 2.6rem; margin: 6px 0 0; color: #D97A6C; line-height: 1.1; }
.tag { margin: 0; color: var(--muted); font-size: 1.2rem; }

.tabs { display: flex; justify-content: center; gap: 10px; flex-wrap: wrap; padding: 14px; }
.tab { border: 2px solid var(--line); background: #fff; padding: 4px 24px;
       border-radius: 999px; font-size: 1.2rem; transition: .2s; }
.tab:hover { background: var(--cream); }
.tab.active { background: var(--peach); border-color: var(--accent); }

.layout { max-width: 1200px; margin: 0 auto; padding: 8px 20px 40px; display: grid;
          grid-template-columns: 1fr 340px; gap: 24px; align-items: start; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 18px; }

.card { background: #fff; border: 1px solid var(--line); border-radius: 20px; padding: 14px;
        text-align: center; transition: transform .2s, box-shadow .2s; }
.card:hover { transform: translateY(-4px); box-shadow: 0 10px 24px rgba(214,170,140,.18); }
.img { background: var(--tint); border-radius: 16px; padding: 10px 0; }
.drink-svg { width: 100px; height: 130px; display: block; margin: 0 auto; }
.card h3 { margin: 10px 0 0; font-size: 1.25rem; line-height: 1.2; }
.price { color: var(--accent-dark); margin: 2px 0 10px; }

.btn { display: inline-block; border: none; border-radius: 999px; padding: 6px 22px;
       font-size: 1.1rem; cursor: pointer; transition: .2s; }
.btn.primary { background: var(--accent); color: #fff; }
.btn.primary:hover { background: var(--accent-dark); }
.btn.full { display: block; width: 100%; padding: 8px; text-align: center; }

.cart { background: #fff; border: 1px solid var(--line); border-radius: 20px; padding: 18px;
        position: sticky; top: 16px; }
.cart h2 { margin: 0 0 6px; font-size: 1.5rem; }
.cart-item { display: flex; justify-content: space-between; gap: 8px;
             padding: 8px 0; border-bottom: 1px dashed var(--line); }
.cart-item small { display: block; color: var(--muted); font-size: .95rem; line-height: 1.3; }
.right { display: flex; align-items: flex-start; gap: 4px; white-space: nowrap; }
.inline { display: inline; margin: 0; }
.remove { background: none; border: none; color: var(--muted); font-size: 1.3rem; cursor: pointer; line-height: 1; }
.remove:hover { color: var(--accent-dark); }
.empty { color: var(--muted); text-align: center; padding: 14px 0; }
.total { display: flex; justify-content: space-between; font-size: 1.4rem; margin: 12px 0; }
.input { width: 100%; border: 2px solid var(--line); border-radius: 12px; padding: 6px 12px;
         font-size: 1.1rem; background: var(--bg); color: var(--text); margin-bottom: 10px; }
.input:focus { outline: none; border-color: var(--accent); }
.qty { width: 100px; text-align: center; }
textarea.input { resize: vertical; min-height: 70px; }

.panel { max-width: 460px; margin: 10px auto 40px; background: #fff; border: 1px solid var(--line);
         border-radius: 24px; padding: 22px; }
.panel h2 { margin: 8px 0 0; font-size: 1.7rem; }
.back { color: var(--muted); }
.back:hover { color: var(--accent-dark); }
.center { text-align: center; }
.muted { color: var(--muted); margin: 0; }

fieldset { border: none; padding: 0; margin: 0 0 12px; }
legend { font-size: 1.15rem; margin-bottom: 4px; }
.chips { display: flex; gap: 8px; flex-wrap: wrap; }
.chip input { display: none; }
.chip span { display: inline-block; padding: 2px 16px; border-radius: 999px;
             border: 2px solid var(--line); background: #fff; cursor: pointer; transition: .2s; }
.chip input:checked + span { background: var(--mint); border-color: #9FD5BE; }

.toast { position: fixed; bottom: 24px; left: 50%; transform: translateX(-50%);
         background: var(--text); color: #fff; padding: 6px 22px; border-radius: 999px;
         animation: toast 3s forwards; }
@keyframes toast {
  0% { opacity: 0; transform: translate(-50%, 20px); }
  10%, 80% { opacity: 1; transform: translate(-50%, 0); }
  100% { opacity: 0; visibility: hidden; }
}
@media (max-width: 900px) {
  .layout { grid-template-columns: 1fr; }
  .cart { position: static; }
}
"""

# ================= รูปเมนู (วาดด้วย SVG) =================
GARNISH = {
    "orange": '<g transform="translate(92 46)"><circle r="14" fill="#FFB35C"/><circle r="11" fill="#FFE2A8"/><path d="M0-11V11M-11 0H11M-8-8L8 8M8-8L-8 8" stroke="#FFB35C" stroke-width="1.5"/></g>',
    "watermelon": '<g transform="translate(92 44)"><path d="M-15 0A15 15 0 0 0 15 0Z" fill="#FF8FA3" stroke="#A8DBA8" stroke-width="4"/><circle cx="-5" cy="5" r="1.6" fill="#5B4636"/><circle cx="4" cy="6" r="1.6" fill="#5B4636"/><circle cx="0" cy="2" r="1.6" fill="#5B4636"/></g>',
    "coconut": '<g transform="translate(94 42)"><circle r="14" fill="#C49A78"/><circle r="9" fill="#FFFDF6"/></g>',
    "flower": '<g transform="translate(93 44)" fill="#F48FB1"><circle cx="7" cy="0" r="6"/><circle cx="2.2" cy="6.7" r="6"/><circle cx="-5.7" cy="4.1" r="6"/><circle cx="-5.7" cy="-4.1" r="6"/><circle cx="2.2" cy="-6.7" r="6"/><circle r="4" fill="#FFE08A"/></g>',
    "cane": '<g transform="translate(88 14)"><rect width="8" height="46" rx="4" fill="#C5E1A5"/><path d="M0 14H8M0 30H8" stroke="#9CCC65" stroke-width="2"/></g>',
    "leaf": '<g transform="translate(92 42)"><ellipse rx="12" ry="6" fill="#A5D6A7" transform="rotate(-30)"/><ellipse cx="6" cy="6" rx="10" ry="5" fill="#C8E6C9" transform="rotate(20)"/></g>',
    "bean": '<g transform="translate(94 44) rotate(-25)"><ellipse rx="9" ry="12" fill="#A1887F"/><path d="M0-10Q-4 0 0 10" stroke="#6D4C41" stroke-width="2" fill="none"/></g>',
    "cocoa": '<g fill="#8D6E63"><circle cx="92" cy="44" r="5"/><circle cx="100" cy="50" r="3.5"/><circle cx="86" cy="52" r="3"/></g>',
    "oreo": '<g transform="translate(93 44)"><circle r="12" fill="#4E423D"/><circle r="9" fill="#FFF8EE"/><circle r="7" fill="#4E423D"/></g>',
    "drop": '<path d="M93 30C86 42 86 50 93 52C100 50 100 42 93 30Z" fill="#FFFFFF" stroke="#E7D8CB" stroke-width="2"/>',
}


def drink_svg(item, kind, uid):
    """วาดรูปแก้วเครื่องดื่ม: สีน้ำ ชั้นนม น้ำแข็ง/วิปครีม และของตกแต่งต่างกันตามเมนู"""
    cup = "M30 48 L90 48 L83 148 L37 148 Z"
    top = 50 if kind == "frappe" else 62
    parts = [
        '<svg viewBox="0 0 120 160" class="drink-svg" aria-hidden="true">',
        f'<defs><clipPath id="cup-{uid}"><path d="{cup}"/></clipPath></defs>',
        '<line x1="72" y1="6" x2="63" y2="140" stroke="#F4A79B" stroke-width="6" stroke-linecap="round"/>',
        f'<g clip-path="url(#cup-{uid})">',
        f'<rect x="0" y="{top}" width="120" height="100" fill="{item["color"]}"/>',
    ]
    if "layer" in item:  # ชั้นนมด้านบนของเมนูเย็น
        parts.append(f'<rect x="0" y="{top}" width="120" height="24" fill="{item["layer"]}"/>')

    if kind == "frappe":  # เมนูปั่นมีฟองเล็กๆ
        for x, y in [(45, 80), (70, 95), (55, 120), (75, 130), (42, 105), (64, 70)]:
            parts.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#fff" opacity=".35"/>')
    else:  # เมนูอื่นมีก้อนน้ำแข็ง
        for x, y, r in [(42, 78, 12), (62, 92, -10), (48, 112, 8)]:
            parts.append(f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="#fff" '
                         f'opacity=".55" transform="rotate({r} {x + 8} {y + 8})"/>')
    parts.append("</g>")
    parts.append(f'<path d="{cup}" fill="#fff" fill-opacity=".18" stroke="#E7D8CB" '
                 'stroke-width="2.5" stroke-linejoin="round"/>')

    if kind == "frappe":  # ฝาโดมและวิปครีม
        parts.append('<path d="M26 48 Q60 4 94 48 Z" fill="#fff" fill-opacity=".55" stroke="#E7D8CB" stroke-width="2.5"/>')
        parts.append('<g fill="#FFF8EE"><ellipse cx="60" cy="40" rx="26" ry="10"/>'
                     '<ellipse cx="60" cy="31" rx="17" ry="8"/><ellipse cx="60" cy="23" rx="9" ry="6"/></g>')
        if "crumbs" in item:  # ผงโรยหน้า
            for x, y in [(50, 38), (66, 36), (58, 28), (72, 42), (46, 43), (62, 22)]:
                parts.append(f'<circle cx="{x}" cy="{y}" r="2.2" fill="{item["crumbs"]}"/>')

    parts.append('<rect x="25" y="45" width="70" height="6" rx="3" fill="#F3E4D7"/>')
    parts.append(GARNISH.get(item["garnish"], ""))
    parts.append("</svg>")
    return "".join(parts)


# ================= ฟังก์ชันช่วย =================
def sweet_label(level):
    """แปลงระดับความหวานเป็นข้อความ (match-case)"""
    match level:
        case 25:
            return "หวานน้อย 25%"
        case 50:
            return "หวานกลาง 50%"
        case 100:
            return "หวานปกติ 100%"
        case _:
            return "-"


def option_text(o):
    """รวมตัวเลือกของแต่ละรายการเป็นข้อความ (if-else)"""
    parts = [sweet_label(o["sweet"])]
    parts.append("เอาหลอดปิดฝา" if o["straw"] == "yes" else "ไม่เอาหลอด")
    parts.append("ใส่ถุง" if o["bag"] == "yes" else "ไม่ใส่ถุง")
    if o["seed"] is not None:
        parts.append("ใส่เม็ดแมงลัก" if o["seed"] == "yes" else "ไม่ใส่เม็ดแมงลัก")
    text = " · ".join(parts)
    if o["note"] != "":
        text += "<br>หมายเหตุ: " + escape(o["note"])
    return text


def pad_number(n, length):
    """เติม 0 ข้างหน้าเลขออร์เดอร์ เช่น 7 -> 0007 (while)"""
    text = str(n)
    while len(text) < length:
        text = "0" + text
    return text


def to_cat_index(text):
    """แปลงเลขแท็บที่รับมา ถ้าไม่ถูกต้องให้กลับไปแท็บแรก"""
    if text.isdigit() and int(text) < len(MENU):
        return int(text)
    return 0


def get_cart():
    return session.get("cart", [])


def save_cart(cart):
    session["cart"] = cart


def calc_total(cart):
    """รวมยอดเงินในตะกร้า (for)"""
    total = 0
    for o in cart:
        total += o["price"] * o["qty"]
    return total


def chip_group(title, name, options, checked):
    """สร้างกลุ่มปุ่มตัวเลือก (for)"""
    html = f'<fieldset><legend>{title}</legend><div class="chips">'
    for value, label in options:
        mark = "checked" if value == checked else ""
        html += (f'<label class="chip"><input type="radio" name="{name}" value="{value}" {mark}>'
                 f'<span>{label}</span></label>')
    return html + "</div></fieldset>"


# ================= ส่วนประกอบของหน้าเว็บ =================
def layout(body):
    """โครงหน้าเว็บ: โลโก้ ชื่อร้าน และข้อความแจ้งเตือน"""
    toasts = ""
    for msg in get_flashed_messages():
        toasts += f'<div class="toast">{escape(msg)}</div>'
    return f"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{SHOP_NAME}</title>
<link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@700&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header class="hero">
  <a href="/"><img class="logo" src="/static/logo.png" alt="โลโก้{SHOP_NAME}"></a>
  <h1>{SHOP_NAME}</h1>
  <p class="tag">{SLOGAN}</p>
</header>
{body}
{toasts}
</body>
</html>"""


def render_tabs(cat_index):
    """สร้างแท็บประเภทเมนูโดยใช้ range() ตามโจทย์"""
    html = '<nav class="tabs">'
    for i in range(len(MENU)):
        active = " active" if i == cat_index else ""
        html += f'<a class="tab{active}" href="/?cat={i}">{MENU[i]["name"]}</a>'
    return html + "</nav>"


def render_menu(cat_index):
    cat = MENU[cat_index]
    html = f'<section class="grid" style="--tint:{cat["tint"]}">'
    for i in range(len(cat["items"])):
        item = cat["items"][i]
        html += f"""
        <article class="card">
          <div class="img">{drink_svg(item, cat["kind"], f"{cat_index}-{i}")}</div>
          <h3>{item["name"]}</h3>
          <p class="price">{item["price"]} บาท</p>
          <a class="btn primary" href="/item/{cat_index}/{i}">เลือก</a>
        </article>"""
    return html + "</section>"


def render_cart(cat_index):
    cart = get_cart()
    html = '<aside class="cart"><h2>รายการสั่งซื้อ</h2>'
    if len(cart) == 0:
        html += '<p class="empty">ยังไม่มีรายการ เลือกเมนูได้เลยจ้า</p>'
    else:
        for i in range(len(cart)):
            o = cart[i]
            html += f"""
            <div class="cart-item">
              <div><b>{o["name"]} × {o["qty"]}</b><small>{option_text(o)}</small></div>
              <div class="right">
                <span>{o["price"] * o["qty"]} ฿</span>
                <form class="inline" method="post" action="/remove/{i}">
                  <input type="hidden" name="cat" value="{cat_index}">
                  <button class="remove" title="ลบรายการ">×</button>
                </form>
              </div>
            </div>"""
    html += f"""
      <div class="total"><span>รวม</span><span>{calc_total(cart)} บาท</span></div>
      <form method="post" action="/checkout">
        <input type="hidden" name="cat" value="{cat_index}">
        <input class="input" name="customer" maxlength="50" placeholder="ชื่อผู้สั่ง">
        <button class="btn primary full">ยืนยันการสั่งซื้อ</button>
      </form>
    </aside>"""
    return html


def render_option_page(cat_index, item):
    cat = MENU[cat_index]
    html = f"""
    <section class="panel">
      <a class="back" href="/?cat={cat_index}">← กลับไปหน้าเมนู</a>
      <div class="img" style="background:{cat["tint"]}">{drink_svg(item, cat["kind"], "big")}</div>
      <h2 class="center">{item["name"]}</h2>
      <p class="price center">{item["price"]} บาท / แก้ว</p>
      <form method="post">"""

    sweet_options = []
    for level in SWEET_LEVELS:
        sweet_options.append((str(level), f"{level}%"))
    html += chip_group("ระดับความหวาน", "sweet", sweet_options, "100")

    if item.get("seed_option"):  # เม็ดแมงลัก มีเฉพาะน้ำมะพร้าวปั่นนมสด
        html += chip_group("เม็ดแมงลัก", "seed", [("yes", "ใส่"), ("no", "ไม่ใส่")], "yes")
    html += chip_group("หลอดปิดฝา", "straw", [("yes", "เอา"), ("no", "ไม่เอา")], "yes")
    html += chip_group("ใส่ถุง", "bag", [("yes", "ใส่ถุง"), ("no", "ไม่ใส่ถุง")], "no")

    html += """
        <fieldset>
          <legend>จำนวน (แก้ว)</legend>
          <input class="input qty" type="number" name="qty" value="1" min="1" max="99">
        </fieldset>
        <fieldset>
          <legend>รายละเอียดเพิ่มเติม</legend>
          <textarea class="input" name="note" maxlength="100" placeholder="เช่น น้ำแข็งน้อย, แยกน้ำแข็ง"></textarea>
        </fieldset>
        <button class="btn primary full">เพิ่มลงตะกร้า</button>
      </form>
    </section>"""
    return html


def render_receipt(name, cart, number):
    now = datetime.now()
    date_text = f"{now.day:02d}/{now.month:02d}/{now.year + 543} {now:%H:%M} น."
    rows = ""
    for o in cart:
        rows += f"""
        <div class="cart-item">
          <div><b>{o["name"]} × {o["qty"]}</b><small>{option_text(o)}</small></div>
          <span>{o["price"] * o["qty"]} ฿</span>
        </div>"""
    return f"""
    <section class="panel">
      <h2 class="center">ใบเสร็จ</h2>
      <p class="muted center">เลขที่ #{pad_number(number, 4)} · {date_text}</p>
      <p>ผู้สั่ง: {escape(name)}</p>
      {rows}
      <div class="total"><span>ยอดรวม</span><span>{calc_total(cart)} บาท</span></div>
      <p class="muted center">ขอบคุณที่อุดหนุนป้าเล็กนะจ๊ะ</p>
      <a class="btn primary full" href="/">สั่งรายการใหม่</a>
    </section>"""


# ================= หน้าเว็บแต่ละหน้า (Route) =================
@app.route("/")
def index():
    cat_index = to_cat_index(request.args.get("cat", "0"))
    body = (render_tabs(cat_index)
            + '<main class="layout">'
            + render_menu(cat_index)
            + render_cart(cat_index)
            + "</main>")
    return layout(body)


@app.route("/item/<int:cat_index>/<int:idx>", methods=["GET", "POST"])
def item_page(cat_index, idx):
    if cat_index >= len(MENU) or idx >= len(MENU[cat_index]["items"]):
        return redirect(url_for("index"))
    item = MENU[cat_index]["items"][idx]

    if request.method == "POST":
        qty_text = request.form.get("qty", "1")
        if not qty_text.isdigit() or not (1 <= int(qty_text) <= 99):
            flash("กรุณาใส่จำนวน 1-99 แก้ว")
            return redirect(request.url)

        sweet_text = request.form.get("sweet", "100")
        if sweet_text.isdigit() and int(sweet_text) in SWEET_LEVELS:
            sweet = int(sweet_text)
        else:
            sweet = 100

        order = {
            "name": item["name"],
            "price": item["price"],
            "qty": int(qty_text),
            "sweet": sweet,
            "straw": request.form.get("straw", "yes"),
            "bag": request.form.get("bag", "no"),
            "seed": request.form.get("seed", "yes") if item.get("seed_option") else None,
            "note": request.form.get("note", "").strip()[:100],
        }
        cart = get_cart()
        cart.append(order)
        save_cart(cart)
        flash(f"เพิ่ม {item['name']} {order['qty']} แก้ว แล้วจ้า")
        return redirect(url_for("index", cat=cat_index))

    return layout(render_option_page(cat_index, item))


@app.post("/remove/<int:i>")
def remove(i):
    cart = get_cart()
    if 0 <= i < len(cart):
        cart.pop(i)
        save_cart(cart)
    return redirect(url_for("index", cat=request.form.get("cat", "0")))


@app.post("/checkout")
def checkout():
    global order_count
    cart = get_cart()
    cat = request.form.get("cat", "0")
    name = request.form.get("customer", "").strip()

    if len(cart) == 0:
        flash("ตะกร้ายังว่างอยู่นะ")
        return redirect(url_for("index", cat=cat))
    elif name == "":
        flash("กรุณากรอกชื่อผู้สั่ง")
        return redirect(url_for("index", cat=cat))

    order_count += 1
    body = render_receipt(name, cart, order_count)
    save_cart([])  # ล้างตะกร้าหลังออกใบเสร็จ
    return layout(body)


# ================= เริ่มทำงาน =================
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
