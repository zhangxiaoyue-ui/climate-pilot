# ClimatePilot — UI 设计文档

> 技术：Next.js 14 + Tailwind CSS | 风格：白色轻量工具型

---

## 一、设计系统

### 配色

| 用途 | Tailwind | 色值 |
|------|----------|------|
| 页面背景 | `bg-gray-50` | `#f9fafb` |
| 卡片背景 | `bg-white` | `#ffffff` |
| 卡片边框 | `border-gray-100` | `#f3f4f6` |
| 主色调 | `primary-600` | `#2563eb`（蓝） |
| 主色浅底 | `primary-50` | `#eff6ff` |
| 辅色 | `warm-500` | `#f59e0b`（琥珀） |
| 文字主色 | 默认黑 | `#111827` |
| 文字辅色 | `text-gray-500` / `text-gray-400` | 中灰/浅灰 |
| 成功绿 | `text-green-600` / `bg-green-50` | 语义化 |
| 警告黄 | `text-yellow-600` / `bg-yellow-50` | 语义化 |
| 错误红 | `text-red-600` / `bg-red-50` | 语义化 |
| 严重红 | `text-orange-600` | 语义化 |

### 字体

- 系统字体栈，中文优先
- 温度数字：`text-4xl font-bold`
- 卡片标题：`text-lg font-semibold`
- 正文：默认 `text-sm` / `text-base`

### 组件基类（globals.css）

```css
.card        — bg-white rounded-2xl shadow-sm border border-gray-100 p-5
.btn-primary — bg-primary-600 text-white px-6 py-3 rounded-xl font-medium
               hover:bg-primary-700 active:scale-[0.98] transition-all
.input-field — w-full px-4 py-2.5 border border-gray-200 rounded-xl text-sm
               focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500
```

### 间距与圆角

- 页面最大宽度：`max-w-lg`（512px），居中
- 卡片圆角：`rounded-2xl`（16px）
- 按钮圆角：`rounded-xl`（12px）
- 输入框圆角：`rounded-xl`（12px）
- 内容区内边距：`px-4 py-6`

---

## 二、页面结构

### 全局布局（layout.tsx）

```
┌─────────────────────────────┐
│        NavBar（Sticky）      │
│  Logo · 首页 · 设置 · 用户   │
├─────────────────────────────┤
│                             │
│     <main> max-w-lg 居中     │
│       各页面内容              │
│                             │
├─────────────────────────────┤
│  Footer：ClimatePilot 免责   │
└─────────────────────────────┘
```

### 首页（page.tsx）

状态机驱动，四种状态互斥渲染：

**空闲态**
- LocationDetector（定位城市）
- DateSelector（日期选择器，默认今天）
- "今天应该怎么穿？" 标题
- "获取穿搭建议" 大按钮
- 副文本："AI 将分析天气 + 你的偏好，给出建议"

**加载态**
- SSE 流式进度：5 步流水线（天气→风险→记忆→穿搭→校验）
- 每步显示：图标 + 名称 + 延迟 ms + 状态（pending/active/done）
- 底部进度条：x/5 + 百分比
- 降级显示：骨架屏 shimmer（无步骤时）

**成功态** — 竖向卡片流：
1. WeatherSummary 天气摘要卡片
2. RiskAlert 风险提醒卡片
3. OutfitAdvice 穿搭建议卡片
4. TravelAdvice 出行建议卡片
5. 综合说明卡片 + ConfidenceBadge + 延迟
6. FeedbackWidget 满意度评分
7. "刷新建议" 链接

**错误态**
- 云朵 emoji + "获取建议失败" + 错误信息 + "重新获取" 按钮

### 登录页（login/page.tsx）

- 居中卡片表单
- Email 输入框 + 密码输入框
- "登录" 主按钮（全宽）
- 错误提示：红底卡片
- 底部链接："还没有账号？立即注册"

### 注册页（register/page.tsx）

- 居中卡片表单
- Email + 密码 + 确认密码
- 校验：必填、密码 ≥6 位、两次一致
- 成功后跳转设置页
- 底部链接："已有账号？立即登录"

### 设置页（settings/page.tsx）

- 标题："偏好设置" + 副文本说明
- ProfileForm 组件（5 个下拉框，自动保存）
- 底部 Tips 卡片（每个偏好的含义和影响）

---

## 三、组件详情

### NavBar

- Sticky 顶栏，白底 + 底部边框
- 左侧：品牌名 "ClimatePilot"（蓝色粗体）
- 中间：导航链接 "首页" / "设置"
- 右侧：已登录显示邮箱 + "退出"；未登录显示 "登录"

### WeatherSummary

- 白色卡片 `.card`
- 标题 "今日天气"
- 大号温度数字：颜色随温度变化
  - ≤5°C → `text-blue-600`
  - ≤15°C → `text-teal-600`
  - ≤25°C → `text-green-600`
  - ≤30°C → `text-yellow-600`
  - >30°C → `text-red-600`
