import os, base64, re
from PIL import Image
from io import BytesIO

html_path = 'Inspire_Rentals_Presentation_CLEAN.html'
with open(html_path, 'r', encoding='utf-8') as f:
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
        img.save(buffer, format='JPEG', quality=85)
        b64 = base64.b64encode(buffer.getvalue()).decode('ascii')
        return f'data:image/jpeg;base64,{b64}'

img_dir = r'C:\Users\Jardin\.gemini\antigravity\brain\2dff61a2-8ab1-4549-9b9d-46ada1640841'

updates = {
    'Conference Chair Black CT': get_b64(os.path.join(img_dir, 'conference_chair_1776934917168.png'), 400, 160),
    'Stella Cafe Chair White JHB': get_b64(os.path.join(img_dir, 'stella_chair_white_1776975574125.png'), 400, 160),
    'Stella Cafe Chair Charcoal JHB': get_b64(os.path.join(img_dir, 'stella_chair_charcoal_1776975590206.png'), 400, 160),
    'Melville Dining Table CT': get_b64(os.path.join(img_dir, 'melville_table_1776975605861.png'), 400, 160),
    'Xavier Barstool Black CT': get_b64(os.path.join(img_dir, 'xavier_barstool_1776975620972.png'), 400, 160),
    'Cargo Barstool Black JHB': get_b64(os.path.join(img_dir, 'cargo_barstool_1776975635957.png'), 400, 160)
}

for alt_text, new_src in updates.items():
    pattern = r'(<img src=")[^"]+(" alt="' + alt_text + r'"{0,1}>)'
    if re.search(pattern, html):
        html = re.sub(pattern, r'\g<1>' + new_src + r'\g<2>', html)
        print(f'Updated {alt_text}')
    else:
        print(f'Could not find img with alt: {alt_text}')

with open(html_path, 'w', encoding='utf-8') as f:
    f.write(html)
