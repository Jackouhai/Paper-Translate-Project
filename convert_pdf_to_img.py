import fitz  # pymupdf
from PIL import Image
import os

def pdf_to_images(pdf_path, output_dir, dpi=300):
    os.makedirs(output_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    for page_num in range(len(doc)):
        page = doc[page_num]
        zoom = dpi / 72  # 72 là default DPI của PDF
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img.save(f"{output_dir}/page_{page_num+1}.png")
    print("Convert xong!")

# Ví dụ dùng
pdf_to_images("/home/bocchi/Work/DeepSeek-OCR/kiem-nghiem-duoc-pham_1.pdf", "/home/bocchi/Work/DeepSeek-OCR/img")