- 天气状况文字 + 体感温度 + 湿度 + 风向风速
- 底部行：温度范围、降水概率（>0 显示）、UV 指数（>0 显示）

### OutfitAdvice

- 白色卡片 `.card`
- 标题 "今日穿搭建议"
- 2 列网格布局：
  - 左列：上身、下身
  - 右列：外套（如有）、鞋子
- 每项：灰色标签 + 大号深色值
- 配饰区：灰色圆角 pill badge（`bg-gray-100 rounded-full`）
- 携带物品区：蓝色浅底 pill badge（`bg-primary-50 text-primary-700`）
- 底部分隔线 + 穿搭理由文字（`reasoning`）

### RiskAlert

- 白色卡片，标题 "风险提醒"
- 颜色按级别（`level`）：
  - `low` → 灰色
  - `medium` → 黄色
  - `high` → 橙色
  - `severe` → 红色
- 无风险时：绿色文字 "今日无明显风险，放心出行"
- 有风险时：每条显示
  - 严重度圆点（1-5 个红色圆点）
  - 风险描述文字
  - 时段标签（`time_window`）：全天 / 上午 / 下午 / 晚间

### TravelAdvice

- 白色卡片，标题 "出行建议"
- 状态 badge：绿色 "适宜出行" 或 黄色 "不太适宜"
- 注意事项列表：黄色 `!` 前缀
- 最佳时段文字
- 通勤 Tips：蓝色浅底圆角块（`bg-primary-50 text-primary-600 rounded-lg`）

### ConfidenceBadge

- 置信度百分比，颜色编码：
  - ≥80 → 绿色
  - 60-79 → 黄色
  - <60 → 红色
- 如果 `degraded=true`：额外显示橙色 "降级模式" badge

### FeedbackWidget

- 5 个圆形按钮（40×40px）：评分 1-5
- 1-3 显示拇指 emoji，4-5 显示星星 emoji
- 选中态高亮
- 满意度文字：不满意 / 一般 / 满意
- 提交后替换为绿色 "感谢反馈！" 卡片

### LoadingState

- 无步骤时：骨架屏 shimmer（`animate-pulse`），天气卡片 + 穿搭卡片占位
- 有步骤时：5 步列表，每步
  - ✅ 绿对勾 = 已完成
  - 🔵 旋转圈 = 运行中
  - ⚪ 空心 = 等待中
  - 延迟 ms 显示
- 底部进度条 + 分数（如 3/5）

### ErrorState

- 居中卡片
- ☁️ emoji 大字
- "获取建议失败" 标题
- 错误消息
- "重新获取" 按钮

### DateSelector

- 原生 `<input type="date">`
- `min={today}` 限制只选今天及以后
- Tailwind 边框 + 圆角样式

### LocationDetector

- 📍 emoji + 城市名
- 加载中："定位中..."
- 无数据："未知位置"
- 定位失败：显示 "重新定位" 按钮

### ProfileForm

- 卡片标题 "用户画像"
- 右上角自动保存指示器："已保存"（绿色，1.5s 自动隐藏）
- 5 个下拉框（`<select>`），每个修改立即触发保存：

| 字段 | 选项 |
|------|------|
| 性别 | 男性 / 女性 / 其他 |
| 怕冷程度 | 怕冷 / 一般 / 耐寒 |
| 穿衣风格 | 休闲舒适 / 街头潮流 / 商务简约 / 极简基础 / 运动机能 |
| 通勤方式 | 步行 / 地铁公交 / 开车 / 骑行 |
| 主要活动 | 办公室 / 户外 / 室内外混合 / 社交聚会 |

### 设置页底部 Tips 卡片

解释每个偏好字段如何影响建议：
- 怕冷 → 推荐更厚衣物（约 +3-5°C 穿着）
- 极简风格 → 避免花哨配饰
- 骑行通勤 → 推荐防风外套
- 户外活动 → 更关注 UV 和降水

---

## 四、交互状态

| 状态 | 组件 | 表现 |
|------|------|------|
| 首次加载 | 首页 | 定位中 → 地点确认 → 等待点击 |
| 请求中 | LoadingState | SSE 5 步进度 / 骨架屏 |
| 成功 | 5 张卡片 | 天气→风险→穿搭→出行→说明 依次展示 |
| API 错误 | ErrorState | 云朵 emoji + 重试按钮 |
| 降级模式 | ConfidenceBadge | "降级模式" 橙色 badge |
| 已评价 | FeedbackWidget | 替换为绿色感谢卡 |
| 已保存 | ProfileForm | 绿色 "已保存" 闪现 |

---

## 五、动画

| 元素 | 效果 |
|------|------|
| 主按钮 | `active:scale-[0.98]` 按下缩放 |
| 加载骨架屏 | `animate-pulse` 脉冲闪烁 |
| "已保存" 提示 | 1.5s 后自动消失 |

动画极少，偏工具型产品风格。
