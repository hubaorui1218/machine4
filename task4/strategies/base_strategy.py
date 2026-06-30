from pydantic import BaseModel
from typing import Optional, Dict, Any
from observability.tracer import StructuredTracer

class StrategyOutput(BaseModel):
    problem_id: str
    final_answer: str
    reasoning_trace: list[Dict[str, Any]]
    token_usage: Dict[str, int]
    latency_s: float
    cost_usd: float

class BaseStrategy:
    name: str
    tracer: StructuredTracer

    def __init__(self, tracer: StructuredTracer):
        self.tracer = tracer

    def solve(self, problem_id: str, question: str) -> StrategyOutput:
        """统一接口：输入题目ID+问题，输出标准化结果"""
        raise NotImplementedError("子类必须实现solve方法")

# 策略注册器，自动加载所有推理方案
class StrategyRegistry:
    _registry: Dict[str, type[BaseStrategy]] = {}

    @classmethod
    def register(cls, name: str):
        def decorator(strategy_cls):
            cls._registry[name] = strategy_cls
            return strategy_cls
        return decorator

    @classmethod
    def get_strategy(cls, name: str, tracer: StructuredTracer) -> BaseStrategy:
        return cls._registry[name](tracer)

    @classmethod
    def list_all(cls) -> list[str]:
        return list(cls._registry.keys())