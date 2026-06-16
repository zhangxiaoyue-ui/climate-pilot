# ClimatePilot

AI 天气行动助手 —— 不是天气预报，而是告诉你怎么穿、要不要出门、需要准备什么。

## 定位

帮助 18-35 岁城市年轻人回答每日穿搭和出行决策。

## 快速启动

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 OPENAI_API_KEY 和 AMAP_API_KEY

# 2. 启动后端
cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000

# 3. 启动前端
cd frontend && npm run dev
```

前端: http://localhost:3000
后端: http://localhost:8000
API 文档: http://localhost:8000/docs

## 架构

```
用户请求 → FastAPI → Agent Orchestrator
                        ├── WeatherAgent  (天气获取+缓存)
                        ├── RiskAgent     (风险识别)
                        ├── MemoryAgent   (用户记忆)
                        └── OutfitAgent   (穿搭建议)
                             ↓
                        JSON Response → Next.js 前端
```

## 技术栈

| 层 | 技术 |
|----|------|
| 前端 | Next.js 14 + Tailwind CSS + TypeScript |
| 后端 | FastAPI + Python 3.12 |
| AI | DeepSeek API (OpenAI 兼容) |
| 天气 | 高德地图天气 API |
| 存储 | JSON 文件 (MVP) → PostgreSQL (Prod) |

## 项目结构

```
climate-pilot/
├── frontend/          # Next.js 前端
├── backend/           # FastAPI 后端
│   └── app/
│       ├── agents/    # 多 Agent 核心
│       ├── prompts/   # Prompt 模板
│       ├── services/  # 基础设施
│       ├── eval/      # 评估系统
│       └── routers/   # API 路由
├── scripts/           # 工具脚本
└── docs/              # 文档
```

## 文档

### 产品
- [PRD 产品需求文档](docs/PRD.md) — 产品定位、用户分析、版本规划
- [竞品分析报告](docs/COMPETITOR_ANALYSIS.md) — 墨迹/彩云/ChatGPT 拆解与差异化
- [用户画像分析](docs/USER_PERSONAS.md) — 4 类核心用户分群与产品策略
- [产品指标看板](docs/METRICS_DASHBOARD.md) — 北极星指标、看板布局、告警规则

### AI & 工程
- [Prompt 迭代实验报告](docs/PROMPT_EXPERIMENTS.md) — OutfitAgent/RiskAgent V1→V2 评分对比
- [评估体系设计](docs/EVAL_DESIGN.md) — 4 维评分体系与测试用例设计
- [降级策略决策](docs/DEGRADATION_STRATEGY.md) — 各 Agent 降级路径与 tradeoff
- [反馈闭环设计](docs/FEEDBACK_LOOP.md) — 收集→分析→迭代完整链路
- [API 文档](docs/API.md) — 接口规范与示例
- [Prompt 设计](docs/PROMPTS.md) — 各 Agent prompt 模板与规则注入
