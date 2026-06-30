import jsonlines
import time
import os
from dotenv import load_dotenv
from pydantic import BaseModel
load_dotenv()
TRACE_DIR = os.getenv("TRACE_DIR")
os.makedirs(TRACE_DIR, exist_ok=True)

class TraceEvent(BaseModel):
    timestamp: float
    strategy: str
    problem_id: str
    step_type: str
    inputs: dict
    outputs: dict
    token_usage: dict | None = None
    latency_ms: float | None = None

class StructuredTracer:
    def __init__(self):
        self.trace_file = os.path.join(TRACE_DIR, "run_traces.jsonl")

    def _write_event(self, event: TraceEvent):
        with jsonlines.open(self.trace_file, mode="a") as writer:
            writer.write(event.model_dump())

    def log_llm_call(self, strategy: str, problem_id: str, step_type: str, inputs: list, outputs: str, token_usage: dict):
        evt = TraceEvent(
            timestamp=time.time(), strategy=strategy, problem_id=problem_id, step_type="llm_" + step_type,
            inputs={"messages": inputs}, outputs={"content": outputs}, token_usage=token_usage
        )
        self._write_event(evt)

    def log_tool_call(self, strategy: str, problem_id: str, step_type: str, inputs: dict, outputs: dict):
        evt = TraceEvent(
            timestamp=time.time(), strategy=strategy, problem_id=problem_id, step_type="tool_" + step_type,
            inputs=inputs, outputs=outputs
        )
        self._write_event(evt)