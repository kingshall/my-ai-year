# Agent Wrapped · 2026 AI 搭子年度报告生成器

> **像网易云音乐、B站、支付宝、微信读书一样，把你这一年与 AI Agents 并肩作战的真实足迹，变成一套有温度、无黑话、可直接发小红书的 10 页 3:4 杂志风高清套卡 + 可交互 H5 年度报告。**

<p align="center">
  <img src="docs/showcase/aurora_01_cover.png" width="19%" alt="星夜梦境封面" />
  <img src="docs/showcase/aurora_04_wordcloud.png" width="19%" alt="全量语料词云" />
  <img src="docs/showcase/aurora_08_mood.png" width="19%" alt="人机脾气图鉴" />
  <img src="docs/showcase/aurora_09_letter.png" width="19%" alt="手写信笺回信" />
  <img src="docs/showcase/aurora_10_persona.png" width="19%" alt="人格典藏票根" />
</p>

<p align="center">
  <img src="docs/showcase/pop_01_single_cover.png" width="23%" alt="单平台元气波普封面" />
  <img src="docs/showcase/pop_03_tacit.png" width="23%" alt="一呼百应默契页" />
  <img src="docs/showcase/pop_04_wordcloud.png" width="23%" alt="单平台波普词云" />
  <img src="docs/showcase/pop_10_persona.png" width="23%" alt="波普典藏票根" />
</p>

---

## 为什么做这个项目？

- **单平台第一公民 & 多平台无缝兼容**：无论你今年只用过 **1 个平台**（如 WorkBuddy、Claude Code、Codex、Cursor、Antigravity 任意一款），还是横跨多台电脑用过多个 Agent，同一套工具都能生成 10 页饱满、零空洞的专属年度报告。
- **彻底告别极客黑话，人人看得懂**：把冰冷的参数翻译成生活语言——「一呼 N 应：你说 1 句话，它替你跑 N 趟腿」「共同翻过的文字 ≈ 读完 X 本《三体》/《小王子》」「默契记忆度 XX%，一点就通」。
- **全量语料词云 + 人机脾气温度计**：纯 Python 标准库扫描全年 100% 真实对话，统计你的**年度高频词云**、**最常说的短句口头禅**，以及你对 AI 说过多少次「请/帮我/谢谢」vs「不对/重来」。
- **4 套去 AI 味的杂志美学皮肤**：彻底摆脱红绿蓝黄默认配色，内置 **星夜梦境（网易云风，默认）**、**元气波普（日系 Risograph 贴纸风）**、**奶油杂志（莫兰迪手账风）**、**水墨青瓷（新中式矿物颜料）**，H5 顶部一键切换。
- **100% 本地只读、零数据上传、零额外 API 费用**：以 **Universal Agent Skill** 形态运行，直接复用你本机现成的 Agent 提炼温暖文案；自动调用本机 Edge/Chrome 10 秒直出 10 张 `1080 × 1440 px` 视网膜级 PNG，内置**一键隐私脱敏发帖开关**。

---

## 一、10 页通用内容结构

| 页码 | 主题 | 核心亮点 |
|---|---|---|
| **P01** | 年度杂志封面 | 艺术大字报 + 陪伴天数 / 动手替我忙 / 读完多少本书三连印章 |
| **P02** | 初遇与四季陪伴 | 胶带拍立得重现「今年对它说的第一句话」+ 四季陪伴曲线 + 柔圆热力日历 |
| **P03** | 默契时刻 · 一呼百应 | 你说 1 句话它替你跑几趟腿 + 最常替你办的 4 种实事 + 后台静默任务彩蛋 |
| **P04** | 年度高频词云 | 全量真实对话统计的 22 词防重叠艺术词云 + 年度嘴替短句 Top 3 + 敲下总字数 |
| **P05** | 文字的重量 | 书堆插画换算读完多少本书 + 默契记忆印章 + 本命大脑榜 + 咖啡换算 |
| **P06** | 深夜灯火 · 生物钟 | 24 小时花瓣钟表 + 年度最晚并肩时刻 + 网易云式深夜治愈故事 |
| **P07** | 2026 生活与工作江湖 | 打破“AI 只写代码”偏见的 4 大跨界生活与工作版图 |
| **P08** | 人机相处脾气图鉴 | 全量统计「温和礼貌 / 爱追根究底 / 追求精致 / 较真返工」温度计 + 真实对话气泡 |
| **P09** | 来自搭子的一封回信 | 手写信笺排版 + 55–80 字克制深情 4 行短句 + 岁末朱砂印章 |
| **P10** | 2026 人机人格典藏票 | 复古手撕票根设计 + 五维雷达图 + 开源同款分享钩子 |

