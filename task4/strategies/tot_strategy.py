import time
import openai
from dotenv import load_dotenv
from strategies.base_strategy import BaseStrategy, StrategyRegistry, StrategyOutput
import os
load_dotenv()
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
SOLVER_MODEL = os.getenv("SOLVER_MODEL")

@StrategyRegistry.register("tree_of_thought")
class TreeOfThoughtStrategy(BaseStrategy):
    name = "tree_of_thought"
    def solve(self, problem_id: str, question: str) -> StrategyOutput:
        start_ts = time.time()
        reasoning_steps = []
        token_in = 0
        token_out = 0
        # ToT 每步生成2个分支，打分筛选最优路径
        root_prompt = f"数学题：{question}，生成2个不同解题第一步，给每个分支打分(0-10)，格式Branch1:xxx | Score:x"
        root_resp = client.chat.completions.create(model=SOLVER_MODEL, messages=[{"role":"user","content":root_prompt}])
        self.tracer.log_llm_call(self.name, problem_id, "tot_root_branch", [root_prompt], root_resp.choices[0].message.content, root_resp.usage.model_dump())
        token_in += root_resp.usage.prompt_tokens
        token_out += root_resp.usage.completion_tokens
        reasoning_steps.append({"tree_depth": 0, "branches": root_resp.choices[0].message.content})
        # 最优分支延伸计算最终答案
        branch_prompt = f"基于最优分支完整求解题目，输出FinalAnswer=数字：{question}\n分支：{root_resp.choices[0].message.content}"
        final_resp = client.chat.completions.create(model=SOLVER_MODEL, messages=[{"role":"user","content":branch_prompt}])
        self.tracer.log_llm_call(self.name, problem_id, "tot_final_solve", [branch_prompt], final_resp.choices[0].message.content, final_resp.usage.model_dump())
        token_in += final_resp.usage.prompt_tokens
        token_out += final_resp.usage.completion_tokens
        reasoning_steps.append({"tree_depth": 1, "final_path": final_resp.choices[0].message.content})
        final_ans = final_resp.choices[0].message.content.split("FinalAnswer=")[-1].strip() if "FinalAnswer=" in final_resp.choices[0].message.content else "failed"
        latency = time.time() - start_ts
        cost = (token_in * 0.5 / 1_000_000) + (token_out * 1.5 / 1_000_000)
        return StrategyOutput(
            problem_id=problem_id, final_answer=final_ans, reasoning_trace=reasoning_steps,
            token_usage={"in": token_in, "out": token_out}, latency_s=latency, cost_usd=cost
        )