import os
import re

# --------------------- Cấu hình ở đây ---------------------
# Thư mục chứa các file Markdown riêng lẻ (page_1.md, page_2.md, ...)
result_folder = "result_md"          # Thay đổi nếu folder của bạn khác tên

# Tên file Markdown gộp cuối cùng
full_md_path = "full_document.md"

# Phân cách giữa các trang (có thể thay bằng "" nếu không muốn dòng phân cách)
page_separator = "\n\n---\n\n"       # Hoặc "\n\n" nếu muốn đơn giản hơn
# ----------------------------------------------------------

# Kiểm tra folder tồn tại
if not os.path.exists(result_folder):
    print(f"Không tìm thấy folder: {result_folder}")
    print("Hãy chạy script OCR trước để tạo các file .md")
    exit()

# Lấy danh sách file .md trong folder
md_files = [f for f in os.listdir(result_folder) if f.lower().endswith(".md")]

if not md_files:
    print(f"Không có file .md nào trong folder {result_folder}")
    exit()

# Sort theo số trong tên file (page_1.md → page_2.md → page_10.md → ...)
md_files.sort(key=lambda x: int(re.search(r'\d+', x).group()))

print(f"Tìm thấy {len(md_files)} trang Markdown:")
for i, f in enumerate(md_files, 1):
    print(f"  {i:3d}: {f}")

# Gộp tất cả nội dung
with open(full_md_path, "w", encoding="utf-8") as full_file:
    for md_file in md_files:
        file_path = os.path.join(result_folder, md_file)
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            full_file.write(content)
            full_file.write(page_separator)  # Thêm phân cách giữa các trang

print(f"\nGộp thành công tất cả {len(md_files)} trang!")
print(f"File Markdown đầy đủ: {full_md_path}")

# Bonus: Hướng dẫn convert sang Word ngay trong terminal
print("\nĐể chuyển sang file Word (.docx), chạy một trong các lệnh sau:")
print("   1. Dùng pandoc (khuyến nghị):")
print(f"      pandoc {full_md_path} -o document.docx")
print("   2. Nếu dùng pypandoc trong Python:")
print("      Chạy file convert_to_docx.py (mình sẽ viết nếu bạn cần)")