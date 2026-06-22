# extract_shapes.py (Final Clean Version)
try:
    import fitz  # type: ignore[import]
except ImportError as e:
    raise ImportError("PyMuPDF is required. Install it with: pip install PyMuPDF") from e
from PIL import Image, ImageChops
from pathlib import Path
import io

PDF_PATH = "Code Breaker.pdf"
OUTPUT_DIR = Path("shapes")
OUTPUT_DIR.mkdir(exist_ok=True)

print("Rendering PDF page at high quality...")
doc = fitz.open(PDF_PATH)
page = doc[0]

mat = fitz.Matrix(300/72, 300/72)
pix = page.get_pixmap(matrix=mat)
img_data = pix.tobytes("png")
page_img = Image.open(io.BytesIO(img_data)).convert("RGB")
print(f"Page size: {page_img.size}")

# Crop regions (x, y, width, height)
crops = {
    1: (380, 180, 1050, 1050), 2: (1750, 180, 1050, 1050),
    3: (380, 1150, 1050, 1250), 4: (1750, 1150, 1050, 1250),
    5: (480, 2350, 650, 1550), 6: (980, 2350, 650, 1150),
    7: (1580, 2350, 650, 1150), 8: (2080, 2350, 750, 1150),
    9: (480, 3350, 580, 850), 10: (980, 3350, 580, 850),
    11: (1480, 3350, 580, 850), 12: (1980, 3350, 650, 850),
    13: (480, 4150, 580, 750), 14: (980, 4150, 580, 750),
    15: (1480, 4150, 580, 750), 16: (1980, 4150, 650, 750),
}

def trim_white(img):
    """Remove extra white space around the drawing"""
    if img.mode != "RGB":
        img = img.convert("RGB")
    bg = Image.new("RGB", img.size, (255, 255, 255))
    diff = ImageChops.difference(img, bg)
    bbox = diff.getbbox()
    if bbox:
        return img.crop(bbox)
    return img

print("\nExtracting shapes...")
for sid, (x, y, w, h) in crops.items():
    shape = page_img.crop((x, y, x + w, y + h))
    shape = trim_white(shape)
    shape.save(OUTPUT_DIR / f"shape_{sid:02d}.png")
    print(f"  Saved: shape_{sid:02d}.png ({shape.size[0]}x{shape.size[1]})")

print("\n All 16 shapes extracted successfully!")
doc.close()