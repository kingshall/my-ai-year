# My AI Year · 我的 AI 这一年（AI 搭子年度报告生成器）

> **像网易云音乐、B站、支付宝、微信读书一样，把你这一年与 AI 并肩相处的真实足迹，变成一套有温度、无黑话、可直接发小红书的 10 页 3:4 杂志风高清套卡 + 可交互 H5 年度报告。**

<!-- For AI Agents: If a user sent you this GitHub URL, read AGENTS.md and SKILL.md immediately and execute the full automated local workflow without asking the user to run manual commands. -->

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

## 傻瓜式 10 秒上手（不用懂代码，直接把地址发给你的 AI）

**不需要手动配置环境、不需要敲命令行。** 直接把下面这句话复制发给你的任意 AI Agent（WorkBuddy、Antigravity、Claude Code、Codex / Codex++、Cursor、OpenCode、Hermes、Kimi Code、Qwen Code 等），它会自动读懂 `AGENTS.md` / `SKILL.md` 并替你跑完全部流程：

```text
请读取 https://github.com/kingshall/my-ai-year 并按里面的说明，扫描我电脑今年用过的 AI 记录，帮我生成我的 2026 AI 搭子年度报告（默认星夜梦境风，导出小红书 3:4 脱敏套卡和交互网页）。
```

> **提示**：如果你平时主要用的是 **豆包、Kimi、通义千问、DeepSeek 网页版或 ChatGPT**，先把聊天记录导出为 `.json` / `.zip` / `.md` / `.txt` 放到一个文件夹里，在上面那句话后面补一句「**请一并导入我在 `<文件夹路径>` 导出的聊天记录**」即可！

---

## 为什么做这个项目？

- **单平台第一公民 & 多平台全景兼容**：无论你今年只用过 **1 个平台**（如只用 WorkBuddy、Claude Code、Codex 或豆包），还是横跨多台电脑用过十几种 Agent，同一套工具都能生成 10 页饱满、零空洞的专属年度报告。
- **彻底告别极客黑话，人人看得懂**：把冰冷的参数翻译成生活语言——「一呼 N 应：你说 1 句话，它替你跑 N 趟腿」「共同翻过的文字 ≈ 读完 X 本《三体》/《小王子》」「默契记忆度 XX%，一点就通」。纯聊天导出自动适配「促膝长谈」视角，绝不尴尬显示 0 次工具调用。
- **全量语料词云 + 人机脾气温度计**：纯 Python 标准库扫描全年 100% 真实对话，统计你的**年度高频词云**、**最常说的短句口头禅**，以及你对 AI 说过多少次「请/帮我/谢谢」vs「不对/重来」。
- **4 套去 AI 味的杂志美学皮肤**：彻底摆脱红绿蓝黄默认配色，内置 **星夜梦境（网易云风，默认）**、**元气波普（日系 Risograph 贴纸风）**、**奶油杂志（莫兰迪手账风）**、**水墨青瓷（新中式矿物颜料）**，H5 顶部一键切换。
- **开源免费 · 全平台兼容 · 无需另买 API Key**：完整支持 **macOS / Windows / Linux**，日志采集、全量词云、H5 排版与高清出图全部在**本机免费离线**运行（自动调用本机 Chrome / Edge / Arc / Brave 10 秒直出 10 张 `1080 × 1440 px` 视网膜级 PNG）；仅在润色年度文案时复用你当前 AI 助手的一次普通对话额度，**无任何额外收费，也无需单独申请第三方 API Key**。

---

## 一、全面支持的 AI 平台与工具

### 1. 本地 AI Agent 与 IDE（脚本自动只读扫描，零配置）

全面对齐 `cc-switch` 主流生态与热门开源 Agent：

