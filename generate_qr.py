import qrcode
from PIL import Image, ImageDraw, ImageFont

# Create QR Code
qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=10,
    border=4,
)

# Mobile Hotspot IP
url = "http://192.168.137.1"
qr.add_data(url)
qr.make(fit=True)

# Generate QR code image
qr_img = qr.make_image(fill_color="black", back_color="white")

# Create a larger canvas with instructions
canvas_width = 800
canvas_height = 1000
canvas = Image.new('RGB', (canvas_width, canvas_height), 'white')
draw = ImageDraw.Draw(canvas)

# Try to use a nice font, fallback to default
try:
    title_font = ImageFont.truetype("arial.ttf", 60)
    instruction_font = ImageFont.truetype("arial.ttf", 40)
    small_font = ImageFont.truetype("arial.ttf", 30)
except:
    title_font = ImageFont.load_default()
    instruction_font = ImageFont.load_default()
    small_font = ImageFont.load_default()

# Add title
title = "SCAN TO UPLOAD & PRINT"
bbox = draw.textbbox((0, 0), title, font=title_font)
title_width = bbox[2] - bbox[0]
draw.text(((canvas_width - title_width) / 2, 50), title, fill="black", font=title_font)

# Paste QR code
qr_img = qr_img.resize((500, 500))
canvas.paste(qr_img, ((canvas_width - 500) // 2, 180))

# Add instructions
instructions = [
    "1. Connect to Print Shop WiFi",
    "2. Scan this QR code",
    "3. Upload your documents"
]

y_position = 720
for instruction in instructions:
    bbox = draw.textbbox((0, 0), instruction, font=instruction_font)
    text_width = bbox[2] - bbox[0]
    draw.text(((canvas_width - text_width) / 2, y_position), instruction, fill="black", font=instruction_font)
    y_position += 60

# Add URL at bottom
bbox = draw.textbbox((0, 0), url, font=small_font)
url_width = bbox[2] - bbox[0]
draw.text(((canvas_width - url_width) / 2, 920), url, fill="gray", font=small_font)

# Save
canvas.save("PrintShop_QR_Code.png")
print(f"✅ QR Code saved as: PrintShop_QR_Code.png")
print(f"📱 Points to: {url}")
print(f"Print this image and place it at your counter!")
