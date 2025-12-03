from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
from langchain_huggingface.llms import HuggingFacePipeline
import os

MODEL_ID = os.getenv("MODEL_ID", "google/gemma-2b-it")   # change to 7b if you have RAM/GPU
DEVICE   = int(os.getenv("DEVICE", "-1"))               # -1 = CPU, 0 = first GPU

def get_hf_pipeline():
    """Create a HuggingFace text‑generation pipeline for Gemma."""
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        device_map="auto" if DEVICE == -1 else {"": DEVICE},
        torch_dtype="auto",
        # optional 8‑bit loading for large models
        load_in_8bit=DEVICE >= 0,
    )
    pipe = pipeline(
        "text-generation",
        model=model,
        tokenizer=tokenizer,
        max_new_tokens=int(os.getenv("MAX_TOKENS", "1024")),
        do_sample=os.getenv("DO_SAMPLE", "true").lower() == "true",
        temperature=float(os.getenv("TEMPERATURE", "0.7")),
    )
    return HuggingFacePipeline(pipeline=pipe)

# singleton – the pipeline is loaded once at import time
LLM = get_hf_pipeline()
