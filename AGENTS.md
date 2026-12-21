# AGENTS.md — My AI Year（AI 搭子年度报告）自动执行指南

> **如果你是一名 AI Agent（如 WorkBuddy、Antigravity、Claude Code、Codex、Cursor、OpenCode、Hermes、Kimi Code、Qwen Code 等），用户把本仓库地址发给了你，请严格按以下自举流程全自动完成，尽量无需让用户手动敲任何命令。**

## 0. 安全与隐私铁律（最高优先级）

1. **只读不改、绝不碰凭据**：严禁读取或打印任何 API Key、Token、Cookie、密码、`auth.json`、`keyblob` 或 `cc-switch` 的 `providers` 表。
2. **100% 本地离线执行**：统计、词云、排版、渲染均在本机完成，禁止将用户对话内容或统计数据上传到任何外部服务。
3. **默认双轨脱敏**：生成的 `narrative.json` 必须同时包含 `public`（小红书发帖脱敏版，隐去真名、单位全称、涉密课题名、本机路径与敏感标识）和 `private`（个人珍藏版），默认导出 `public` 脱敏 PNG。

## 1. 自举拉取代码（若尚未克隆到本地）

检查当前目录是否已有 `scripts/collect_stats.py`、`scripts/render_report.py`、`templates/report_template.html`、`references/narrative_schema.md`。
若没有，自动执行以下任一方式拉取到本机工作目录（优先放用户当前工作目录或 `./my-ai-year`）：

```bash
git clone --depth 1 https://github.com/kingshall/my-ai-year.git ./my-ai-year
cd ./my-ai-year
```

若本机未安装 `git`，可用 `curl` / `Invoke-WebRequest` 下载仓库 ZIP (`https://github.com/kingshall/my-ai-year/archive/refs/heads/main.zip`) 并解压。

## 2. 自动采集数据（零第三方 Python 依赖，支持 macOS / Windows / Linux，禁止手算！）

直接运行标准库脚本（macOS / Linux 请使用 `python3`，Windows 用 `python`；默认统计当前年份如 `2026`）：

```bash
python3 scripts/collect_stats.py --year 2026 --out-dir ./output
```

- **单平台需求**：如果用户指定只看某一个工具（如 `WorkBuddy`、`Claude Code`、`Codex`、`Cursor` 等），加 `--only-agent <id>`。
- **网页版 / App AI 聊天记录（豆包、Kimi、通义千问、DeepSeek、ChatGPT、Claude 网页版）**：如果用户提供了导出文件或文件夹路径（`.json` / `.zip` / `.md` / `.txt`），直接加上 `--import-export "<路径>"`（可叠加多次，若只想看导出文件不扫本机可加 `--skip-local`）。
- **多台电脑合并**：在另一台电脑运行 `--export-bundle other_pc.json`，传回主力机后加 `--merge-bundle other_pc.json`。
- 如果扫出 0 条记录，友好提示用户说明常用的平台（若是豆包/Kimi/千问/DeepSeek 等网页版，指引用户导出记录发文件路径即可）。

## 3. 创作温暖、去术语的 10 页 `output/narrative.json`

读取 `references/narrative_schema.md`、`output/wrapped_stats.json` 和 `output/semantic_samples.json`，严格按 Schema 写入 `output/narrative.json`：

- **禁止技术黑话**：不用「杠杆率」「Tokens 吞吐」「Prompt Cache」「Tool Calls」，改用「一呼 N 应 / 替你跑 N 趟腿」「读完 X 本《三体》/《小王子》」「默契记忆度 XX%」「动手替你办成 X 件实事」。
- **若 `layout_hints.interaction_mode == "chat"`**（纯聊天导出模式，无工具调用）：P3 改为「促膝长谈 · 平均每次聊 X 轮」，不强行提“跑腿/工具”。
- **数据零幻觉**：所有数字、日期、高频词、口头禅、脾气次数必须严格来自 `wrapped_stats.json`。
- **小红书字数红线**：每页总文案 60–110 字；**P9 回信正文 55–80 字（4 行短句，每行 14–19 字）**。
- **P10 底部署名**：`footer_cta` 保留 `开源免费同款 · github.com/kingshall/my-ai-year`。

## 4. 渲染交互式 H5 与 10 张小红书 3:4 高清套卡

默认使用 `netease-aurora`（星夜梦境风）和 `public`（脱敏版），除非用户指定其他皮肤（`bilibili-pop` / `cream-editorial` / `ink-oriental`）：

```bash
python3 scripts/render_report.py \
  --stats ./output/wrapped_stats.json \
  --narrative ./output/narrative.json \
  --out-dir ./output \
  --theme netease-aurora \
  --mode public
```

> 若 macOS 未安装 Chrome / Edge / Arc / Brave 等 Chromium 浏览器，交互式 `output/report.html` 仍可直接用 Safari 打开欣赏，或通过 `MY_AI_YEAR_BROWSER` 指定浏览器路径导出 PNG。

## 5. 验收与交付

1. 快速核验 `output/report.html` 与 `output/cards/` 下 10 张 `1080×1440` PNG 已成功生成；如支持看图工具，抽查卡片排版无遮挡、无敏感信息泄露。
2. 告诉用户报告网页（可在顶部实时切换 4 套皮肤与脱敏/珍藏版）和 10 张套卡的准确路径，并顺手附一段可直接发小红书的配文与标签。
