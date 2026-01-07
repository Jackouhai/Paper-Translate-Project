#!/usr/bin/env python3
"""
DeepSeek-OCR using upstream vLLM (v0.11.1+)
Based on the official vLLM documentation
"""

from vllm import LLM, SamplingParams
from vllm.model_executor.models.deepseek_ocr import NGramPerReqLogitsProcessor
from PIL import Image
import sys

# Check if image path is provided
if len(sys.argv) < 2:
    print("Usage: python run_deepseek_ocr_vllm_upstream.py <path_to_image>")
    sys.exit(1)

image_path = sys.argv[1]

print(f"Loading model...")
# Create model instance
llm = LLM(
    model="deepseek-ai/DeepSeek-OCR",
    enable_prefix_caching=False,
    mm_processor_cache_gb=0,
    logits_processors=[NGramPerReqLogitsProcessor]
)

# Prepare input with your image file
print(f"Loading image: {image_path}")
image = Image.open(image_path).convert("RGB")
prompt = "<image>\nFree OCR."

model_input = [
    {
        "prompt": prompt,
        "multi_modal_data": {"image": image}
    }
]

sampling_param = SamplingParams(
    temperature=0.0,
    max_tokens=8192,
    # ngram logit processor args
    extra_args=dict(
        ngram_size=4,
        consecutive_duplicate_detection=True,
        min_matching_ngram_repeat=2
    )
)

print("Running OCR...")
outputs = llm.generate(model_input, sampling_param)

for output in outputs:
    print("\n" + "="*50)
    print("OCR Result:")
    print("="*50)
    print(output.outputs[0].text)
    print("="*50)
