# CLAUDE.md

请阅读并严格遵循本仓库根目录的 [`AGENTS.md`](./AGENTS.md) 与 [`SKILL.md`](./SKILL.md) 执行「My AI Year · AI 搭子年度报告」全自动生成流程：

1. **严禁触碰任何凭据/密钥**，100% 本地只读采集与离线渲染，严禁外传任何数据。
2. 运行零依赖采集脚本 `python3 scripts/collect_stats.py --year 2026 --out-dir ./output`（Windows 可用 `python`；如有网页版导出文件可叠加 `--import-export <path>`）。
3. 严格依据 `references/narrative_schema.md` 和采集到的真实统计生成双轨脱敏 `output/narrative.json`（无极客术语，P9 回信 55–80 字）。
4. 运行 `python3 scripts/render_report.py --stats ./output/wrapped_stats.json --narrative ./output/narrative.json --out-dir ./output --theme netease-aurora --mode public` 输出交互 H5 与 10 张 `1080×1440` 小红书套卡。
5. 交付结果文件路径并提醒用户可在 H5 顶部一键切换 4 套美学皮肤与脱敏/珍藏模式。
