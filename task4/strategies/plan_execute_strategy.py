import time
import openai
from dotenv import load_dotenv
from strategies.base_strategy import BaseStrategy, StrategyRegistry, StrategyOutput
from tools.calculator import calculator_tool
import os
load_dotenv()
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
SOLVER_MODEL = os.getenv("SOLVER_MODEL")

@StrategyRegistry.register("plan_execute")
class PlanExecuteStrategy(BaseStrategy):
    name = "plan_execute"
    def solve(self, problem_id: str, question: str) -> StrategyOutput:
        start_ts = time.time()
        reasoning_steps = []
        token_in = 0
        token_out = 0
        # Step1：生成分步规划
        plan_prompt = f"为数学题生成有序分步计划，仅输出步骤列表：{question}"
        plan_resp = client.chat.completions.create(model=SOLVER_MODEL, messages=[{"role":"user","content":plan_prompt}])
        self.tracer.log_llm_call(self.name, problem_id, "plan_generation", [plan_prompt], plan_resp.choices[0].message.content, plan_resp.usage.model_dump())
        token_in += plan_resp.usage.prompt_tokens
        token_out += plan_resp.usage.completion_tokens
        plan = plan_resp.choices[0].message.content
        reasoning_steps.append({"stage": "plan", "content": plan})
        # Step2：逐步骤执行，调用计算器
        execute_prompt = f"按以下计划计算，使用calculator(表达式)：\n{plan}\n题目：{question}"
        exec_resp = client.chat.completions.create(model=SOLVER_MODEL, messages=[{"role":"user","content":execute_prompt}])
        self.tracer.log_llm_call(self.name, problem_id, "plan_execution", [execute_prompt], exec_resp.choices[0].message.content, exec_resp.usage.model_dump())
        token_in += exec_resp.usage.prompt_tokens
        token_out += exec_resp.usage.completion_tokens
        exec_text = exec_resp.choices[0].message.content
        reasoning_steps.append({"stage": "execute", "content": exec_text})
        final_ans = exec_text.split("FinalAnswer=")[-1].strip() if "FinalAnswer=" in exec_text else "failed"
        latency = time.time() - start_ts
        cost = (token_in * 0.5 / 1_000_000) + (token_out * 1.5 / 1_000_000)
        return StrategyOutput(
            problem_id=problem_id, final_answer=final_ans, reasoning_trace=reasoning_steps,
            token_usage={"in": token_in, "out": token_out}, latency_s=latency, cost_usd=cost
        )