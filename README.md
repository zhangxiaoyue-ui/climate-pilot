# ClimatePilot — AI 天气行动助手

> 不是天气预报，而是告诉你怎么穿、要不要出门、需要准备什么。

> 截图占位：`screenshots/app.png` — 完整穿搭建议页面（天气摘要 + 穿搭卡片 + 风险提醒）【需手动截图放置】

---

## 解决的真正问题

天气预报 App 告诉你"明天 18-25°C"，但你不确定穿卫衣会不会热、需不需要带伞、晚上降温要不要多带一件。ClimatePilot 给出可直接执行的建议：穿什么衣服、带什么东西、什么时段出门最舒服。

**一句话**：把天气数据转化为穿搭和出行行动指令。

---

## 核心设计决策

### 问题 1：单 Agent 不够好？为什么用 5 个 Agent？

早期尝试让一个 Agent 直接从天气数据生成穿搭建议。结果是 **OutfitAgent 得分只有 68/100**。分析发现 LLM 同时做"理解天气→识别风险→回忆偏好→推荐衣物"这些事会漏步骤，尤其是风险覆盖（下雨不提醒带伞、大风不推荐防风外套）。

于是把流程拆成 5 个独立 Agent：

```
WeatherAgent → RiskAgent → MemoryAgent → OutfitAgent → CriticAgent
  (数据)        (风险)       (偏好)        (穿搭)        (校验)
```

每个 Agent 只做一件事，比如 RiskAgent 专门识别风险（低温/大风/暴雨/紫外线），输出结构化的风险标签。OutfitAgent 收到的是"22°C + 有雨风险 + 用户怕冷"而不是原始天气 JSON — 这让 OutfitAgent 可以专注于穿搭本身。

**结果**：拆分后的 pipeline 比单 Agent 提升了 15+ 分。

### 问题 2：为什么选 DeepSeek 而不是 GPT-4o？

| | GPT-4o | DeepSeek V4 |
|---|---|---|
| 输出价格 ($/1M token) | $10 | $0.42 |
| 中文穿搭建议质量 | ★★★★★ | ★★★★★ |
| 结构化输出稳定性 | ★★★★★ | ★★★★☆ |

**核心原因是成本结构**。一次请求走 4 个 LLM Agent（Risk + Outfit + Critic + fallback），总 token ~2000。用 GPT-4o 单次成本 $0.02，DeepSeek $0.001。对于 C 端免费产品，这是日均 $200 vs $10 的差距。

DeepSeek 在中文穿搭领域的输出质量和 GPT-4o 差距在可接受范围（5 个 eval 用例分差 < 3 分），且通过 OpenAI 兼容 API 接入，未来切换成本几乎为零。

### 问题 3：LLM 失败怎么办？

所有 LLM 调用都有降级方案，确保 **100% 可用**：

| Agent | 主路径 | 降级 |
|-------|--------|------|
| RiskAgent | gpt-4o-mini 推理 | 规则引擎（温度区间→风险标签） |
| MemoryAgent | 数据库查询 | 空 adaptation_hints（不阻塞） |
| OutfitAgent | gpt-4o-mini 生成 | 温度区间查表 → 基础推荐 |
| CriticAgent | gpt-4o-mini 校验 | 跳过校验，直接返回 |

规则引擎是根据温度区间硬编码的风险阈值和衣物映射表 — 虽不够个性化，但能保证"不出错"。线上降级率目标控制在 5% 以内。

---

## Prompt 迭代实验

### OutfitAgent V1 → V2：从 68 分到 85 分（+25%）

**V1 的问题**：只告诉 LLM"你是穿搭顾问"，没有给"什么温度穿什么"的参照系。LLM 靠训练数据里的常识判断，经常在冬天推荐"外套"这种模糊品类，不具体到羽绒服还是棉服。

**V2 三个改动**：
1. **注入温度-衣物映射表**（`<5°C → 羽绒服+加绒裤` 等 6 个区间的具体品类）
2. **用户偏好规则化**（怕冷→按更低 3°C 穿着，极简→避免花哨配饰）
3. **3 个 Few-shot 示例**（覆盖不同温度/风格/通勤方式）