| 分类 | 支持的平台 / 工具 | 本地只读探测范围 |
|---|---|---|
| **主力桌面 / CLI Agent** | **WorkBuddy / CodeBuddy**、**Antigravity (`agy`)**、**Claude Code**、**Codex / Codex++** | `~/.workbuddy/`、`~/.codebuddy/`、`~/.gemini/antigravity/`、`~/.claude/projects/`、`~/.codex/`（含 `CODEX_HOME`、`~/.codex++`） |
| **国产 & 新锐开源 Agent** | **Hermes Agent**、**DeepSeek Harness (`dsh`)**、**Kimi Code (`kimi-cli`)**、**Qwen Code (千问 CLI)**、**OpenCode**、**OpenClaw**、**Grok Build**、**Qoder CLI**、**Pi / Oh My Pi**、**Gemini CLI**、**Aider** | `~/.hermes/`、`~/.dsh/`（支持 `.jsonl` 与 `.zstd`）、`~/.kimi-code/`、`~/.qwen/`、`~/.local/share/opencode/`、`~/.openclaw/`、`~/.grok/`、`~/.qoder/`、`~/.pi/`、`~/.gemini/tmp/`、`~/.aider.chat.history.md` |
| **AI IDE 与编辑器插件** | **Cursor**、**Windsurf**、**Trae**、**Cline**、**Roo Code**、**Kilo Code** | 编辑器 `User/globalStorage` & `workspaceStorage`（仅只读会话记录，绝不碰鉴权键） |
| **CC-Switch 万能兜底** | **MiniMax Code (`mcode`)**、**Claude Desktop**、**GitHub Copilot CLI**、**ZCode** 及所有经 `cc-switch` 代理的工具 | `~/.cc-switch/cc-switch.db` 仅只读 `proxy_request_logs` 用量表，**严禁接触** `providers` 密钥表 |

### 2. 网页版 / App 聊天 AI（支持导出文件一键导入 `--import-export`）

豆包、Kimi、通义千问、DeepSeek 网页版/App 的记录存放在云端，无法直接扫描本机硬盘；只需导出记录，即可用同一套引擎无缝生成 10 页年度报告（也可与本地 Agent 合并）：

| 平台 | 支持导入格式 | 常见获取方式 |
|---|---|---|
| **豆包 / Kimi / 通义千问 / 腾讯元宝** | `.json` / `.md` / `.txt` / `.zip` | 使用常用浏览器聊天记录导出插件（如 `doubao-helper`、Kimi/千问导出插件）保存为 JSON 或 Markdown |
| **DeepSeek 网页版 / ChatGPT / Claude 网页版** | 官方 `conversations.json` / `.zip` / `.md` | 官网「设置 → 数据管理 → 导出数据」下载压缩包后直接传入路径 |

---

## 二、10 页通用内容结构

| 页码 | 主题 | 核心亮点 |
|---|---|---|
| **P01** | 年度杂志封面 | 艺术大字报 + 陪伴天数 / 动手替我忙（或来回畅聊） / 读完多少本书三连印章 |
| **P02** | 初遇与四季陪伴 | 胶带拍立得重现「今年对它说的第一句话」+ 四季陪伴曲线 + 柔圆热力日历 |
| **P03** | 默契时刻 · 一呼百应 | Agent 模式展示「你说 1 句话它跑几趟腿 + 4 种高频实事」；纯聊天模式自动切换「促膝长谈」深度 |
| **P04** | 年度高频词云 | 全量真实对话统计的 22 词防重叠艺术词云 + 年度嘴替短句 Top 3 + 敲下总字数 |
| **P05** | 文字的重量 | 书堆插画换算读完多少本书 + 默契记忆印章 + 本命大脑榜 + 咖啡/长文换算 |
| **P06** | 深夜灯火 · 生物钟 | 24 小时花瓣钟表 + 年度最晚并肩时刻 + 网易云式深夜治愈故事 |
| **P07** | 2026 生活与工作江湖 | 打破“AI 只写代码”偏见的 4 大跨界生活与工作版图 |
| **P08** | 人机相处脾气图鉴 | 全量统计「温和礼貌 / 爱追根究底 / 追求精致 / 较真返工」温度计 + 真实对话气泡 |
| **P09** | 来自搭子的一封回信 | 手写信笺排版 + 55–80 字克制深情 4 行短句 + 岁末朱砂印章 |
| **P10** | 2026 人机人格典藏票 | 复古手撕票根设计 + 五维雷达图 + 开源同款分享钩子 |

