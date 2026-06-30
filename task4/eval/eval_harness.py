from tqdm import tqdm
from eval.golden_set import load_golden_set
from strategies import StrategyRegistry
from observability.tracer import StructuredTracer
from eval.llm_judge import LLMJudge
from eval.stats_calc import wilson_confidence_interval, win_matrix
from observability.failure_taxonomy import FailureClassifier

class EvalHarness:
    def __init__(self):
        self.golden_set = load_golden_set()
        self.tracer = StructuredTracer()
        self.judge = LLMJudge()
        self.failure_cls = FailureClassifier()

    def run_all_strategies(self, strat_names: list[str]) -> dict:
        full_results = {}
        for strat_name in strat_names:
            strat_cls = StrategyRegistry.get_strategy(strat_name, self.tracer)
            correct = 0
            total = len(self.golden_set)
            cost_total = 0
            latency_total = 0
            failure_cases = []
            for problem in tqdm(self.golden_set, desc=f"运行 {strat_name}"):
                pid = problem["problem_id"]
                q = problem["question"]
                gt = problem["ground_truth"]
                out = strat_cls.solve(pid, q)
                cost_total += out.cost_usd
                latency_total += out.latency_s
                # LLM裁判打分
                judge_res = self.judge.judge_answer(q, out.final_answer, gt)
                if judge_res["match"]:
                    correct +=1
                else:
                    failure_type = self.failure_cls.classify_failure(out, gt)
                    failure_cases.append({"pid":pid, "fail_type": failure_type.value})
            acc = correct / total
            ci_low, ci_high = wilson_confidence_interval(correct, total)
            avg_cost_per_correct = cost_total / correct if correct>0 else 0
            full_results[strat_name] = {
                "accuracy": round(acc,3),
                "95%CI": [ci_low, ci_high],
                "total_correct": correct,
                "total_samples": total,
                "total_cost_usd": round(cost_total,4),
                "avg_latency_s": round(latency_total / total,2),
                "cost_per_correct_ans": round(avg_cost_per_correct,4),
                "failures": failure_cases
            }
        # 计算Win矩阵
        mat, strat_labels = win_matrix(full_results)
        full_results["win_matrix"] = {"matrix": mat.tolist(), "labels": strat_labels}
        return full_results

    def print_summary(self, results: dict):
        print("\n===== 策略准确率 & 95%置信区间 =====")
        for s, d in results.items():
            if s == "win_matrix": continue
            print(f"{s}: Acc={d['accuracy']}, CI=[{d['95%CI'][0]},{d['95%CI'][1]}], Cost/正确答案=${d['cost_per_correct_ans']}")
        print("\n===== 两两胜负矩阵（1=本行优于本列） =====")
        wm = results["win_matrix"]
        print("标签顺序:", wm["labels"])
        for row in wm["matrix"]:
            print(row)