from PIL import Image, ImageDraw

SIZE = 256
img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# Rounded-square background (dark, with subtle accent ring)
d.rounded_rectangle([8, 8, SIZE - 8, SIZE - 8], radius=56, fill=(19, 23, 31, 255))
d.rounded_rectangle([14, 14, SIZE - 14, SIZE - 14], radius=50, outline=(79, 140, 255, 255), width=5)

# Power symbol (circle + vertical bar)
cx, cy = SIZE / 2, SIZE / 2 - 4
r = 62
d.arc([cx - r, cy - r, cx + r, cy + r], start=135, end=405, fill=(232, 236, 244, 255), width=18)
d.line([cx, cy - r + 16, cx, cy + 8], fill=(232, 236, 244, 255), width=18)

# Little accent dot inside
d.ellipse([cx - 8, cy + 30, cx + 8, cy + 46], fill=(79, 140, 255, 255))

sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
img.save("shutdown_timer.ico", sizes=sizes)
print("icon written")