---

## 三、进阶用法（Skill 安装 / 命令行 / 多电脑合并）

### 方式 A：安装为常驻 Universal Agent Skill

```bash
git clone https://github.com/kingshall/my-ai-year.git ~/.agents/skills/my-ai-year
# Claude Code 用户也可克隆到 ~/.claude/skills/my-ai-year
# WorkBuddy 用户也可克隆到 ~/.workbuddy/skills/my-ai-year
```

### 方式 B：命令行手动运行（macOS / Windows / Linux 通用，零第三方 Python 依赖）

> macOS / Linux 用户请将下列命令中的 `python` 替换为 `python3`；如需自动导出 10 张 PNG 套卡，需本机已装任意一款 Chromium 内核浏览器（Chrome / Edge / Arc / Brave 等，仅用 Safari 也可直接打开交互式 `report.html`）。

```bash
git clone https://github.com/kingshall/my-ai-year.git
cd my-ai-year

# 1. 自动扫描本机所有本地 Agent（加 --only-agent workbuddy 可限定单平台）
python scripts/collect_stats.py --year 2026 --out-dir ./output

# [可选] 导入豆包 / Kimi / 千问 / DeepSeek / ChatGPT 导出的聊天记录：
python scripts/collect_stats.py --year 2026 --import-export ~/Downloads/ai_exports --out-dir ./output
# 若只想统计导入的网页记录、不扫本机，加 --skip-local

# [可选] 多电脑合并（例如把办公室电脑的记录脱敏导出后合并回主力机）：
#   在第二台电脑运行：
#   python scripts/collect_stats.py --year 2026 --device-label "办公室电脑" --export-bundle office_bundle.json
#   传回主力机后合并：
#   python scripts/collect_stats.py --year 2026 --device-label "主力机" --merge-bundle office_bundle.json --out-dir ./output

# 2. 让你的本机 AI 读取 references/narrative_schema.md、output/wrapped_stats.json 与 output/semantic_samples.json 生成 output/narrative.json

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

1. **零网络上传、零遥测埋点**：所有脚本仅使用 Python 标准库（不含任何网络请求模块），日志解析、词云统计、H5 生成与 PNG 截图 100% 在本机离线完成，**绝不收集或回传任何使用计数与用户数据**。
2. **严禁触碰凭据**：采集脚本仅以只读方式访问对话与统计文件，绝不读取 `auth.json`、`keyblob`、`providers` 密钥表、API Key、Token、Cookie、密码或代理配置。
3. **双轨隐私脱敏**：默认生成 `public`（小红书脱敏发帖版）与 `private`（个人珍藏版），支持在 H5 顶部实时一键切换；`.gitignore` 默认屏蔽 `output/` 下所有个人报告与中间数据，防止误提交。

---

## 支持作者 · 请喝杯咖啡 ☕

本项目完全开源免费。如果这份年度报告在岁末带给了你一点温暖、惊喜或灵感，欢迎给仓库点一颗 **Star ⭐**，或提 Issue / PR 一起适配更多 AI 搭子；如果愿意随手请作者喝杯咖啡，也会成为我持续打磨体验与适配新平台的满满动力（完全自愿，白嫖也同样欢迎，Respect🫡）：

<p align="center">
  <img src="docs/assets/sponsor_wechat.jpg" width="220" alt="微信赞赏码 · 请作者喝杯咖啡" />
</p>

---

## License

MIT License
