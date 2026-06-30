import jsonlines
import os
from dotenv import load_dotenv
from strategies import StrategyRegistry
from observability.tracer import StructuredTracer
from eval.golden_set import load_golden_set
load_dotenv()
TRACE_DIR = os.getenv("TRACE_DIR")

class TraceReplayer:
    def replay_trace(self, trace_problem_id: str):
        """根据problem_id重放单条题目，切换策略对比"""
        golden = load_golden_set()
        target_problem = next(p for p in golden if p["problem_id"] == trace_problem_id)
        print(f"===== 重放题目 {trace_problem_id}: {target_problem['question']} =====")
        tracer = StructuredTracer()
        # 循环所有策略重放
        for strat_name in StrategyRegistry.list_all():
            strat = StrategyRegistry.get_strategy(strat_name, tracer)
            output = strat.solve(trace_problem_id, target_problem["question"])
            print(f"\n【策略 {strat_name}】答案：{output.final_answer}，耗时{output.latency_s:.2f}s")