| 维度 | V1 | V2 | 变化 |
|------|----|----|------|
| 天气匹配度 | 22/35 | 30/35 | +8 |
| 风险覆盖 | 18/30 | 26/30 | +8 |
| 偏好一致性 | 14/20 | 17/20 | +3 |
| 输出完整性 | 14/15 | 12/15 | -2 |

**发现**：映射表直接解决了温度匹配不准的问题。但输出完整性反而下降（太多规则约束导致 LLM 偶尔漏了 reasoning 字段）。

### 关键认知

> **显式知识注入 > 依赖模型常识**。告诉 LLM"温度<5°C 推荐羽绒服"比告诉它"你是个优秀的穿搭顾问"有效得多。
>
> **每次改 prompt 必须跑 eval。** V2→V3 有一次改完评分反而降了 3 分。不跑 eval 就上线的话，用户就是你的评测员。

详见 [Prompt 实验报告](docs/PROMPT_EXPERIMENTS.md)。

---

## 评估体系：怎么定义"好的穿搭建议"？

**4 维评分 = 天气匹配(35%) + 风险覆盖(30%) + 偏好一致(20%) + 输出完整(15%)**

前 3 个维度用规则评分（快、免费、可复现），偏好一致性里的"风格匹配度"用 LLM-as-Judge（覆盖主观维度）。

20 个测试用例覆盖温度×降水×风力×性别×怕冷度×风格×通勤方式的关键组合。Smoke 5 个用例快速回归，Full 20 个全面评估。

当前 Smoke 平均分：**91.2 分**（5/5 通过）。

详见 [评估体系设计](docs/EVAL_DESIGN.md)。

---

## 架构概览

```
用户请求 (lat, lng, date, user_id)
    │
    ▼
FastAPI Orchestrator
    │
    ├── WeatherAgent ──── 高德天气 API（带缓存，TTL 1h）
    ├── RiskAgent ────── 风险识别（LLM → 降级规则引擎）
    ├── MemoryAgent ──── 用户画像 + 近期反馈
    ├── OutfitAgent ──── 穿搭建议生成
    └── CriticAgent ──── 一致性校验（confidence<60→重试）
    │
    ▼
JSON Response → Next.js 前端
```

- **前端**：Next.js 14 App Router + Tailwind CSS
- **后端**：FastAPI + SQLAlchemy + SQLite/PostgreSQL
- **AI**：DeepSeek V4（OpenAI 兼容 API）
- **部署**：Vercel（前端）+ Railway（后端）

---

## 本地运行

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 填入 OPENAI_API_KEY / OPENAI_BASE_URL 和 AMAP_API_KEY

# 2. 启动后端
cd backend && pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000

# 3. 启动前端
cd frontend && npm install && npm run dev
```

前端: http://localhost:3000 | 后端: http://localhost:8000 | API 文档: http://localhost:8000/docs

---

## 文档索引

**产品 & 策略**
- [PRD 产品需求文档](docs/PRD.md)
- [竞品分析报告](docs/COMPETITOR_ANALYSIS.md)
- [用户画像分析](docs/USER_PERSONAS.md)
- [产品指标看板](docs/METRICS_DASHBOARD.md)

**AI & 工程**
- [Prompt 迭代实验报告](docs/PROMPT_EXPERIMENTS.md) — OutfitAgent/RiskAgent V1→V2 评分对比
- [评估体系设计](docs/EVAL_DESIGN.md) — 4 维评分 + 测试用例
- [降级策略决策](docs/DEGRADATION_STRATEGY.md) — 各 Agent 降级路径
- [反馈闭环设计](docs/FEEDBACK_LOOP.md)
- [API 文档](docs/API.md)
- [Prompt 设计文档](docs/PROMPTS.md)

---

## 其他 AI 产品

- [出行助手](https://github.com/zhangxiaoyue-ui/travel-assistant) — AI 旅行路线规划，粘贴攻略链接 → 地图路线 → 导出高德导航
- [MoodTune AI](https://github.com/zhangxiaoyue-ui/moodtune-ai) — 情绪音乐推荐，输入心情 → AI 推荐歌曲 → 网易云收听

---

## License

MIT
