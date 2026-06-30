# Task4 Agentic Reasoning Lab 完整评测系统
## 1. 环境部署
1. 安装依赖：`pip install -r requirements.txt`
2. 配置.env填入OpenAI API Key
3. 一键完整评测：`make eval`
4. 对比历史基准：`make baseline-diff`
5. 重放单条题目：`make replay trace_id=gsm_0`

## 2. 系统架构ASCII图