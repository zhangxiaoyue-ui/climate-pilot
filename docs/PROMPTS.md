# ClimatePilot Prompt 设计文档

## 设计原则

| 原则 | 说明 |
|------|------|
| 中文输出 | 所有面向用户的输出使用中文 |
| 结构化输出 | 所有 LLM Agent 使用 JSON mode |
| 低温 | Risk/Critic: 0-0.1, Outfit: 0.2-0.3 |
| 上下文控制 | 每次请求 ~800 tokens input |
| 规则注入 | 温度-衣物映射直接写入 system prompt |
| 降级优先 | 每个 Agent 有对应的规则引擎 fallback |

## Agent Prompt 总览

| Agent | 模型 | 温度 | 用途 |
|-------|------|------|------|
| WeatherAgent | 无 | - | 纯 API 调用 |
| RiskAgent | gpt-4o-mini | 0.1 | 风险识别 |
| MemoryAgent | 无 | - | 纯 DB 查询 |
| OutfitAgent | gpt-4o-mini | 0.3 | 穿搭建议生成 |
| CriticAgent | gpt-4o-mini | 0.0 | 质量校验 |

## RiskAgent Prompt

**System:** 你是天气风险分析师。基于天气数据，识别可能影响用户日常活动的风险。

**输出约束:**
- 风险类型: low_temp / high_temp / strong_wind / rain / uv / temp_drop / humidity
- 严重度: 1-5
- 描述: 中文，不超过15字
- 时段: morning / afternoon / evening / all_day

**注入规则:**
- temp < 5°C → low_temp(4)
- temp > 35°C → high_temp(4)
- wind > 30km/h → strong_wind(4)
- precip > 60% → rain(4)
- uv > 8 → uv(4)

## OutfitAgent Prompt

**System:** 你是面向中国城市年轻人的穿搭顾问。推荐具体服装品类，不推荐品牌。

**温度-衣物映射表（注入 system prompt）:**
```
< 5°C:   羽绒服 | 加绒裤 | 雪地靴
5-12°C:  棉服 | 长裤 | 靴子
12-18°C: 薄外套/卫衣 | 长裤 | 运动鞋
18-24°C: 薄卫衣/衬衫 | 长裤/长裙 | 单鞋
24-30°C: T恤 | 短裤/短裙 | 凉鞋
> 30°C:  背心 | 短裤 | 凉鞋
```

**考虑因素:**
- 性别 → 服装品类倾向
- cold_tolerance → ±3-5°C 穿着调整
- dress_style → 风格关键词注入
- commute_type → 功能性建议（骑行→防风）
- activity → 场景适配（户外→防晒）

## CriticAgent Prompt

**System:** 你是质量控制专家。检查穿搭建议的一致性。

**检查维度:**
1. 服饰厚度 vs 温度
2. 风险应对 vs 携带物品
3. 用户偏好一致性
4. 内部自洽性

**评分指南:**
- 95-100: 完美
- 80-94: 基本合理
- 60-79: 需调整
- <60: 重新生成

## Fallback 规则引擎

所有 Agent 有对应的规则引擎，确保 LLM 不可用时 100% 可用：

- **WeatherAgent**: 最近 24h 缓存 → 默认城市气候
- **RiskAgent**: 规则查表（温度/风力/降水阈值）
- **OutfitAgent**: 温度区间查表 + 偏好调整
- **CriticAgent**: 默认通过 (confidence=70)
