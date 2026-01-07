from vllm import LLM, SamplingParams
from vllm.model_executor.models.deepseek_ocr import NGramPerReqLogitsProcessor
from PIL import Image
import os

# Load model
llm = LLM(
    model="deepseek-ai/DeepSeek-OCR",
    enable_prefix_caching=False,
    mm_processor_cache_gb=0,
    logits_processors=[NGramPerReqLogitsProcessor]
)

prompt = "<image>\nConvert the document to markdown."

sampling_params = SamplingParams(
    temperature=0.0,
    max_tokens=8192,
    skip_special_tokens=False
)

image_folder = "/home/bocchi/Work/DeepSeek-OCR/img"

# Duyệt folder bình thường (không sort, giữ nguyên thứ tự hệ thống trả về)
all_files = os.listdir(image_folder)

# Lọc chỉ file ảnh và tạo full path luôn
image_paths = []  # Danh sách full path để dùng sau
for filename in all_files:
    if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
        full_path = os.path.join(image_folder, filename)
        if os.path.isfile(full_path):  # Đảm bảo là file thật
            image_paths.append(full_path)

if not image_paths:
    print("Không tìm thấy image nào trong folder!")
    exit()

print(f"Tìm thấy {len(image_paths)} images, đang xử lý batch...")

# Chuẩn bị batch inputs
inputs = []
for path in image_paths:
    image = Image.open(path).convert("RGB")
    inputs.append({"prompt": prompt, "multi_modal_data": {"image": image}})

# Chạy inference
outputs = llm.generate(inputs, sampling_params)

# Lưu kết quả
result_folder = "result_md"
os.makedirs(result_folder, exist_ok=True)

for i, (path, output) in enumerate(zip(image_paths, outputs)):
    markdown_text = output.outputs[0].text.strip()
    
    # Lấy tên file gốc để đặt tên .md
    base_name = os.path.basename(path)
    file_name = os.path.splitext(base_name)[0] + ".md"
    output_path = os.path.join(result_folder, file_name)
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(markdown_text)
    
    print(f"Page {i+1} ({base_name}) done! → {output_path}")

print(f"Hoàn thành! Tất cả file Markdown lưu trong folder: {result_folder}")