import time
import openai
from dotenv import load_dotenv
from strategies.base_strategy import BaseStrategy, StrategyRegistry, StrategyOutput
from tools.calculator import calculator_tool
import os
load_dotenv()
client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
SOLVER_MODEL = os.getenv("SOLVER_MODEL")

@StrategyRegistry.register("react")
class ReActStrategy(BaseStrategy):
    name = "react"
    def solve(self, problem_id: str, question: str) -> StrategyOutput:
        start_ts = time.time()
        reasoning_steps = []
        token_in = 0
        token_out = 0
        messages = [{"role": "system", "content": "ReAct循环：交替思考(Thought)、工具调用(Action=calculator(表达式))、观察(Observation)，直到算出最终答案FinalAnswer=数字"}]
        messages.append({"role": "user", "content": question})
        max_loop = 6
        final_ans = None
        for loop in range(max_loop):
            # LLM调用追踪
            llm_resp = client.chat.completions.create(model=SOLVER_MODEL, messages=messages)
            self.tracer.log_llm_call(
                strategy=self.name, problem_id=problem_id, step_type="llm_react_loop",
                inputs=messages, outputs=llm_resp.choices[0].message.content,
                token_usage=llm_resp.usage.model_dump()
            )
            token_in += llm_resp.usage.prompt_tokens
            token_out += llm_resp.usage.completion_tokens
            content = llm_resp.choices[0].message.content
            reasoning_steps.append({"loop": loop, "content": content})
            if "FinalAnswer=" in content:
                final_ans = content.split("FinalAnswer=")[-1].strip()
                break
            # 解析计算器工具调用
            if "calculator(" in content:
                expr = content.split("calculator(")[1].split(")")[0]
                calc_result = calculator_tool(expr)
                self.tracer.log_tool_call(
                    strategy=self.name, problem_id=problem_id, step_type="calculator",
                    inputs={"expression": expr}, outputs={"result": calc_result}
                )
                messages.append({"role": "assistant", "content": content})
                messages.append({"role": "user", "content": f"Observation: {calc_result}"})
        latency = time.time() - start_ts
        cost = (token_in * 0.5 / 1_000_000) + (token_out * 1.5 / 1_000_000)
        return StrategyOutput(
            problem_id=problem_id, final_answer=final_ans or "failed",
            reasoning_trace=reasoning_steps, token_usage={"in": token_in, "out": token_out},
            latency_s=latency, cost_usd=cost
        )