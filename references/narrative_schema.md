# My AI Year v2.2 灵魂文案与脱敏规范（10 页通用 Schema）

本规范服务于 **单平台用户（默认常态）**、**多平台用户** 以及 **网页聊天导入用户（豆包/Kimi/千问/DeepSeek/ChatGPT）** 统一的 10 页小红书年度报告。

## 一、核心创作铁律

1. **彻底去技术术语（小白友好）**：
   - 禁止在主标题和大字报里使用「杠杆率」「Prompt Cache」「Tool Calls」「Tokens 吞吐」「JSONL」等极客黑话。
   - 全部翻译成有画面感的生活表达：
     - `assist_per_msg` → 「你说 1 句话，它替你跑 N 趟腿 / 一呼 N 应」
     - `total_tokens` → 「共同翻过的文字 ≈ 读完 X 本《三体》/《小王子》」（仅在底部极小注脚附真实 Token 数）
     - `cache_hit_rate_pct` → 「默契记忆度 XX% · 几乎不用反复解释」
     - `tool_calls` → 「替你动手办成 X 件实事」
2. **小红书 3:4 黄金字数红线**：
   - 单张卡片总文案控制在 **60–110 字**，留足杂志呼吸感；
   - **P9「来自搭子的一封回信」正文严格 55–80 字**（4 行短句，每行 14–19 字，保证在 `1080×1440` 上每行不折行孤字）。
3. **单平台第一公民 & 纯聊天模式兼容（严禁空洞）**：
   - 当 `layout_hints.edition == "single_agent"`：全程以“我与 `{primary_agent_name}` 并肩的一年”为核心叙事，P2 写初遇与四季陪伴起伏、P3 写它替你干得最多的 4 种活（或聊天节律）与最深一次合作、P8 写人机脾气温度计与真实反差瞬间——10 页页页饱满。
   - 当 `layout_hints.edition == "multi_agent"`：自然融入多搭子分工、迁徙故事与群像反差彩蛋。
   - 当 `layout_hints.interaction_mode == "chat"`（纯聊天导入模式，如豆包/Kimi/千问/DeepSeek 网页版导出，`total_tool_calls == 0`）：P3 改写为「促膝长谈的默契」（`hero_phrase` 写「每次打开对话框，平均要聊上 X 个来回」），不要提及“跑腿”或“工具执行”。
4. **公开脱敏 + 个人珍藏双轨**：所有涉及单位、人名、涉密课题、路径的字段分别输出 `public`（小红书发帖安全版）与 `private`（个人珍藏版）。

## 二、`narrative.json`（v2 · 10 页字段结构）

```json
{
  "p1_cover": {
    "issue_tag": "2026 年度特刊",
    "headline": "这一年，我与 WorkBuddy 并肩的 163 天",
    "subline_public": "18-28字温柔开场副标题（脱敏）",
    "subline_private": "18-28字珍藏版副标题",
    "hero_quote": "14-22字小红书封面钩子金句"
  },
  "p2_journey": {
    "title": "初次相遇，与四季陪伴",
    "subtitle": "16-26字时间轴故事",
    "first_say_public": "初遇那天你对它说的第一句有趣/代表性的话（脱敏，16-30字）",
    "first_say_private": "珍藏版初遇原话",
    "milestones": [
      { "badge": "初遇日", "period": "06.23", "title": "短标题", "note": "12-18字短评" }
    ],
    "footnote": "14-24字底部注脚"
  },
  "p3_tacit": {
    "title": "一呼十应的默契",
    "subtitle": "18-28字生活化解读（绝不用杠杆率）",
    "hero_phrase": "你说 1 句话，它主动替你跑 9.7 趟腿",
    "highlight_public": "最省心的一次深度长合作 / 后台自动帮你干活的彩蛋（22-36字脱敏）",
    "highlight_private": "珍藏版长合作说明"
  },
  "p4_wordcloud": {
    "title": "年度高频词 · 你的专属嘴替",
    "subtitle": "把一整年敲下的字摊开来看，原来你最惦记这些事",
    "top_sentences": [
      { "phrase": "真实高频短句或口头禅", "tag": "出镜标签", "note": "10-16字趣味点评" }
    ],
    "footnote": "你这一年共对 AI 敲下 X.X 万字，相当于写了 XX 篇千字长文"
  },
  "p5_weight": {
    "title": "你们一起翻过的文字重量",
    "subtitle": "16-26字温柔比喻",
    "model_comment": "20-34字对常用大脑/模型的拟人化趣味点评",
    "coffee_label": "相当于这一年请它喝了"
  },
  "p6_night": {
    "title": "总有一盏灯，陪你到很晚",
    "subtitle": "16-26字网易云式治愈副标题",
    "chronotype_tag": "生物钟标签（4-8字）",
    "latest_story_public": "20-34字脱敏深夜故事",
    "latest_story_private": "20-34字珍藏深夜故事"
  },
  "p7_life": {
    "title": "它陪你走过的 2026 江湖",
    "subtitle": "不止是工作工具，更是生活里的全能搭子",
    "domains": [
      { "name": "领域短名", "pct": 35, "emoji": "📐", "desc_public": "10-16字脱敏亮点", "desc_private": "10-16字珍藏亮点" }
    ],
    "summary_line": "16-24字总结跨界广度"
  },
  "p8_mood": {
    "title": "人机相处脾气图鉴",
    "subtitle": "全量对话实测 · 你在 AI 眼里是什么性格？",
    "mood_summary": "一句好笑的性格诊断（16-26字）",
    "moments": [
      { "tag": "反差名场面", "user_said": "用户原话（脱敏）", "ai_reply": "AI 拟人内心OS（14-24字）", "speaker": "WorkBuddy" }
    ],
    "easter_egg": "20-34字年度最反转/最可爱彩蛋"
  },
  "p9_letter": {
    "salutation": "致 2026 年的你：",
    "lines_public": [
      "14-19字短句1",
      "14-19字短句2",
      "14-19字短句3",
      "14-19字短句4"
    ],
    "lines_private": [
      "珍藏版短句1",
      "珍藏版短句2",
      "珍藏版短句3",
      "珍藏版短句4"
    ],
    "signoff": "—— 你的 2026 AI 搭子"
  },
  "p10_persona": {
    "archetype_title": "4-7字温柔又有记忆点的人格称号",
    "archetype_en": "ENGLISH SUBTITLE",
    "rarity_tag": "2026 稀有度 · 专属身份印章",
    "one_liner": "16-24字适合晒图的人设金句",
    "radar": [
      { "label": "默契度", "score": 94 },
      { "label": "陪伴值", "score": 96 },
      { "label": "好奇心", "score": 92 },
      { "label": "夜猫值", "score": 82 },
      { "label": "生活力", "score": 90 }
    ],
    "footer_cta": "开源免费同款 · github.com/kingshall/my-ai-year"
  }
}
```
