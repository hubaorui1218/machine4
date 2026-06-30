from enum import Enum
class FailureType(Enum):
    TOOL_MALFORMED = "工具返回错误格式"
    ARITHMETIC_ERROR = "计算数值错误"
    PLAN_ABANDONED = "中途放弃规划"
    JUDGE_DISAGREE = "裁判与人工标注不一致"
    INFINITE_LOOP = "推理死循环"
    HALLUCINATION = "无依据编造步骤"
    MISSING_STEP = "遗漏关键计算步骤"
    EXTRACT_FAIL = "无法提取最终答案"

class FailureClassifier:
    @staticmethod
    def classify_failure(agent_output, ground_truth):
        """根据输出与标准答案匹配失败原因归类"""
        if "calc_error" in str(agent_output.reasoning_trace):
            return FailureType.TOOL_MALFORMED
        if agent_output.final_answer != ground_truth and float(agent_output.final_answer,0) != float(ground_truth):
            return FailureType.ARITHMETIC_ERROR
        if len(agent_output.reasoning_trace) < 2:
            return FailureType.PLAN_ABANDONED
        return FailureType.HALLUCINATION