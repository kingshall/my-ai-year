---
name: my-ai-year
description: |
  Generate a warm, magazine-grade Annual Report ("我的 AI 这一年 / AI 搭子年度报告") inspired by NetEase Cloud Music, Bilibili, Alipay, and WeRead from local AI agents and exported web AI chat histories. Outputs an interactive swipeable H5 webpage (4 editorial themes + live privacy toggle) and 10 Xiaohongshu-ready 3:4 high-DPI PNG cards (1080×1440).
  Supports 19+ local AI agents/IDEs (Antigravity, Codex/Codex++, Claude Code, WorkBuddy/CodeBuddy, CC-Switch all app_types, Hermes Agent, DeepSeek Harness dsh, Kimi Code, Qwen Code, OpenCode, OpenClaw, Grok Build, Qoder, Pi, Gemini CLI, Cursor, Windsurf, Trae, Cline/Roo/Kilo, Aider) AND web/app chat exports (Doubao 豆包, Kimi, Qwen 通义千问, DeepSeek, ChatGPT, Claude Web).
  First-class for BOTH single-platform users and multi-agent / multi-device users. Features full-corpus Chinese+English word cloud, interaction temperament thermometer, zero tech jargon, and 100% local read-only privacy.
  Use when the user asks to generate their AI annual report, AI agents year in review, Wrapped report, or Xiaohongshu AI summary cards.
---

# My AI Year — 我的 AI 这一年（AI 搭子年度报告生成技能）

通过「**零依赖 Python 全量语料采集引擎 + 本机 AI 温暖语义提炼 + 杂志插画感 HTML/SVG 双端渲染**」，把你这一年与 AI 搭子相伴的真实足迹，变成一套**不极客、无技术黑话、单平台与多平台一样饱满**的 10 页小红书 3:4 高清套卡与可交互 H5 报告。

## 安全与隐私铁律（必须严格遵守）

1. **绝不读取或输出任何凭据**：严禁接触或打印 `auth.json`、`keyblob`、`providers` 密钥/中转站 URL、Cookie、Token、API Key、密码。
2. **100% 本地只读、零网络上传**：所有采集均为 SQLite `mode=ro` 与文本只读解析，不发起任何统计/上报请求，不修改任何原始记录。
3. **默认双轨脱敏**：同时输出 `public`（小红书发帖脱敏版，自动隐去真名、单位全称、涉密课题名、本机路径与敏感标识）与 `private`（个人珍藏版）。

---

## 执行工作流（5 步全自动完成）

### Step 1：确认目标年份与数据来源

- 默认年份为当前年份（或用户指定年份，如 `2026`）。
- **本机自动扫描**：默认自动探测本机全部受支持的本地 Agent / IDE / CC-Switch 代理日志；只装了 1 个平台会自动进入 `single_agent` 模式，也可通过 `--only-agent <agent_id>` 指定单平台。
- **网页版 / App AI 导出导入**：若用户使用 **豆包、Kimi、通义千问、DeepSeek 网页版、ChatGPT、Claude 网页版**，将其导出的 `.json` / `.zip` / `.md` / `.txt` 文件或文件夹路径传给 `--import-export`（可多次叠加，纯导入可加 `--skip-local`）。
- **多电脑合并**：在第二台电脑运行导出脱敏包，传回主力机后用 `--merge-bundle` 合并：
  ```bash
  python scripts/collect_stats.py --year 2026 --device-label "办公室电脑" --export-bundle office_bundle.json
  ```

### Step 2：运行本地确定性采集与全量词云引擎（macOS/Linux 用 `python3`，Windows 用 `python`，禁止手算！）

```bash
python3 scripts/collect_stats.py \
  --year 2026 \
  --device-label "主力机" \
  --out-dir ./output
  # 可选：--only-agent workbuddy
  # 可选：--import-export ~/Downloads/doubao_export.zip
  # 可选：--merge-bundle ./output/office_bundle.json
```

脚本自动产出：
- `output/wrapped_stats.json`：全量精准统计、**全量语料中英文词频词云（非抽样）**、**人机脾气温度计**、**年度初遇第一句话**、**读书量换算（相当于读完多少本《三体》/《小王子》）** 与 `layout_hints`（自动判断 `single_agent` / `multi_agent` 及 `agent` / `chat` 模式）。
- `output/semantic_samples.json`：脱敏后的代表性会话与提示词切片。

### Step 3：本机 AI 创作温暖、去术语的 `output/narrative.json`

读取 `references/narrative_schema.md`、`output/wrapped_stats.json` 和 `output/semantic_samples.json`，生成 10 页 `output/narrative.json`。

**核心创作约束：**
1. **彻底去技术黑话**：不用「杠杆率」「Tokens 吞吐」「Prompt Cache」「Tool Calls」，改用「一呼 N 应 / 替你跑 N 趟腿」「共同翻过相当于 X 本《三体》」「默契记忆度 XX%」「动手替你办成 X 件实事」。若 `interaction_mode == "chat"`（纯聊天模式），P3 聚焦「促膝长谈 · 平均每次聊 X 轮」。
2. **数据零幻觉**：所有数字、日期、时刻、词云、脾气次数、初遇句子必须严格来自 `wrapped_stats.json`。
3. **小红书 3:4 字数红线**：单卡总字数 60–110 字；**P9 回信正文严格 55–80 字（4 行短句，每行 14–19 字）**。
4. **单平台第一公民**：单平台版全程聚焦“我与该搭子的一年”，10 页每一页都有独立亮点与饱满深度。

### Step 4：渲染交互式 H5 与 10 张小红书 3:4 视网膜 PNG 套卡

```bash
python3 scripts/render_report.py \
  --stats ./output/wrapped_stats.json \
  --narrative ./output/narrative.json \
  --out-dir ./output \
  --theme netease-aurora \
  --mode public
```

内置 4 套高颜值艺术皮肤（H5 顶部可实时切换，PNG 导出通过 `--theme` 指定；全部采用去红绿蓝黄 AI 味的同色系协调配色）：
- `netease-aurora`：**星夜梦境风**（默认 · 网易云浪漫暮紫 × 落日珊瑚/香槟/星云粉紫和谐色系）
- `bilibili-pop`：**元气波普风**（日系 Risograph 草莓红 × 焦糖橘 × 电光芋紫 × 克莱因晴空蓝，粗描边贴纸质感）
- `cream-editorial`：**奶油杂志风**（Kinfolk 大地陶土 × 燕麦 × 鼠尾草灰绿 × 干枯玫瑰莫兰迪纸纹）
- `ink-oriental`：**水墨青瓷风**（新中式宣纸天青 × 朱砂 × 古铜茶金矿物颜料）

### Step 5：视觉验收与隐私复核（交付前必做）

1. 抽查或逐张查看 `output/cards/` 下的 10 张 `1080×1440` PNG，确认无遮挡、无折行孤字、词云无重叠。
2. 校验 `public` 版本零隐私泄露（无真实人名、单位全称、路径、密钥）。
3. 交付交互式 `report.html`、10 张小红书 PNG 套卡与小红书首发笔记文案。
