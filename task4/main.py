import argparse
import json
from dotenv import load_dotenv
from strategies.base_strategy import StrategyRegistry
from eval.eval_harness import EvalHarness
from observability.trace_replay import TraceReplayer
from eval.baseline_tracker import BaselineTracker

load_dotenv()

def run_full_evaluation():
    print("===== 启动完整评测流水线 =====")
    harness = EvalHarness()
    # 运行全部3种策略
    strategies = ["react", "plan_execute", "tree_of_thought"]
    results = harness.run_all_strategies(strategies)
    # 输出统计指标、95%置信区间、Win矩阵
    harness.print_summary(results)
    # 写入基准文件
    tracker = BaselineTracker()
    tracker.save_new_baseline(results)
    print(f"基准结果已保存至 baseline.json")

def compare_baseline():
    tracker = BaselineTracker()
    delta = tracker.compare_latest_vs_baseline()
    print("===== 新旧基准指标差值 =====")
    print(json.dumps(delta, indent=2))

def replay_single_trace(trace_id: str):
    replayer = TraceReplayer()
    replayer.replay_trace(trace_id)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-full-eval", action="store_true", help="完整执行评测")
    parser.add_argument("--compare-baseline", action="store_true", help="对比历史基准")
    parser.add_argument("--replay-trace", type=str, help="传入trace_id重放单条问题")
    args = parser.parse_args()

    if args.run_full_eval:
        run_full_evaluation()
    elif args.compare_baseline:
        compare_baseline()
    elif args.replay_trace:
        replay_single_trace(args.replay_trace)
    else:
        print("参数说明：")
        print("make eval 或 python main.py --run-full-eval")
        print("make replay trace_id=xxx 或 python main.py --replay-trace xxx")