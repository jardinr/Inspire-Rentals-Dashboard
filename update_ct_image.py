import os, base64, re
from PIL import Image
from io import BytesIO

html_path = "Inspire_Rentals_Presentation_CLEAN.html"
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

def get_b64(img_path, width, height):
    with Image.open(img_path) as img:
        img = img.convert('RGB')
        w_ratio = width / img.width
        h_ratio = height / img.height
        ratio = max(w_ratio, h_ratio)
        new_w = int(img.width * ratio)
        new_h = int(img.height * ratio)
        img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        left = (new_w - width) / 2
        top = (new_h - height) / 2
        right = (new_w + width) / 2
        bottom = (new_h + height) / 2
        img = img.crop((left, top, right, bottom))
        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=85)
        b64 = base64.b64encode(buffer.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"

img_dir = r"C:\Users\Jardin\.gemini\antigravity\brain\2dff61a2-8ab1-4549-9b9d-46ada1640841"
new_b64 = get_b64(os.path.join(img_dir, "ct_warehouse_lounge_1776938196680.png"), 900, 500)

# The HTML looks like:
# <img src="data:image/jpeg;base64,..." alt="Industrial warehouse storage Cape Town Montague Gardens"
pattern = r'(<img src=")(data:image/jpeg;base64,[^"]*)("[\s\n]*alt="Industrial warehouse storage Cape Town Montague Gardens")'

def replace_match(m):
    return m.group(1) + new_b64 + m.group(3)

new_html, count = re.subn(pattern, replace_match, html)

if count > 0:
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(new_html)
    print("Replaced CT image successfully.")
else:
    print("Failed to find CT image pattern.")
