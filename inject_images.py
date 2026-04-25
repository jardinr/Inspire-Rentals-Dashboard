import os, base64
from PIL import Image
from io import BytesIO

html_path = "Inspire_Rentals_Presentation_CLEAN.html"
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

def get_b64(img_path, width, height):
    with Image.open(img_path) as img:
        # Resize maintaining aspect ratio but filling the target
        img = img.convert('RGB')
        
        # Calculate scaling to cover the area
        w_ratio = width / img.width
        h_ratio = height / img.height
        ratio = max(w_ratio, h_ratio)
        
        new_w = int(img.width * ratio)
        new_h = int(img.height * ratio)
        img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        # Crop center
        left = (new_w - width) / 2
        top = (new_h - height) / 2
        right = (new_w + width) / 2
        bottom = (new_h + height) / 2
        img = img.crop((left, top, right, bottom))
        
        # Save to buffer as JPEG
        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=85)
        b64 = base64.b64encode(buffer.getvalue()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"

img_dir = r"C:\Users\Jardin\.gemini\antigravity\brain\2dff61a2-8ab1-4549-9b9d-46ada1640841"

replacements = {
    # Conference Chair
    'https://images.unsplash.com/photo-1503602642458-232111445657?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "conference_chair_1776934917168.png"), 400, 160),
    
    # Conference Chair CT (random image fix)
    'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "conference_chair_1776934917168.png"), 400, 160),

    # Stella Cafe Chair White
    'https://images.unsplash.com/photo-1570222094114-d054a817e56b?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "stella_chair_white_1776974938633.png"), 400, 160),
        
    # Stella Cafe Chair Charcoal
    'https://images.unsplash.com/photo-1581539250439-c96689b516dd?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "stella_chair_charcoal_1776974952963.png"), 400, 160),
        
    # Melville Dining Table
    'https://images.unsplash.com/photo-1428908728789-d2de25dbd4e2?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "melville_table_1776974966998.png"), 400, 160),
        
    # Xavier Barstool Black CT
    'https://images.unsplash.com/photo-1446057032654-9d8885db76c6?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "xavier_barstool_black_1776974983119.png"), 400, 160),
        
    # Cargo Barstool Black JHB
    'https://images.unsplash.com/photo-1511795409834-ef04bbd61622?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "cargo_barstool_black_1776974998981.png"), 400, 160),

    # Xavier Barstool
    'https://images.unsplash.com/photo-1598300042247-d088f8ab3a91?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "xavier_barstool_1776934941255.png"), 400, 160),
        
    # Square LED Table
    'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "square_led_table_1776934971897.png"), 400, 160),
        
    # Jupiter Cafe Table
    'https://images.unsplash.com/photo-1505843490701-5be5d2b5d73c?auto=format&fit=crop&w=400&h=160&q=80': 
        get_b64(os.path.join(img_dir, "jupiter_cafe_table_1776934957885.png"), 400, 160),
        
    # Warehouse stacking
    'https://images.unsplash.com/photo-1504307651254-35680f356dfd?auto=format&fit=crop&w=800&h=250&q=80': 
        get_b64(os.path.join(img_dir, "chair_stacking_warehouse_1776934990662.png"), 800, 250),
        
    # CT Warehouse
    'https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?auto=format&fit=crop&w=900&q=80': 
        get_b64(os.path.join(img_dir, "ct_warehouse_1776936945469.png"), 900, 500),
        
    # JHB Warehouse
    'https://images.unsplash.com/photo-1553413077-190dd305871c?auto=format&fit=crop&w=900&q=80': 
        get_b64(os.path.join(img_dir, "jhb_warehouse_1776936962398.png"), 900, 500)
}

for old_url, new_b64 in replacements.items():
    if old_url in html:
        html = html.replace(old_url, new_b64)
        print(f"Replaced {old_url[:50]}...")
    else:
        print(f"Warning: could not find {old_url[:50]}...")

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)
print("Updated Inspire_Rentals_Presentation_CLEAN.html")
