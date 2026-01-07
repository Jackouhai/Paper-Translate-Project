#!/usr/bin/env python3
"""
DeepSeek-OCR for PDF using upstream vLLM with full features
Based on original run_dpsk_ocr_pdf.py but adapted for vLLM nightly
"""

import os
import sys
import fitz
import io
import re
from pathlib import Path
from PIL import Image
from tqdm import tqdm
import numpy as np

# Must set before importing vllm
os.environ['VLLM_USE_V1'] = '0'

from vllm import LLM, SamplingParams
from vllm.model_executor.models.deepseek_ocr import NGramPerReqLogitsProcessor

# Configuration
BASE_SIZE = 1024
IMAGE_SIZE = 640
MAX_CONCURRENCY = 100
DPI = 144
SKIP_REPEAT = True

def pdf_to_images_high_quality(pdf_path, dpi=DPI):
    """Convert PDF to high quality images"""
    images = []
    pdf_document = fitz.open(pdf_path)
    
    zoom = dpi / 72.0
    matrix = fitz.Matrix(zoom, zoom)
    
    print(f"Converting PDF: {pdf_path}")
    for page_num in tqdm(range(pdf_document.page_count), desc="Converting pages"):
        page = pdf_document[page_num]
        pixmap = page.get_pixmap(matrix=matrix, alpha=False)
        Image.MAX_IMAGE_PIXELS = None
        
        img_data = pixmap.tobytes("png")
        img = Image.open(io.BytesIO(img_data))
        
        if img.mode in ('RGBA', 'LA'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background
        
        images.append(img)
    
    pdf_document.close()
    return images

def extract_image_refs(text):
    """Extract image references from grounding tags"""
    pattern = r'(<\|ref\|>image<\|/ref\|><\|det\|>(.*?)<\|/det\|>)'
    matches = re.findall(pattern, text, re.DOTALL)
    return matches

def extract_coordinates(det_text, image_width, image_height):
    """Extract and denormalize coordinates from detection text"""
    try:
        cor_list = eval(det_text)
        denormalized = []
        for coords in cor_list:
            x1, y1, x2, y2 = coords
            x1 = int(x1 / 999 * image_width)
            y1 = int(y1 / 999 * image_height)
            x2 = int(x2 / 999 * image_width)
            y2 = int(y2 / 999 * image_height)
            denormalized.append((x1, y1, x2, y2))
        return denormalized
    except Exception as e:
        print(f"  ⚠ Error parsing coordinates: {e}")
        return []

def extract_and_save_images(page_image, image_refs, page_num, images_dir):
    """Extract images from page based on grounding coordinates"""
    image_width, image_height = page_image.size
    extracted_count = 0
    
    for ref_idx, (full_match, det_text) in enumerate(image_refs):
        coords_list = extract_coordinates(det_text, image_width, image_height)
        
        for coord_idx, (x1, y1, x2, y2) in enumerate(coords_list):
            try:
                # Crop and save image
                cropped = page_image.crop((x1, y1, x2, y2))
                img_filename = f"page_{page_num}_img_{ref_idx}_{coord_idx}.jpg"
                img_path = images_dir / img_filename
                cropped.save(img_path, quality=95)
                extracted_count += 1
            except Exception as e:
                print(f"  ⚠ Failed to extract image from page {page_num}: {e}")
    
    return extracted_count

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_deepseek_ocr_pdf_full.py <path_to_pdf> [output_dir]")
        print("\nExample:")
        print("  python run_deepseek_ocr_pdf_full.py document.pdf")
        print("  python run_deepseek_ocr_pdf_full.py document.pdf ./results")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    output_dir = Path(sys.argv[2] if len(sys.argv) > 2 else "./ocr_output")
    
    # Create output directories
    output_dir.mkdir(exist_ok=True)
    result_md_dir = output_dir / "result_md"
    result_md_dir.mkdir(exist_ok=True)
    images_dir = output_dir / "images"
    images_dir.mkdir(exist_ok=True)
    
    print("\n" + "="*60)
    print("DeepSeek-OCR PDF Processor (Upstream vLLM)")
    print("="*60)
    
    # Step 1: Convert PDF to images
    print(f"\n[Step 1] Converting PDF to images (DPI={DPI})...")
    images = pdf_to_images_high_quality(pdf_path, dpi=DPI)
    print(f"✓ Converted {len(images)} pages")
    
    # Step 2: Load model
    print("\n[Step 2] Loading DeepSeek-OCR model...")
    llm = LLM(
        model="deepseek-ai/DeepSeek-OCR",
        enable_prefix_caching=False,
        mm_processor_cache_gb=0,
        logits_processors=[NGramPerReqLogitsProcessor],
        max_model_len=8192,
        max_num_seqs=MAX_CONCURRENCY,
        gpu_memory_utilization=0.9,
    )
    print("✓ Model loaded")
    
    # Step 3: Prepare batch inputs
    print(f"\n[Step 3] Preparing {len(images)} pages for batch processing...")
    
    # Use grounding prompt like original for better structure
    prompt = "<image>\n<|grounding|>Convert the document to markdown."
    # Alternative prompts:
    # prompt = "<image>\nFree OCR."  # Simple OCR
    # prompt = "<image>\n<|grounding|>OCR this image."  # With grounding
    
    batch_inputs = []
    for image in tqdm(images, desc="Preparing images"):
        batch_inputs.append({
            "prompt": prompt,
            "multi_modal_data": {"image": image}
        })
    
    # Configure sampling with ngram logits processor
    sampling_params = SamplingParams(
        temperature=0.0,
        max_tokens=8192,
        skip_special_tokens=False,
        include_stop_str_in_output=True,
        extra_args=dict(
            ngram_size=20,  # Same as original
            consecutive_duplicate_detection=True,
            min_matching_ngram_repeat=2
        )
    )
    
    # Step 4: Run OCR
    print(f"\n[Step 4] Running OCR on {len(images)} pages...")
    print(f"  Concurrency: {MAX_CONCURRENCY} sequences")
    print(f"  This may take several minutes...\n")
    
    outputs = llm.generate(batch_inputs, sampling_params)
    
    # Step 5: Process and save results
    print("\n[Step 5] Processing results...")
    
    pdf_basename = Path(pdf_path).stem
    merged_content = []
    skipped_pages = []
    total_extracted_images = 0
    
    for idx, (output, img) in enumerate(tqdm(zip(outputs, images), total=len(images), desc="Saving results")):
        page_num = idx + 1
        content = output.outputs[0].text
        
        # Check for repeat detection (no EOS token)
        if '<｜end▁of▁sentence｜>' in content:
            content = content.replace('<｜end▁of▁sentence｜>', '')
        else:
            if SKIP_REPEAT:
                skipped_pages.append(page_num)
                print(f"  ⚠ Skipped page {page_num} (incomplete/repeated content)")
                continue
        
        # Extract images from grounding tags
        image_refs = extract_image_refs(content)
        if image_refs:
            extracted = extract_and_save_images(img, image_refs, page_num, images_dir)
            total_extracted_images += extracted
            
            # Replace grounding tags with markdown image links
            for ref_idx, (full_match, det_text) in enumerate(image_refs):
                coords_list = extract_coordinates(det_text, img.size[0], img.size[1])
                for coord_idx in range(len(coords_list)):
                    img_filename = f"page_{page_num}_img_{ref_idx}_{coord_idx}.jpg"
                    img_link = f"![Image {ref_idx}_{coord_idx}](images/{img_filename})"
                    content = content.replace(full_match, img_link, 1)
        
        # Save individual page
        page_file = result_md_dir / f"page_{page_num}.md"
        with open(page_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Add to merged content
        page_separator = f"\n\n{'='*60}\n--- Page {page_num} ---\n{'='*60}\n\n"
        merged_content.append(page_separator + content)
    
    # Save merged markdown
    merged_file = output_dir / f"{pdf_basename}_merged.md"
    with open(merged_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(merged_content))
    
    # Save detailed results with grounding tags
    if "<|ref|>" in '\n'.join([o.outputs[0].text for o in outputs]):
        detailed_file = output_dir / f"{pdf_basename}_with_grounding.md"
        with open(detailed_file, 'w', encoding='utf-8') as f:
            for idx, output in enumerate(outputs):
                page_num = idx + 1
                f.write(f"\n\n{'='*60}\n--- Page {page_num} (with grounding tags) ---\n{'='*60}\n\n")
                f.write(output.outputs[0].text)
        print(f"  ✓ Saved detailed output with grounding tags: {detailed_file}")
    
    # Print summary
    print("\n" + "="*60)
    print("PROCESSING COMPLETE")
    print("="*60)
    print(f"  Total pages: {len(images)}")
    print(f"  Processed: {len(images) - len(skipped_pages)}")
    if skipped_pages:
        print(f"  Skipped: {len(skipped_pages)} (pages: {skipped_pages})")
    if total_extracted_images > 0:
        print(f"  Extracted images: {total_extracted_images}")
    print(f"\n  Results saved to: {output_dir}/")
    print(f"    - Individual pages: {result_md_dir}/")
    print(f"    - Merged markdown: {merged_file}")
    if total_extracted_images > 0:
        print(f"    - Extracted images: {images_dir}/")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
