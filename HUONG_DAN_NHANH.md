# DeepSeek-OCR - Hướng dẫn cài đặt nhanh (Tiếng Việt)

## 🚀 Cài đặt nhanh (5 phút)

### 1. Cài uv (package manager nhanh)
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.cargo/env  # hoặc mở terminal mới
```

### 2. Clone và setup
```bash
cd ~/Work
git clone https://github.com/deepseek-ai/DeepSeek-OCR.git
cd DeepSeek-OCR

# Tạo virtual environment
uv venv
source .venv/bin/activate
```

### 3. Cài packages
```bash
# vLLM nightly (quan trọng!)
uv pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly

# Fix numpy
uv pip install "numpy<2.3"

# Dependencies khác
uv pip install -r requirements.txt
```

### 4. Test
```bash
# Check cài đặt
python -c "from vllm import LLM; print('✓ OK')"

# Chạy OCR test (thay path của bạn)
VLLM_USE_V1=0 uv run python run_deepseek_ocr_pdf_full.py /path/to/file.pdf
```

## 📝 Sử dụng hàng ngày

### OCR file PDF
```bash
cd ~/Work/DeepSeek-OCR
VLLM_USE_V1=0 uv run python run_deepseek_ocr_pdf_full.py /path/to/file.pdf
```

Kết quả ở folder `ocr_output/`

### OCR ảnh đơn
```bash
VLLM_USE_V1=0 uv run python run_deepseek_ocr_vllm_upstream.py image.png
```

## 🐛 Lỗi thường gặp

### Lỗi: `libcudart.so.11.0 not found`
```bash
uv pip uninstall flash-attn
uv pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly
```

### Lỗi: `Numba needs NumPy 2.2 or less`
```bash
uv pip install "numpy<2.3"
```

### Lỗi: `Engine core initialization failed`
→ Nhớ thêm `VLLM_USE_V1=0` trước lệnh

### Lỗi: Out of memory
→ Giảm DPI trong script: `DPI = 100`

## 🎓 Tips

### Tạo alias để gọi nhanh
Thêm vào `~/.bashrc`:
```bash
alias ocr-pdf='cd ~/Work/DeepSeek-OCR && VLLM_USE_V1=0 uv run python run_deepseek_ocr_pdf_full.py'
```

Dùng:
```bash
ocr-pdf /path/to/file.pdf
```

### Batch nhiều file
```bash
for pdf in *.pdf; do
    VLLM_USE_V1=0 uv run python run_deepseek_ocr_pdf_full.py "$pdf"
done
```

## 📊 Cấu hình cho PDF lớn

Sửa trong file `run_deepseek_ocr_pdf_full.py`:

```python
# Giảm DPI để xử lý nhanh hơn
DPI = 100  # mặc định 144

# Giảm concurrency nếu GPU nhỏ
MAX_CONCURRENCY = 50  # mặc định 100
```

## 🔄 Update vLLM
```bash
uv pip install -U vllm --pre --extra-index-url https://wheels.vllm.ai/nightly
```

## 📁 Kết quả output

```
ocr_output/
├── result_md/              # Markdown từng trang
│   ├── page_1.md
│   ├── page_2.md
│   └── ...
├── file_merged.md          # Gộp tất cả
└── file_with_grounding.md  # Có grounding tags
```

## 💡 Prompts khác

Trong script, đổi dòng prompt:

```python
# Default (tốt nhất cho document)
prompt = "<image>\n<|grounding|>Convert the document to markdown."

# OCR đơn giản
prompt = "<image>\nFree OCR."

# Cho figure/chart
prompt = "<image>\nParse the figure."

# Mô tả ảnh
prompt = "<image>\nDescribe this image in detail."
```

---

Có câu hỏi? Xem README_CUSTOM.md hoặc check logs:
```bash
VLLM_USE_V1=0 uv run python run_deepseek_ocr_pdf_full.py file.pdf 2>&1 | tee log.txt
```
