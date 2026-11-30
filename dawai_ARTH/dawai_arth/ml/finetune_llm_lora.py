"""OPTIONAL (needs a GPU machine, e.g. Colab):  LoRA fine-tune a small open LLM on the Dawai ARTH data
so it can understand free-form elder speech and answer with {"intent": ..., "reply_language": ...} JSON.

    pip install transformers peft trl datasets accelerate
    python generate_data.py && python finetune_llm_lora.py

Not run in the build sandbox (no GPU / no network there). The app ships with the small Naive Bayes
model from train_intent.py, which runs fully offline on the phone; this LLM is the upgrade path
(serve it from your backend, or convert to GGUF and run on-device).
"""
import json
from datasets import Dataset
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

BASE = "Qwen/Qwen2.5-0.5B-Instruct"  # small, multilingual; swap for a larger model if you have the GPU
SYSTEM = ("You are Dawai ARTH, a voice assistant for elderly Indians. Read what the person said "
          "(any Indian language, possibly misspelled by speech recognition) and return ONLY JSON {\"intent\": ..., \"reply\": \"\"}. "
          "Intents: EMERGENCY, MEDICINE_TAKEN, MEDICINE_NEXT, FIND_PHARMACY, FIND_CLINIC, CALL_NURSE, CALL_FAMILY, UNKNOWN.")

import random
rows = [json.loads(l) for l in open("data/intents.jsonl", encoding="utf-8")]
# hold out whole base phrases so a held-out score is honest (see train_intent.py)
_b = sorted({r["base"] for r in rows}); random.Random(3).shuffle(_b); _val = set(_b[: len(_b) // 5])
rows = [r for r in rows if r["base"] not in _val]
chat = [{"messages": [
    {"role": "system", "content": SYSTEM},
    {"role": "user", "content": r["text"]},
    {"role": "assistant", "content": json.dumps({"intent": r["intent"], "reply": ""}, ensure_ascii=False)},
]} for r in rows]

trainer = SFTTrainer(
    model=BASE,
    train_dataset=Dataset.from_list(chat),
    args=SFTConfig(output_dir="out/arth-lora", num_train_epochs=2, per_device_train_batch_size=8,
                   learning_rate=2e-4, logging_steps=20, save_strategy="epoch"),
    peft_config=LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
                           target_modules=["q_proj", "k_proj", "v_proj", "o_proj"]),
)
trainer.train()
trainer.save_model("out/arth-lora")
print("saved LoRA adapter to out/arth-lora")