---

## 二、支持的本地 Agent 与工具（严格只读）

| Agent / 工具 | 本地只读路径 | 特色支持 |
|---|---|---|
| **WorkBuddy / CodeBuddy** | `~/.workbuddy/` & `~/.codebuddy/` | 兼容新旧两代 JSONL + SQLite、自动过滤系统提醒标签、统计后台定时任务与积分 |
| **Antigravity (`agy`)** | `~/.gemini/antigravity/` | 解析完整对话记录、模型分布与工具执行明细 |
| **Codex** | `~/.codex/` | 同时兼容新版 SQLite（`state_*.sqlite` + `thread_history_*.sqlite`）与旧版 JSONL，自动防分叉重复计数 |
| **Claude Code** | `~/.claude/projects/` | 自动流式去重，完美兼容官方及中转站自定义模型名 |
| **CC-Switch** | `~/.cc-switch/cc-switch.db` | 仅只读 `proxy_request_logs` 用量日志，**严禁接触** `providers` 密钥表 |
| **Gemini CLI / Cursor** | `~/.gemini/tmp/` / Cursor `state.vscdb` | 会话与活跃足迹统计 |

---

## 三、快速开始（零第三方 Python 依赖）

### 方式 A：作为 Universal Agent Skill 一句话生成（推荐）

克隆本仓库到你的 Agent 技能目录（Antigravity / Claude Code / Codex / WorkBuddy / Cursor 通用）：

```bash
git clone https://github.com/kingshall/agent-wrapped.git ~/.agents/skills/agent-wrapped
# 如果使用 Claude Code，也可克隆到 ~/.claude/skills/agent-wrapped
# 如果使用 WorkBuddy，也可克隆到 ~/.workbuddy/skills/agent-wrapped
```

然后在你的 Agent 对话窗口直接发送：
> **「使用 agent-wrapped 技能，帮我生成我的 2026 AI 搭子年度报告，并导出星夜梦境风的小红书 3:4 套卡。」**

### 方式 B：命令行手动运行 & 多电脑合并

```bash
git clone https://github.com/kingshall/agent-wrapped.git
cd agent-wrapped

# 1. 本地采集（只装 1 个平台自动进入单平台模式；也可通过 --only-agent workbuddy 指定单平台）
python scripts/collect_stats.py --year 2026 --out-dir ./output

# [可选] 多电脑合并（例如把办公室电脑的记录脱敏导出后合并回主力机）：
#   在第二台电脑运行：
#   python scripts/collect_stats.py --year 2026 --device-label "办公室电脑" --export-bundle office_bundle.json
#   把 office_bundle.json 传回主力机后合并：
#   python scripts/collect_stats.py --year 2026 --device-label "主力机" --merge-bundle office_bundle.json --out-dir ./output

# 2. 让你的本机 AI 读取 SKILL.md、output/wrapped_stats.json 和 output/semantic_samples.json，生成 output/narrative.json

# 3. 渲染单文件交互 H5 + 10 张 1080×1440 小红书 PNG 套卡
#    支持皮肤：netease-aurora（星夜梦境）| bilibili-pop（元气波普）| cream-editorial（奶油杂志）| ink-oriental（水墨青瓷）
python scripts/render_report.py \
  --stats ./output/wrapped_stats.json \
  --narrative ./output/narrative.json \
  --out-dir ./output \
  --theme netease-aurora \
  --mode public
```

---

## 四、隐私与安全承诺

1. **零网络上传**：所有日志解析、词云统计、H5 生成与 PNG 截图均 100% 在本机离线完成。
2. **严禁触碰凭据**：采集脚本仅以只读方式访问对话与统计文件，绝不读取 `auth.json`、`keyblob`、API Key、Token、Cookie、密码或代理配置。
3. **双轨隐私脱敏**：默认生成 `public`（小红书脱敏发帖版）与 `private`（个人珍藏版），支持在 H5 顶部实时一键切换；`.gitignore` 默认屏蔽 `output/` 下所有个人报告与中间数据，防止误提交。

---

## License

MIT License · 欢迎 Star、Fork 或提 PR 适配更多 AI Agent！
