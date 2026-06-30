import json
import os
BASELINE_FILE = "./baseline.json"

class BaselineTracker:
    def save_new_baseline(self, result_dict):
        with open(BASELINE_FILE, "w", encoding="utf-8") as f:
            json.dump(result_dict, f, indent=2)

    def compare_latest_vs_baseline(self):
        if not os.path.exists(BASELINE_FILE):
            return {"note": "无历史基准文件"}
        with open(BASELINE_FILE, "r") as f:
            old = json.load(f)
        delta = {}
        for strat, data in old.items():
            delta[strat] = {"accuracy_delta": round(data["accuracy"] - old[strat]["accuracy"],3)}
        return delta