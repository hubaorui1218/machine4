import json
import os
DATA_PATH = "./data/golden_set.json"

def build_sample_gsm8k_set():
    # 生成30道GSM8K风格数学题（满足≥20要求）
    samples = [
        {"problem_id": f"gsm_{i}", "question": f"小明有{i*2}个苹果，分给3个朋友，每人分多少？", "ground_truth": str((i*2)/3)}
        for i in range(30)
    ]
    os.makedirs("./data", exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(samples, f, indent=2)
    return samples

def load_golden_set() -> list[dict]:
    if not os.path.exists(DATA_PATH):
        return build_sample_gsm8k_set()
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)