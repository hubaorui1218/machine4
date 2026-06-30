import openai
from dotenv import load_dotenv
import os
load_dotenv()
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
JUDGE_MODEL = os.getenv("JUDGE_MODEL")

class LLMJudge:
    def judge_answer(self, question: str, predicted: str, ground_truth: str) -> dict:
        prompt = f"""判断模型答案是否与标准答案数值相等，仅输出JSON {{match:bool, reason:str}}
题目：{question}
模型输出：{predicted}
标准答案：{ground_truth}
仅数值相等即判定match=true，忽略文字差异。
"""
        resp = client.chat.completions.create(model=JUDGE_MODEL, messages=[{"role":"user","content":prompt}], temperature=0)
        import json
        return json.loads(resp.choices[0].message.content)

    def human_judge_agreement(self, test_subset: list):
        """人工标注8个样本，计算裁判-人工一致性"""
        agree_count = 0
        total = len(test_subset)
        for item in test_subset:
            judge_res = self.judge_answer(item["question"], item["pred"], item["gt"])
            # 人工真值（示例）
            human_label = abs(float(item["pred"]) - float(item["gt"])) < 0.01
            if judge_res["match"] == human_label:
                agree_count +=1
        return round(agree_count / total, 3)