#!/usr/bin/env python3
"""
My AI Year — Zero-Dependency Universal AI & Agent Local Log Collector (v2.2).

100% local, strictly read-only, zero network calls, privacy-first (never reads
API keys, tokens, auth files, cookies, or proxy credentials). Python stdlib only.

Supported Local Agents & IDEs (auto-scanned, strictly read-only):
  - Antigravity (agy), Codex & Codex++, Claude Code, WorkBuddy / CodeBuddy
  - CC-Switch proxy logs (all app_types fallback: MiniMax Code, Claude Desktop,
    Copilot CLI, Grok Build, ZCode, etc. — NEVER reads providers credentials!)
  - Hermes Agent, OpenCode, OpenClaw, DeepSeek Harness (dsh), Kimi Code,
    Qwen Code (千问 CLI), Grok Build, Qoder CLI, Pi / Oh My Pi, Gemini CLI
  - Cursor, Windsurf, Trae, Cline / Roo Code / Kilo Code, Aider

Supported Web / App Chat AI Exports (via --import-export <file-or-dir>):
  - Doubao (豆包), Kimi, Qwen (通义千问), DeepSeek, ChatGPT, Claude Web,
    Yuanbao (腾讯元宝) — supports official JSON/ZIP & exporter Markdown/TXT.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import glob
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# Security & Privacy Redaction
# ---------------------------------------------------------------------------

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"AIza[0-9A-Za-z_\-]{25,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]{16,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9\._\-]{16,}", re.I),
    re.compile(r"(?:api[_-]?key|token|password|passwd|secret)\s*[:=]\s*['\"]?[^\s'\",;]{6,}", re.I),
    re.compile(r"(?:用户名和?密码|密码|口令|密钥|秘钥)(?:分别是|分别为|都是|为|是)?\s*[:：]?\s*[^\s，。；,;\n]{4,}"),
    re.compile(r"eyJ[A-Za-z0-9_\-]{12,}\.eyJ[A-Za-z0-9_\-]{12,}\.[A-Za-z0-9_\-]{12,}"),
    re.compile(r"https?://[^\s]*(?:token|key|secret|pwd|pass|sub|subscribe)=[^\s&]+", re.I),
]

PII_PATTERNS = [
    (re.compile(r"[A-Za-z]:\\Users\\[^\\/\s\"']+\\?", re.I), "<HOME>/"),
    (re.compile(r"/(?:Users|home)/[^/\s\"']+/?"), "<HOME>/"),
    (re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"), "<EMAIL>"),
    (re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"), "<PHONE>"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}(?::\d+)?\b"), "<IP>"),
]

SYSTEM_NOISE_PREFIXES = (
    "<system", "<USER_SETTINGS", "<ADDITIONAL_METADATA", "This session is being continued",
    "Caveat:", "[Request interrupted", "Warmup", "Summarize this", "Generate a concise title",
    "# AGENTS.md", "You are ", "<environment_context", "<turn_aborted",
    "<teammate-message", "<task-notification", "<command-name>", "<local-command-stdout>",
    "<send_user_message_question_reply>", "Please continue with the conversation",
    "Please continue based on the summarized context", "Your previous response was truncated",
    "Background: The user wants me to", "# Files mentioned by the user:",
    "Base directory for this skill:", "Launching skill:", "Command exited with",
)

# ---------------------------------------------------------------------------
# Full-Corpus Zero-Dependency Chinese + English Keyword & Mood Mining
# ---------------------------------------------------------------------------

CURATED_ZH_WORDS = [
    # High-value action & collaboration verbs
    "分析", "整理", "优化", "总结", "对比", "排查", "搜索", "调研", "检查", "修改",
    "生成", "重构", "润色", "翻译", "提取", "梳理", "核实", "评估", "规划", "设计",
    "安装", "配置", "部署", "测试", "修复", "更新", "备份", "导出", "同步", "清理",
    "审核", "审查", "评审", "复盘", "提炼", "汇总", "合并", "拆分", "转换", "解读",
    "撰写", "起草", "改写", "精简", "补充", "完善", "验证", "演示", "推荐", "解答",
    # Workplace / Document / Study / Life topics
    "方案", "报告", "文档", "表格", "清单", "大纲", "周报", "汇报", "考核", "绩效",
    "课题", "论文", "规范", "标准", "图纸", "合同", "邮件", "邮箱", "简历", "面试",
    "文章", "笔记", "知识库", "摘要", "模板", "排版", "图表", "海报", "卡片", "图片",
    "视频", "音频", "字幕", "截图", "网页", "网站", "小程序", "界面", "配色", "审美",
    "量化", "策略", "因子", "回测", "投研", "研报", "基金", "股票", "财报", "账本",
    "预算", "收入", "支出", "发票", "报销", "税务", "副业", "变现", "产品", "需求",
    "自动化", "工作流", "定时", "提醒", "打卡", "监控", "预警", "简报", "脚本", "代码",
    "程序", "工具", "插件", "技能", "模型", "提示词", "记忆", "代理", "网络", "环境",
    "服务器", "本地", "远程", "终端", "数据库", "缓存", "权限", "安全", "日志", "报错",
    "电脑", "手机", "安卓", "硬盘", "显卡", "电池", "微信", "飞书", "知乎", "小红书",
    "体检", "健康", "营养", "晚饭", "健身", "锻炼", "租房", "旅游", "攻略", "春节",
    "天气", "美食", "电影", "书单", "读书", "学习", "教程", "效率", "灵感", "想法",
    "研发", "工程", "架构", "设计", "运营", "营销", "产品", "合规", "采购", "教学",
    "开源", "仓库", "架构", "逻辑", "原理", "思路", "方法论", "体验", "效果", "质量",
    "豆包", "千问", "通义", "元宝", "大模型", "知识", "创意", "文案", "故事", "日记",
]

CURATED_EN_MAP = {
    "agent": "Agent", "agents": "Agent", "skill": "Skill", "skills": "Skill",
    "mcp": "MCP", "cli": "CLI", "python": "Python", "github": "GitHub",
    "docker": "Docker", "api": "API", "pdf": "PDF", "excel": "Excel",
    "word": "Word", "docx": "Word", "xlsx": "Excel", "ppt": "PPT", "pptx": "PPT",
    "html": "HTML", "css": "CSS", "sql": "SQL", "sqlite": "SQLite",
    "cad": "CAD", "etf": "ETF", "ubuntu": "Ubuntu", "linux": "Linux",
    "cloudflare": "Cloudflare", "prompt": "Prompt", "json": "JSON",
    "markdown": "Markdown", "git": "Git", "ssh": "SSH", "adb": "ADB",
    "node": "Node", "react": "React", "browser": "Browser", "chrome": "Chrome",
    "codex": "Codex", "claude": "Claude", "gemini": "Gemini", "deepseek": "DeepSeek",
    "workbuddy": "WorkBuddy", "antigravity": "Antigravity", "cursor": "Cursor",
    "hermes": "Hermes", "opencode": "OpenCode", "openclaw": "OpenClaw",
    "kimi": "Kimi", "qwen": "千问", "doubao": "豆包", "grok": "Grok",
    "windsurf": "Windsurf", "trae": "Trae", "cline": "Cline", "chatgpt": "ChatGPT",
    "dsh": "dsh", "qoder": "Qoder",
    "ima": "ima", "obsidian": "Obsidian", "notion": "Notion", "feishu": "飞书",
}

CC_SWITCH_APP_MAP: Dict[str, Tuple[str, str]] = {
    "claude": ("claude_code", "Claude Code"),
    "claude_code": ("claude_code", "Claude Code"),
    "claude-desktop": ("claude_desktop", "Claude Desktop"),
    "claude_desktop": ("claude_desktop", "Claude Desktop"),
    "codex": ("codex", "Codex"),
    "codex++": ("codex", "Codex"),
    "gemini": ("gemini_cli", "Gemini CLI"),
    "gemini_cli": ("gemini_cli", "Gemini CLI"),
    "grokbuild": ("grok_build", "Grok Build"),
    "grok_build": ("grok_build", "Grok Build"),
    "grok": ("grok_build", "Grok Build"),
    "opencode": ("opencode", "OpenCode"),
    "hermes": ("hermes", "Hermes Agent"),
    "openclaw": ("openclaw", "OpenClaw"),
    "mcode": ("minimax_code", "MiniMax Code"),
    "minimax": ("minimax_code", "MiniMax Code"),
    "kimid": ("kimi_code", "Kimi Code"),
    "kimi": ("kimi_code", "Kimi Code"),
    "kimi-code": ("kimi_code", "Kimi Code"),
    "kimi_code": ("kimi_code", "Kimi Code"),
    "qwen": ("qwen_code", "Qwen Code"),
    "qwen-code": ("qwen_code", "Qwen Code"),
    "qwen_code": ("qwen_code", "Qwen Code"),
    "dsh": ("deepseek_harness", "DeepSeek Harness"),
    "deepseek": ("deepseek_harness", "DeepSeek Harness"),
    "pi": ("pi_agent", "Pi Agent"),
    "omp": ("pi_agent", "Oh My Pi"),
    "copilot": ("github_copilot", "GitHub Copilot CLI"),
    "antigravity": ("antigravity", "Antigravity"),
    "workbuddy": ("workbuddy", "WorkBuddy"),
    "codebuddy": ("workbuddy", "CodeBuddy"),
    "qoder": ("qoder", "Qoder CLI"),
    "zcode": ("zcode", "ZCode"),
}

WEB_PLATFORM_HINTS: List[Tuple[Tuple[str, ...], str, str]] = [
    (("doubao", "豆包", "coze"), "doubao", "豆包"),
    (("kimi", "moonshot"), "kimi", "Kimi"),
    (("qwen", "qianwen", "tongyi", "千问", "通义"), "qwen", "通义千问"),
    (("deepseek", "深度求索"), "deepseek", "DeepSeek"),
    (("chatgpt", "openai", "gpt"), "chatgpt", "ChatGPT"),
    (("claude", "anthropic"), "claude_web", "Claude 网页版"),
    (("yuanbao", "元宝", "hunyuan"), "yuanbao", "腾讯元宝"),
    (("gemini", "bard"), "gemini_web", "Gemini 网页版"),
    (("grok",), "grok_web", "Grok"),
    (("perplexity",), "perplexity", "Perplexity"),
]

ZH_STOPWORDS = {
    "这个", "那个", "一个", "一些", "一下", "一点", "一样", "一直", "一起", "已经",
    "可以", "可能", "可是", "应该", "需要", "想要", "希望", "觉得", "感觉", "认为",
    "知道", "明白", "理解", "看看", "看下", "来看", "帮我", "帮忙", "请你", "请问",
    "麻烦", "谢谢", "感谢", "不好", "没有", "不是", "不要", "不能", "不会", "不行",
    "怎么", "什么", "为什么", "如何", "是否", "能否", "有没有", "哪个", "哪里", "多少",
    "如果", "因为", "所以", "但是", "而且", "或者", "以及", "然后", "接着", "同时",
    "还是", "就是", "只是", "都是", "也是", "还有", "并且", "不过", "其实", "目前",
    "现在", "今天", "昨天", "明天", "今年", "去年", "时候", "之前", "之后", "以后",
    "里面", "上面", "下面", "前面", "后面", "这里", "那里", "这样", "那样", "这种",
    "我们", "你们", "他们", "自己", "大家", "别人", "人家", "的话", "一下", "进行",
    "使用", "通过", "关于", "对于", "根据", "按照", "比如", "例如", "包括", "相关",
    "所有", "全部", "每个", "其他", "另外", "主要", "具体", "基本", "直接", "继续",
    "重新", "确认", "开始", "完成", "解决", "处理", "实现", "支持", "提供", "作为",
    "内容", "东西", "事情", "情况", "地方", "方面", "部分", "结果", "原因", "时间",
    "文件", "路径", "目录", "当前", "本地", "系统", "默认", "信息", "功能", "方式",
}

TEMPERAMENT_RULES = {
    "polite": ("请", "帮我", "麻烦", "谢谢", "感谢", "辛苦", "拜托", "能否", "可以吗", "不好意思"),
    "direct": ("继续", "直接", "确认执行", "开始吧", "搞定", "按方案", "就这么办", "ok", "好的"),
    "retry": ("不对", "错了", "报错", "失败", "还是不行", "没解决", "重新", "有问题", "重来", "太长", "不够"),
    "curious": ("为什么", "怎么", "原理", "区别", "对比", "调研", "搜索", "了解", "有没有", "值得"),
    "perfectionist": ("优化", "再改", "精简", "全面", "详细", "美观", "更好", "完善", "深度", "严谨"),
}

URL_RE = re.compile(r"https?://\S+")
CODE_BLOCK_RE = re.compile(r"```[\s\S]*?```")
WIN_PATH_RE = re.compile(r"[A-Za-z]:\\[^\s\"'，。；！？]+")
UNIX_PATH_RE = re.compile(r"(?:/[A-Za-z0-9._\-]+){2,}")
CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]{2,}")
EN_WORD_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9_\-]{1,18}\b")


USER_QUERY_RE = re.compile(r"<user_query>([\s\S]*?)</user_query>", re.I)
STRIP_XML_BLOCKS_RE = re.compile(
    r"<(?:system-reminder|cb_summary|conversation_history_summary|additional_data|user_info|environment_context|teammate-message|task-notification|local-command-stdout|command-name|command-message|command-args)[^>]*>[\s\S]*?</(?:system-reminder|cb_summary|conversation_history_summary|additional_data|user_info|environment_context|teammate-message|task-notification|local-command-stdout|command-name|command-message|command-args)>",
    re.I,
)


def extract_human_prompt(raw: str) -> str:
    if not raw:
        return ""
    s = str(raw)
    uqs = USER_QUERY_RE.findall(s)
    if uqs:
        s = " ".join(x.strip() for x in uqs if x.strip())
    else:
        s = STRIP_XML_BLOCKS_RE.sub(" ", s)
    s = re.sub(r"</?user_query>", "", s).strip()
    return s


def scrub_text(text: str, max_len: int = 160) -> str:
    if not text:
        return ""
    s = extract_human_prompt(str(text))
    for pat in SECRET_PATTERNS:
        s = pat.sub("[REDACTED]", s)
    for pat, repl in PII_PATTERNS:
        s = pat.sub(repl, s)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        s = s[:max_len].rstrip() + "…"
    return s


def is_meaningful_user_prompt(text: str) -> bool:
    if not text:
        return False
    t = extract_human_prompt(str(text))
    if len(t) < 2 or len(t) > 2500:
        return False
    for pref in SYSTEM_NOISE_PREFIXES:
        if t.startswith(pref):
            return False
    if t.startswith("{") or t.startswith("```") or (t.startswith("<") and ">" in t[:40]):
        return False
    if t.count("\n") > 18:
        return False
    return True


def clean_for_nlp(text: str) -> str:
    s = extract_human_prompt(str(text or ""))
    s = CODE_BLOCK_RE.sub(" ", s)
    s = URL_RE.sub(" ", s)
    s = WIN_PATH_RE.sub(" ", s)
    s = UNIX_PATH_RE.sub(" ", s)
    for pat in SECRET_PATTERNS:
        s = pat.sub(" ", s)
    for pat, _ in PII_PATTERNS:
        s = pat.sub(" ", s)
    return s.strip()


def open_sqlite_ro(path: Path | str) -> sqlite3.Connection:
    """Open SQLite strictly read-only with safe URI encoding (handles macOS 'Application Support' spaces)."""
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def parse_timestamp(val: Any) -> Optional[dt.datetime]:
    if val is None or val == "":
        return None
    try:
        if isinstance(val, (int, float)):
            num = float(val)
            if num <= 0:
                return None
            if num > 1e15:
                num /= 1e9
            elif num > 1e12:
                num /= 1e3
            return dt.datetime.fromtimestamp(num)
        s = str(val).strip()
        if s.isdigit():
            return parse_timestamp(int(s))
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        s = re.sub(r"(\.\d{6})\d+", r"\1", s)
        parsed = dt.datetime.fromisoformat(s)
        if parsed.tzinfo is not None:
            parsed = parsed.astimezone().replace(tzinfo=None)
        return parsed
    except Exception:
        return None


def classify_tool(raw_name: str) -> str:
    n = (raw_name or "").lower()
    if any(k in n for k in [
        "read", "write", "edit", "replace", "file", "glob", "grep", "find",
        "ls", "list_dir", "view_file", "patch", "notebook", "doc", "xlsx", "pdf", "str_replace"
    ]):
        return "翻阅与整理文档"
    if any(k in n for k in [
        "bash", "command", "shell", "exec", "terminal", "powershell", "pwsh", "run_", "python", "node"
    ]):
        return "动手运行程序"
    if any(k in n for k in [
        "web", "search", "fetch", "browser", "url", "http", "curl", "crawl", "keenable"
    ]):
        return "全网查资料"
    if any(k in n for k in [
        "mcp", "skill", "plugin", "ima", "gmail", "gdoc", "gsheet", "slack", "wechat", "cloudflare", "connector"
    ]):
        return "调用技能与插件"
    if any(k in n for k in [
        "subagent", "agent", "task", "plan", "todo", "step", "focus", "memory", "workflow", "collab", "swarm"
    ]):
        return "拆解规划与协作"
    if any(k in n for k in ["image", "vision", "screenshot", "photo", "media"]):
        return "看图与多模态"
    return "其他日常协助"


def normalize_model_name(name: Optional[str]) -> str:
    if not name:
        return "unknown"
    s = str(name).strip()
    if not s or s.lower() in ("none", "null", "<synthetic>", "auto", "unknown"):
        return "unknown"
    return s


def estimate_usd_cost(model: str, non_cached_in: int, cache_read: int, cache_write: int, out: int) -> float:
    m = (model or "").lower()
    if any(k in m for k in ["flash", "mini", "haiku", "lite"]):
        rates = (0.30, 0.03, 0.35, 1.50)
    elif any(k in m for k in ["deepseek", "qwen", "glm", "hy3", "hy4", "kimi"]):
        rates = (0.55, 0.08, 0.60, 2.20)
    elif any(k in m for k in ["opus", "xhigh", "pro", "terra", "sol", "gpt-5", "gpt-6", "claude"]):
        rates = (3.00, 0.30, 3.75, 15.00)
    else:
        rates = (1.50, 0.15, 1.80, 6.00)
    return (
        (max(0, non_cached_in) * rates[0])
        + (max(0, cache_read) * rates[1])
        + (max(0, cache_write) * rates[2])
        + (max(0, out) * rates[3])
    ) / 1_000_000.0


def compute_book_metaphor(total_tokens: int) -> Dict[str, Any]:
    """Convert raw token count into warm, intuitive reading equivalents."""
    # Roughly 1 token ~= 0.7 Chinese chars (mixed CN/EN/code)
    est_chars = int(total_tokens * 0.7)
    if est_chars >= 20_000_000:
        # 《三体》全三部曲约 88 万字；《三体 I》约 20 万字
        return {
            "count": max(1, round(est_chars / 880_000)),
            "book_name": "《三体》全集",
            "est_chars": est_chars,
        }
    if est_chars >= 2_000_000:
        return {
            "count": max(1, round(est_chars / 200_000)),
            "book_name": "《三体》",
            "est_chars": est_chars,
        }
    return {
        "count": max(1, round(est_chars / 30_000)),
        "book_name": "《小王子》",
        "est_chars": est_chars,
    }


# ---------------------------------------------------------------------------
# Event / Session / Full-Corpus Language Accumulator
# ---------------------------------------------------------------------------

class AgentCollector:
    def __init__(self, year: int, device_label: str, only_agent: str = ""):
        self.year = year
        self.device_label = device_label
        self.only_agent = only_agent.strip().lower()
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.daily: Dict[str, Dict[str, Any]] = {}
        self.monthly: Dict[str, Dict[str, Any]] = {}
        self.hourly = [0] * 24
        self.weekdays = [0] * 7
        self.tool_categories: collections.Counter = collections.Counter()
        self.tool_names: collections.Counter = collections.Counter()
        self.models: Dict[str, Dict[str, Any]] = {}
        self.late_night_candidates: List[Dict[str, Any]] = []
        self.session_records: List[Dict[str, Any]] = []
        self.prompt_samples: List[Dict[str, Any]] = []

        # V2 Full-Corpus Language & Mood Stats (100% of real user messages!)
        self.text_stats: Dict[str, Any] = {
            "analyzed_prompts": 0,
            "total_user_chars": 0,
            "longest_prompt_chars": 0,
            "temperament": {k: 0 for k in TEMPERAMENT_RULES},
            "word_counts": {},       # curated CN + EN meaningful words
            "bigram_counts": {},     # discovered CJK 2-grams for domain discovery
            "short_phrases": {},     # recurring short user sentences (2-14 chars)
            "first_encounter": None, # earliest meaningful user prompt of the year
        }
        self._word_counter: collections.Counter = collections.Counter()
        self._bigram_counter: collections.Counter = collections.Counter()
        self._phrase_counter: collections.Counter = collections.Counter()

        self.proxy_stats: Dict[str, Any] = {
            "requests": 0,
            "error_count": 0,
            "status_codes": {},
            "avg_latency_ms": 0.0,
            "latency_sum_ms": 0.0,
            "latency_count": 0,
            "total_cost_usd": 0.0,
            "cache_saved_usd": 0.0,
            "input_tokens": 0,
            "output_tokens": 0,
            "cache_read_tokens": 0,
            "by_app": {},
        }
        self._ccs_app_ts: Dict[str, List[dt.datetime]] = collections.defaultdict(list)
        self.automation_stats: Dict[str, Any] = {
            "defined_automations": 0,
            "automation_runs": 0,
            "automation_names": [],
        }
        self.skills_count = 0
        self.devices: List[str] = [device_label]

    def allow_agent(self, agent_id: str) -> bool:
        return not self.only_agent or agent_id.lower() == self.only_agent

    def _ensure_agent(self, agent_id: str, display_name: str, default_devices: Optional[List[str]] = None) -> Dict[str, Any]:
        if agent_id not in self.agents:
            devs = list(default_devices) if default_devices is not None else [self.device_label]
            self.agents[agent_id] = {
                "id": agent_id,
                "name": display_name,
                "devices": devs,
                "sessions": 0,
                "interactive_sessions": 0,
                "background_sessions": 0,
                "user_messages": 0,
                "assistant_turns": 0,
                "tool_calls": 0,
                "input_tokens_non_cached": 0,
                "cache_read_tokens": 0,
                "cache_write_tokens": 0,
                "output_tokens": 0,
                "estimated_cost_usd": 0.0,
                "credits_used": 0.0,
                "active_days": [],
                "first_date": None,
                "last_date": None,
                "_active_day_set": set(),
            }
        elif default_devices is None and self.device_label not in self.agents[agent_id]["devices"]:
            self.agents[agent_id]["devices"].append(self.device_label)
        return self.agents[agent_id]

    def in_year(self, d: Optional[dt.datetime]) -> bool:
        return d is not None and d.year == self.year

    def record_activity_ts(
        self,
        agent_id: str,
        display_name: str,
        ts: Optional[dt.datetime],
        kind: str = "message",
        weight: int = 1,
        context_title: str = "",
    ) -> None:
        if not self.allow_agent(agent_id) or not self.in_year(ts):
            return
        ag = self._ensure_agent(agent_id, display_name)
        day_str = ts.strftime("%Y-%m-%d")
        mon_str = ts.strftime("%Y-%m")
        ag["_active_day_set"].add(day_str)
        if ag["first_date"] is None or day_str < ag["first_date"]:
            ag["first_date"] = day_str
        if ag["last_date"] is None or day_str > ag["last_date"]:
            ag["last_date"] = day_str

        d_entry = self.daily.setdefault(day_str, {"events": 0, "user_messages": 0, "tool_calls": 0, "by_agent": {}})
        d_entry["events"] += weight
        d_entry["by_agent"][agent_id] = d_entry["by_agent"].get(agent_id, 0) + weight
        if kind == "user_msg":
            d_entry["user_messages"] += weight
        elif kind == "tool":
            d_entry["tool_calls"] += weight

        m_entry = self.monthly.setdefault(mon_str, {"sessions": 0, "user_messages": 0, "tool_calls": 0, "events": 0, "by_agent": {}})
        m_entry["events"] += weight
        m_entry["by_agent"][agent_id] = m_entry["by_agent"].get(agent_id, 0) + weight
        if kind == "session":
            m_entry["sessions"] += weight
        elif kind == "user_msg":
            m_entry["user_messages"] += weight
        elif kind == "tool":
            m_entry["tool_calls"] += weight

        if kind in ("user_msg", "turn", "session"):
            self.hourly[ts.hour] += 1
            self.weekdays[ts.weekday()] += 1
            if ts.hour < 5 or ts.hour >= 23:
                night_score = (ts.hour * 60 + ts.minute) if ts.hour < 5 else -100 + ts.minute
                self.late_night_candidates.append({
                    "datetime": ts.strftime("%Y-%m-%d %H:%M"),
                    "date": day_str,
                    "time": ts.strftime("%H:%M"),
                    "hour": ts.hour,
                    "minute": ts.minute,
                    "night_score": night_score,
                    "agent": agent_id,
                    "agent_name": display_name,
                    "kind": kind,
                    "title": scrub_text(context_title, 90),
                })

    def record_tokens(
        self,
        agent_id: str,
        display_name: str,
        model: str,
        non_cached_in: int = 0,
        cache_read: int = 0,
        cache_write: int = 0,
        out: int = 0,
        exact_cost_usd: Optional[float] = None,
        count_call: bool = True,
    ) -> None:
        if not self.allow_agent(agent_id):
            return
        ag = self._ensure_agent(agent_id, display_name)
        non_cached_in = max(0, int(non_cached_in or 0))
        cache_read = max(0, int(cache_read or 0))
        cache_write = max(0, int(cache_write or 0))
        out = max(0, int(out or 0))

        ag["input_tokens_non_cached"] += non_cached_in
        ag["cache_read_tokens"] += cache_read
        ag["cache_write_tokens"] += cache_write
        ag["output_tokens"] += out

        cost = exact_cost_usd if exact_cost_usd is not None else estimate_usd_cost(model, non_cached_in, cache_read, cache_write, out)
        ag["estimated_cost_usd"] += cost

        mn = normalize_model_name(model)
        if mn != "unknown":
            mrec = self.models.setdefault(mn, {
                "model": mn,
                "calls": 0,
                "total_tokens": 0,
                "output_tokens": 0,
                "agents": [],
            })
            if count_call:
                mrec["calls"] += 1
            mrec["total_tokens"] += non_cached_in + cache_read + cache_write + out
            mrec["output_tokens"] += out
            if agent_id not in mrec["agents"]:
                mrec["agents"].append(agent_id)

    def record_tool(self, agent_id: str, display_name: str, tool_name: str, ts: Optional[dt.datetime] = None) -> None:
        if not self.allow_agent(agent_id):
            return
        ag = self._ensure_agent(agent_id, display_name)
        ag["tool_calls"] += 1
        cat = classify_tool(tool_name)
        self.tool_categories[cat] += 1
        clean_tool = re.sub(r"[^A-Za-z0-9_\-\.:]", "", str(tool_name or "tool"))[:48]
        if clean_tool:
            self.tool_names[clean_tool] += 1
        if ts:
            self.record_activity_ts(agent_id, display_name, ts, kind="tool", weight=1)

    def analyze_user_prompt(self, agent_id: str, display_name: str, ts: Optional[dt.datetime], raw_text: str) -> None:
        """Full-corpus NLP mining on EVERY meaningful human prompt!"""
        if not self.allow_agent(agent_id) or not self.in_year(ts):
            return
        if not is_meaningful_user_prompt(raw_text):
            return
        cleaned = scrub_text(raw_text, 160)
        if len(cleaned) < 2:
            return

        # 1. Track sample pool for deep Agent semantic reading
        self.prompt_samples.append({
            "agent": agent_id,
            "date": ts.strftime("%Y-%m-%d"),
            "month": ts.strftime("%Y-%m"),
            "time": ts.strftime("%H:%M"),
            "text": cleaned,
        })

        # 2. First encounter of the year (earliest meaningful prompt >= 4 chars)
        ts_str = ts.strftime("%Y-%m-%d %H:%M")
        fe = self.text_stats["first_encounter"]
        if len(cleaned) >= 4 and (fe is None or ts_str < fe["datetime"]):
            self.text_stats["first_encounter"] = {
                "datetime": ts_str,
                "date": ts.strftime("%Y-%m-%d"),
                "time": ts.strftime("%H:%M"),
                "agent": agent_id,
                "agent_name": display_name,
                "snippet": scrub_text(raw_text, 70),
            }

        # 3. Full-corpus char volume & temperament rules
        nlp_txt = clean_for_nlp(raw_text)
        if not nlp_txt:
            return
        self.text_stats["analyzed_prompts"] += 1
        self.text_stats["total_user_chars"] += len(nlp_txt)
        if len(nlp_txt) > self.text_stats["longest_prompt_chars"]:
            self.text_stats["longest_prompt_chars"] = len(nlp_txt)

        low = nlp_txt.lower()
        for dim, kws in TEMPERAMENT_RULES.items():
            if any(kw in low for kw in kws):
                self.text_stats["temperament"][dim] += 1

        # 4. Full-corpus curated Chinese keyword counting (doc-frequency per message avoids spam skew!)
        seen_in_msg: Set[str] = set()
        for w in CURATED_ZH_WORDS:
            if w in nlp_txt:
                self._word_counter[w] += 1
                seen_in_msg.add(w)

        # 5. Curated English/tech term counting
        for m in EN_WORD_RE.findall(nlp_txt):
            canon = CURATED_EN_MAP.get(m.lower())
            if canon and canon not in seen_in_msg:
                self._word_counter[canon] += 1
                seen_in_msg.add(canon)

        # 6. Statistical CJK 2-gram discovery (for user's own unique domain terms)
        msg_bigrams: Set[str] = set()
        for run in CJK_RUN_RE.findall(nlp_txt):
            if len(run) > 40:
                continue
            for i in range(len(run) - 1):
                bg = run[i:i + 2]
                if bg not in ZH_STOPWORDS and bg not in seen_in_msg:
                    msg_bigrams.add(bg)
        for bg in msg_bigrams:
            self._bigram_counter[bg] += 1

        # 7. Recurring short catchphrases / sentences (2-14 chars)
        short = re.sub(r"[，。！？,.!?：:\s]+$", "", nlp_txt).strip()
        if 2 <= len(short) <= 14 and not short.startswith("<") and "[REDACTED]" not in short:
            self._phrase_counter[short] += 1

    def add_session_record(
        self,
        agent_id: str,
        display_name: str,
        session_id: str,
        ts: Optional[dt.datetime],
        title: str,
        turns: int = 0,
        tool_calls: int = 0,
        is_bg: bool = False,
    ) -> None:
        if not self.allow_agent(agent_id) or not self.in_year(ts):
            return
        self.session_records.append({
            "agent": agent_id,
            "agent_name": display_name,
            "session_id": str(session_id)[:24],
            "date": ts.strftime("%Y-%m-%d"),
            "month": ts.strftime("%Y-%m"),
            "time": ts.strftime("%H:%M"),
            "title": scrub_text(title, 90),
            "turns": int(turns),
            "tool_calls": int(tool_calls),
            "is_bg": bool(is_bg),
        })

    # -----------------------------------------------------------------------
    # Adapter 1: Antigravity (agy)
    # -----------------------------------------------------------------------
    def collect_antigravity(self, home: Path) -> None:
        if not self.allow_agent("antigravity"):
            return
        ag_dir = home / ".gemini" / "antigravity"
        if not ag_dir.exists():
            return
        agent_id, display = "antigravity", "Antigravity"

        titles: Dict[str, str] = {}
        cs_db = ag_dir / "conversation_summaries.db"
        if cs_db.exists():
            try:
                conn = open_sqlite_ro(cs_db)
                for cid, title, preview in conn.execute(
                    "SELECT conversation_id, title, preview FROM conversation_summaries"
                ).fetchall():
                    titles[str(cid)] = title or preview or ""
                conn.close()
            except Exception:
                pass

        for sdir in [home / ".agents" / "skills", home / ".claude" / "skills"]:
            if sdir.exists():
                self.skills_count += sum(1 for p in sdir.iterdir() if p.is_dir())

        brain_dir = ag_dir / "brain"
        if not brain_dir.exists():
            return

        for tf in glob.glob(str(brain_dir / "*" / ".system_generated" / "logs" / "transcript.jsonl")):
            conv_id = Path(tf).parents[2].name
            title = titles.get(conv_id, "")
            sess_first_ts: Optional[dt.datetime] = None
            sess_turns = 0
            sess_tools = 0
            try:
                with open(tf, "r", encoding="utf-8", errors="ignore") as fh:
                    for line in fh:
                        if not line.strip():
                            continue
                        try:
                            obj = json.loads(line)
                        except Exception:
                            continue
                        ts = parse_timestamp(obj.get("created_at"))
                        if not self.in_year(ts):
                            continue
                        if sess_first_ts is None or ts < sess_first_ts:
                            sess_first_ts = ts
                        typ = obj.get("type")
                        if typ == "USER_INPUT":
                            ag = self._ensure_agent(agent_id, display)
                            ag["user_messages"] += 1
                            content = obj.get("content", "")
                            if isinstance(content, list):
                                content = " ".join(str(x.get("text", "")) for x in content if isinstance(x, dict))
                            if not title and isinstance(content, str):
                                title = scrub_text(content, 70)
                            self.record_activity_ts(agent_id, display, ts, kind="user_msg", context_title=title)
                            self.analyze_user_prompt(agent_id, display, ts, str(content))
                        elif typ == "PLANNER_RESPONSE":
                            ag = self._ensure_agent(agent_id, display)
                            ag["assistant_turns"] += 1
                            sess_turns += 1
                            self.record_activity_ts(agent_id, display, ts, kind="turn", context_title=title)
                            self.record_tokens(
                                agent_id, display, obj.get("model") or "unknown",
                                non_cached_in=int(obj.get("input_tokens") or 0),
                                cache_read=int(obj.get("cache_read_tokens") or 0),
                                out=int(obj.get("output_tokens") or 0),
                            )
                            tcs = obj.get("tool_calls")
                            if isinstance(tcs, list):
                                for tc in tcs:
                                    tname = tc.get("name", "tool") if isinstance(tc, dict) else str(tc)
                                    self.record_tool(agent_id, display, tname, ts=ts)
                                    sess_tools += 1
            except Exception:
                continue

            if sess_first_ts is not None:
                ag = self._ensure_agent(agent_id, display)
                ag["sessions"] += 1
                ag["interactive_sessions"] += 1
                self.record_activity_ts(agent_id, display, sess_first_ts, kind="session", context_title=title)
                self.add_session_record(agent_id, display, conv_id, sess_first_ts, title, turns=sess_turns, tool_calls=sess_tools)

    # -----------------------------------------------------------------------
    # Adapter 2: CC-Switch (proxy request logs only; NEVER reads providers!)
    # -----------------------------------------------------------------------
    def collect_cc_switch(self, home: Path) -> Tuple[Optional[dt.datetime], Optional[dt.datetime], Set[str]]:
        ccs_db = home / ".cc-switch" / "cc-switch.db"
        if not ccs_db.exists():
            return None, None, set()
        min_ts: Optional[dt.datetime] = None
        max_ts: Optional[dt.datetime] = None
        apps_covered: Set[str] = set()
        try:
            conn = open_sqlite_ro(ccs_db)
            tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            if "proxy_request_logs" not in tables:
                conn.close()
                return None, None, set()
            q = """
                SELECT app_type, model, input_tokens, output_tokens, cache_read_tokens,
                       cache_creation_tokens, input_token_semantics, total_cost_usd,
                       cache_read_cost_usd, latency_ms, status_code, created_at
                FROM proxy_request_logs
            """
            for row in conn.execute(q):
                (app_type, model, in_t, out_t, cr_t, cw_t, sem, cost_usd, cr_cost, lat_ms, status, created_at) = row
                ts = parse_timestamp(created_at)
                if not self.in_year(ts):
                    continue
                app_raw = (app_type or "codex").strip().lower()
                mapped_id, _ = CC_SWITCH_APP_MAP.get(app_raw, (f"ccs_{re.sub(r'[^a-z0-9_]+', '_', app_raw)}", app_raw))
                if not self.allow_agent(mapped_id) and not self.allow_agent(app_raw):
                    continue
                if min_ts is None or ts < min_ts:
                    min_ts = ts
                if max_ts is None or ts > max_ts:
                    max_ts = ts
                apps_covered.add(mapped_id)
                self._ccs_app_ts[mapped_id].append(ts)
                in_t = int(in_t or 0)
                out_t = int(out_t or 0)
                cr_t = int(cr_t or 0)
                cw_t = int(cw_t or 0)
                cost_usd = float(cost_usd or 0.0)
                cr_cost = float(cr_cost or 0.0)

                self.proxy_stats["requests"] += 1
                self.proxy_stats["input_tokens"] += in_t
                self.proxy_stats["output_tokens"] += out_t
                self.proxy_stats["cache_read_tokens"] += cr_t
                self.proxy_stats["total_cost_usd"] += cost_usd
                if cr_cost > 0:
                    self.proxy_stats["cache_saved_usd"] += cr_cost * 9.0
                elif cr_t > 0:
                    self.proxy_stats["cache_saved_usd"] += (cr_t / 1_000_000.0) * 1.35

                if lat_ms and lat_ms > 0:
                    self.proxy_stats["latency_sum_ms"] += float(lat_ms)
                    self.proxy_stats["latency_count"] += 1
                sc = str(status or 200)
                self.proxy_stats["status_codes"][sc] = self.proxy_stats["status_codes"].get(sc, 0) + 1
                if status and int(status) >= 400:
                    self.proxy_stats["error_count"] += 1

                by_app = self.proxy_stats["by_app"].setdefault(mapped_id, {
                    "raw_app": app_raw,
                    "requests": 0, "non_cached_in": 0, "cache_read": 0, "cache_write": 0,
                    "output": 0, "cost_usd": 0.0, "models": {}
                })
                if (sem and "inclusive" in str(sem).lower()) or (mapped_id == "codex" and in_t >= cr_t):
                    non_cached = max(0, in_t - cr_t)
                else:
                    non_cached = in_t
                by_app["requests"] += 1
                by_app["non_cached_in"] += non_cached
                by_app["cache_read"] += cr_t
                by_app["cache_write"] += cw_t
                by_app["output"] += out_t
                by_app["cost_usd"] += cost_usd
                mn = normalize_model_name(model)
                if mn != "unknown":
                    m_info = by_app["models"].setdefault(mn, {"calls": 0, "tokens": 0, "out": 0})
                    m_info["calls"] += 1
                    m_info["tokens"] += non_cached + cr_t + cw_t + out_t
                    m_info["out"] += out_t
            conn.close()
        except Exception:
            pass
        return min_ts, max_ts, apps_covered

    def apply_cc_switch_fallback(self) -> None:
        """Credit any CC-Switch proxied app_type not already covered by native local logs."""
        for mapped_id, pa in self.proxy_stats["by_app"].items():
            if not self.allow_agent(mapped_id):
                continue
            existing = self.agents.get(mapped_id)
            if existing and (existing["sessions"] > 0 or existing["assistant_turns"] > 0 or existing["user_messages"] > 0):
                continue
            if pa.get("requests", 0) <= 0:
                continue
            raw_app = pa.get("raw_app", mapped_id)
            _, display = CC_SWITCH_APP_MAP.get(raw_app, (mapped_id, raw_app.replace("_", " ").title()))
            ag = self._ensure_agent(mapped_id, display)
            ag["assistant_turns"] += int(pa["requests"])
            ag["input_tokens_non_cached"] += int(pa["non_cached_in"])
            ag["cache_read_tokens"] += int(pa["cache_read"])
            ag["cache_write_tokens"] += int(pa["cache_write"])
            ag["output_tokens"] += int(pa["output"])
            ag["estimated_cost_usd"] += float(pa["cost_usd"])

            ts_list = sorted(self._ccs_app_ts.get(mapped_id, []))
            est_sessions = 0
            prev_ts: Optional[dt.datetime] = None
            for ts in ts_list:
                if prev_ts is None or (ts - prev_ts).total_seconds() > 1800:
                    est_sessions += 1
                    self.record_activity_ts(mapped_id, display, ts, kind="session", context_title=f"{display} 对话")
                self.record_activity_ts(mapped_id, display, ts, kind="turn", context_title=f"{display} 对话")
                prev_ts = ts
            ag["sessions"] += est_sessions
            ag["interactive_sessions"] += est_sessions

            for mn, minfo in pa["models"].items():
                mrec = self.models.setdefault(mn, {"model": mn, "calls": 0, "total_tokens": 0, "output_tokens": 0, "agents": []})
                mrec["calls"] += minfo["calls"]
                mrec["total_tokens"] += minfo["tokens"]
                mrec["output_tokens"] += minfo["out"]
                if mapped_id not in mrec["agents"]:
                    mrec["agents"].append(mapped_id)

    # -----------------------------------------------------------------------
    # Adapter 3: Codex & Codex++ (SQLite + legacy JSONL)
    # -----------------------------------------------------------------------
    def collect_codex(
        self,
        home: Path,
        ccs_min: Optional[dt.datetime],
        ccs_max: Optional[dt.datetime],
        ccs_apps: Set[str],
    ) -> None:
        if not self.allow_agent("codex"):
            return
        cx_dirs: List[Path] = []
        env_cx = os.environ.get("CODEX_HOME", "").strip()
        if env_cx:
            cx_dirs.append(Path(env_cx).expanduser())
        for cand in (home / ".codex", home / ".codex++", home / ".codex-plusplus"):
            if cand.exists() and cand.resolve() not in {p.resolve() for p in cx_dirs if p.exists()}:
                cx_dirs.append(cand)
        cx_dirs = [p for p in cx_dirs if p.exists()]
        if not cx_dirs:
            return
        cx_dir = cx_dirs[0]
        agent_id, display = "codex", "Codex"
        handled_sqlite = False

        if "codex" in ccs_apps and "codex" in self.proxy_stats["by_app"]:
            pa = self.proxy_stats["by_app"]["codex"]
            ag = self._ensure_agent(agent_id, display)
            ag["input_tokens_non_cached"] += pa["non_cached_in"]
            ag["cache_read_tokens"] += pa["cache_read"]
            ag["cache_write_tokens"] += pa["cache_write"]
            ag["output_tokens"] += pa["output"]
            ag["estimated_cost_usd"] += pa["cost_usd"]
            for mn, minfo in pa["models"].items():
                mrec = self.models.setdefault(mn, {"model": mn, "calls": 0, "total_tokens": 0, "output_tokens": 0, "agents": []})
                mrec["calls"] += minfo["calls"]
                mrec["total_tokens"] += minfo["tokens"]
                mrec["output_tokens"] += minfo["out"]
                if agent_id not in mrec["agents"]:
                    mrec["agents"].append(agent_id)

        state_dbs = sorted(db for d in cx_dirs for db in glob.glob(str(d / "state_*.sqlite")))
        hist_dbs = sorted(db for d in cx_dirs for db in glob.glob(str(d / "thread_history_*.sqlite")))
        if state_dbs:
            handled_sqlite = True
            child_threads: Set[str] = set()
            thread_meta: Dict[str, Dict[str, Any]] = {}
            seen_token_watermarks: Set[Tuple[str, int]] = set()
            try:
                conn = open_sqlite_ro(state_dbs[-1])
                tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                if "thread_spawn_edges" in tables:
                    for (cid,) in conn.execute("SELECT child_thread_id FROM thread_spawn_edges").fetchall():
                        child_threads.add(str(cid))
                if "threads" in tables:
                    for tid, cr, up, model, title, first_msg, tok_used in conn.execute(
                        "SELECT id, created_at, updated_at, model, title, first_user_message, tokens_used FROM threads"
                    ):
                        ts = parse_timestamp(cr) or parse_timestamp(up)
                        if not self.in_year(ts):
                            continue
                        is_child = str(tid) in child_threads
                        thread_meta[str(tid)] = {
                            "ts": ts,
                            "model": model or "unknown",
                            "title": title or first_msg or "",
                            "is_child": is_child,
                        }
                        ag = self._ensure_agent(agent_id, display)
                        ag["sessions"] += 1
                        if is_child:
                            ag["background_sessions"] += 1
                        else:
                            ag["interactive_sessions"] += 1
                        self.record_activity_ts(agent_id, display, ts, kind="session", context_title=title or first_msg or "")

                        outside_ccs = (
                            "codex" not in ccs_apps
                            or ccs_max is None
                            or ts > ccs_max
                            or (ccs_min is not None and ts < ccs_min)
                        )
                        tok = int(tok_used or 0)
                        if outside_ccs and tok > 0 and not is_child:
                            wm_key = (ts.strftime("%Y-%m"), tok)
                            if wm_key not in seen_token_watermarks and tok < 150_000_000:
                                seen_token_watermarks.add(wm_key)
                                est_cache = int(tok * 0.85)
                                est_out = int(tok * 0.02)
                                est_in = max(0, tok - est_cache - est_out)
                                self.record_tokens(agent_id, display, model or "unknown", non_cached_in=est_in, cache_read=est_cache, out=est_out)
                            elif model:
                                self.record_tokens(agent_id, display, model, 0, 0, 0, 0, count_call=True)
                conn.close()
            except Exception:
                pass

            per_thread_turns: collections.Counter = collections.Counter()
            per_thread_tools: collections.Counter = collections.Counter()
            if hist_dbs:
                try:
                    conn = open_sqlite_ro(hist_dbs[-1])
                    for tid, itype, cr_ms, ijson in conn.execute(
                        "SELECT thread_id, item_type, created_at_ms, item_json FROM thread_items"
                    ):
                        ts = parse_timestamp(cr_ms)
                        if not ts and str(tid) in thread_meta:
                            ts = thread_meta[str(tid)]["ts"]
                        if not self.in_year(ts):
                            continue
                        t_title = thread_meta.get(str(tid), {}).get("title", "")
                        if itype == "userMessage":
                            ag = self._ensure_agent(agent_id, display)
                            ag["user_messages"] += 1
                            self.record_activity_ts(agent_id, display, ts, kind="user_msg", context_title=t_title)
                            try:
                                obj = json.loads(ijson) if ijson else {}
                                parts = obj.get("content", [])
                                txt = ""
                                if isinstance(parts, list):
                                    txt = " ".join(p.get("text", "") for p in parts if isinstance(p, dict) and p.get("type") in ("text", "input_text"))
                                elif isinstance(parts, str):
                                    txt = parts
                                self.analyze_user_prompt(agent_id, display, ts, txt)
                            except Exception:
                                pass
                        elif itype == "agentMessage":
                            ag = self._ensure_agent(agent_id, display)
                            ag["assistant_turns"] += 1
                            per_thread_turns[str(tid)] += 1
                            self.record_activity_ts(agent_id, display, ts, kind="turn", context_title=t_title)
                        elif itype in ("fileChange", "commandExecution", "webSearch", "mcpToolCall", "imageView", "collabAgentToolCall", "plan"):
                            tname = itype
                            if itype == "mcpToolCall" and ijson:
                                try:
                                    obj = json.loads(ijson)
                                    tname = f"mcp:{obj.get('tool') or obj.get('server') or 'call'}"
                                except Exception:
                                    pass
                            self.record_tool(agent_id, display, tname, ts=ts)
                            per_thread_tools[str(tid)] += 1
                    conn.close()
                except Exception:
                    pass

            for tid, meta in thread_meta.items():
                self.add_session_record(
                    agent_id, display, tid, meta["ts"], meta["title"],
                    turns=per_thread_turns[tid], tool_calls=per_thread_tools[tid], is_bg=meta["is_child"]
                )

        # Legacy JSONL path (across Codex / Codex++ / CODEX_HOME)
        jsonl_files: List[str] = []
        for d in cx_dirs:
            jsonl_files.extend(glob.glob(str(d / "sessions" / "**" / "*.jsonl"), recursive=True))
            jsonl_files.extend(glob.glob(str(d / "archived_sessions" / "**" / "*.jsonl"), recursive=True))
        for jf in jsonl_files:
            sess_ts = None
            sess_title = ""
            sess_tools = 0
            sess_turns = 0
            model = "unknown"
            try:
                with open(jf, "r", encoding="utf-8", errors="ignore") as fh:
                    for line in fh:
                        if not line.strip():
                            continue
                        try:
                            obj = json.loads(line)
                        except Exception:
                            continue
                        ts = parse_timestamp(obj.get("timestamp"))
                        if not self.in_year(ts):
                            continue
                        if sess_ts is None:
                            sess_ts = ts
                        typ = obj.get("type")
                        payload = obj.get("payload") if isinstance(obj.get("payload"), dict) else obj
                        if typ == "session_meta":
                            model = payload.get("model") or model
                        elif typ == "event_msg" and payload.get("type") == "user_message":
                            ag = self._ensure_agent(agent_id, display)
                            ag["user_messages"] += 1
                            txt = payload.get("message") or ""
                            if not sess_title:
                                sess_title = scrub_text(txt, 70)
                            self.record_activity_ts(agent_id, display, ts, kind="user_msg", context_title=sess_title)
                            self.analyze_user_prompt(agent_id, display, ts, txt)
                        elif typ == "event_msg" and payload.get("type") == "token_count":
                            info = payload.get("info") or {}
                            last_u = info.get("last_token_usage") or {}
                            if last_u:
                                in_t = int(last_u.get("input_tokens") or 0)
                                cr_t = int(last_u.get("cached_input_tokens") or 0)
                                out_t = int(last_u.get("output_tokens") or 0)
                                self.record_tokens(agent_id, display, model, non_cached_in=max(0, in_t - cr_t), cache_read=cr_t, out=out_t)
                        elif typ == "response_item":
                            pt = payload.get("type")
                            if pt in ("function_call", "custom_tool_call"):
                                self.record_tool(agent_id, display, payload.get("name", "tool"), ts=ts)
                                sess_tools += 1
                            elif pt == "message" and payload.get("role") == "assistant":
                                ag = self._ensure_agent(agent_id, display)
                                ag["assistant_turns"] += 1
                                sess_turns += 1
            except Exception:
                continue
            if sess_ts and not handled_sqlite:
                ag = self._ensure_agent(agent_id, display)
                ag["sessions"] += 1
                ag["interactive_sessions"] += 1
                self.record_activity_ts(agent_id, display, sess_ts, kind="session", context_title=sess_title)
                self.add_session_record(agent_id, display, Path(jf).stem, sess_ts, sess_title, turns=sess_turns, tool_calls=sess_tools)

    # -----------------------------------------------------------------------
    # Adapter 4: Claude Code (~/.claude/)
    # -----------------------------------------------------------------------
    def collect_claude_code(self, home: Path) -> None:
        if not self.allow_agent("claude_code"):
            return
        c_dir = home / ".claude"
        if not c_dir.exists():
            return
        agent_id, display = "claude_code", "Claude Code"
        seen_msg_usage: Dict[str, Tuple[str, int, int, int, int]] = {}

        for pf in glob.glob(str(c_dir / "projects" / "**" / "*.jsonl"), recursive=True):
            sess_id = Path(pf).stem
            sess_first_ts: Optional[dt.datetime] = None
            sess_title = ""
            sess_turns = 0
            sess_tools = 0
            try:
                with open(pf, "r", encoding="utf-8", errors="ignore") as fh:
                    for line in fh:
                        if not line.strip():
                            continue
                        try:
                            obj = json.loads(line)
                        except Exception:
                            continue
                        ts = parse_timestamp(obj.get("timestamp"))
                        if not self.in_year(ts):
                            continue
                        if sess_first_ts is None or ts < sess_first_ts:
                            sess_first_ts = ts
                        typ = obj.get("type")
                        msg = obj.get("message")
                        if typ == "user" and not obj.get("isMeta"):
                            content = msg.get("content") if isinstance(msg, dict) else ""
                            text_parts: List[str] = []
                            is_tool_result_only = False
                            if isinstance(content, str):
                                text_parts.append(content)
                            elif isinstance(content, list):
                                types_in = {b.get("type") for b in content if isinstance(b, dict)}
                                if types_in == {"tool_result"}:
                                    is_tool_result_only = True
                                for b in content:
                                    if isinstance(b, dict) and b.get("type") == "text":
                                        text_parts.append(str(b.get("text", "")))
                            if not is_tool_result_only:
                                ag = self._ensure_agent(agent_id, display)
                                ag["user_messages"] += 1
                                full_txt = " ".join(text_parts).strip()
                                if not sess_title and is_meaningful_user_prompt(full_txt):
                                    sess_title = scrub_text(full_txt, 70)
                                self.record_activity_ts(agent_id, display, ts, kind="user_msg", context_title=sess_title)
                                self.analyze_user_prompt(agent_id, display, ts, full_txt)
                        elif typ == "assistant" and isinstance(msg, dict):
                            ag = self._ensure_agent(agent_id, display)
                            ag["assistant_turns"] += 1
                            sess_turns += 1
                            self.record_activity_ts(agent_id, display, ts, kind="turn", context_title=sess_title)
                            content = msg.get("content")
                            if isinstance(content, list):
                                for b in content:
                                    if isinstance(b, dict) and b.get("type") == "tool_use":
                                        self.record_tool(agent_id, display, b.get("name", "tool"), ts=ts)
                                        sess_tools += 1
                            usage = msg.get("usage")
                            if isinstance(usage, dict):
                                mid = str(msg.get("id") or obj.get("uuid") or f"{sess_id}:{sess_turns}")
                                mname = msg.get("model") or "unknown"
                                in_t = int(usage.get("input_tokens") or 0)
                                out_t = int(usage.get("output_tokens") or 0)
                                cr_t = int(usage.get("cache_read_input_tokens") or 0)
                                cw_t = int(usage.get("cache_creation_input_tokens") or 0)
                                prev = seen_msg_usage.get(mid)
                                if prev is None or (in_t + out_t + cr_t + cw_t) >= (prev[1] + prev[2] + prev[3] + prev[4]):
                                    seen_msg_usage[mid] = (mname, in_t, cr_t, cw_t, out_t)
            except Exception:
                continue

            if sess_first_ts is not None:
                ag = self._ensure_agent(agent_id, display)
                ag["sessions"] += 1
                ag["interactive_sessions"] += 1
                self.record_activity_ts(agent_id, display, sess_first_ts, kind="session", context_title=sess_title)
                self.add_session_record(agent_id, display, sess_id, sess_first_ts, sess_title, turns=sess_turns, tool_calls=sess_tools)

        for mname, in_t, cr_t, cw_t, out_t in seen_msg_usage.values():
            self.record_tokens(agent_id, display, mname, non_cached_in=in_t, cache_read=cr_t, cache_write=cw_t, out=out_t)

    # -----------------------------------------------------------------------
    # Adapter 5: WorkBuddy & CodeBuddy (~/.workbuddy & ~/.codebuddy)
    # -----------------------------------------------------------------------
    def collect_workbuddy(self, home: Path) -> None:
        if not self.allow_agent("workbuddy"):
            return
        wb_dir = home / ".workbuddy"
        cb_dir = home / ".codebuddy"
        if not wb_dir.exists() and not cb_dir.exists():
            return
        agent_id, display = "workbuddy", "WorkBuddy"

        session_meta: Dict[str, Dict[str, Any]] = {}
        wb_db = wb_dir / "workbuddy.db"
        if wb_db.exists():
            try:
                conn = open_sqlite_ro(wb_db)
                tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                if "sessions" in tables:
                    for sid, title, ctitle, model, cr, up, is_bg in conn.execute(
                        "SELECT id, title, custom_title, model, created_at, updated_at, is_background_automation FROM sessions WHERE deleted_at IS NULL"
                    ):
                        ts = parse_timestamp(cr) or parse_timestamp(up)
                        session_meta[str(sid)] = {
                            "title": ctitle or title or "",
                            "model": model or "unknown",
                            "ts": ts,
                            "is_bg": bool(is_bg),
                        }
                if "session_usage" in tables:
                    total_credits = 0.0
                    for (cj,) in conn.execute("SELECT credit_json FROM session_usage WHERE credit_json IS NOT NULL"):
                        try:
                            d = json.loads(cj)
                            if isinstance(d, dict):
                                total_credits += sum(float(v) for v in d.values() if isinstance(v, (int, float)))
                        except Exception:
                            pass
                    if total_credits > 0:
                        self._ensure_agent(agent_id, display)["credits_used"] += round(total_credits, 2)
                if "automations" in tables:
                    rows = conn.execute("SELECT name FROM automations WHERE deleted_at IS NULL").fetchall()
                    self.automation_stats["defined_automations"] += len(rows)
                    self.automation_stats["automation_names"].extend(scrub_text(r[0], 40) for r in rows if r[0])
                if "automation_runs" in tables:
                    rcnt = sum(1 for (cr,) in conn.execute("SELECT created_at FROM automation_runs") if self.in_year(parse_timestamp(cr)))
                    self.automation_stats["automation_runs"] += rcnt
                if "local_skills" in tables:
                    scnt = conn.execute("SELECT COUNT(*) FROM local_skills WHERE disabled IS NULL OR disabled = 0").fetchone()[0]
                    self.skills_count += int(scnt or 0)
                conn.close()
            except Exception:
                pass

        proj_files: List[str] = []
        for root in (wb_dir, cb_dir):
            if (root / "projects").exists():
                proj_files.extend(glob.glob(str(root / "projects" / "**" / "*.jsonl"), recursive=True))

        seen_usage_keys: Dict[str, Tuple[str, int, int, int, int]] = {}
        seen_sessions: Set[str] = set()

        for pf in proj_files:
            file_sid = Path(pf).stem
            meta = session_meta.get(file_sid, {})
            sess_title = meta.get("title", "")
            sess_model = meta.get("model", "unknown")
            sess_is_bg = bool(meta.get("is_bg", False))
            sess_first_ts: Optional[dt.datetime] = meta.get("ts")
            sess_turns = 0
            sess_tools = 0
            has_year_event = False

            try:
                with open(pf, "r", encoding="utf-8", errors="ignore") as fh:
                    for line_idx, line in enumerate(fh):
                        if not line.strip():
                            continue
                        try:
                            obj = json.loads(line)
                        except Exception:
                            continue
                        ts = parse_timestamp(obj.get("timestamp"))
                        if not self.in_year(ts):
                            continue
                        has_year_event = True
                        if sess_first_ts is None or ts < sess_first_ts:
                            sess_first_ts = ts

                        typ = obj.get("type")
                        role = obj.get("role")
                        pd = obj.get("providerData") if isinstance(obj.get("providerData"), dict) else {}
                        cur_model = normalize_model_name(pd.get("model") or pd.get("requestModelName") or pd.get("requestModelId") or sess_model)

                        if typ == "ai-title" and obj.get("aiTitle"):
                            sess_title = obj["aiTitle"]

                        if typ == "message":
                            if role == "user":
                                content = obj.get("content", "")
                                if isinstance(content, list):
                                    content = "\n".join(str(b.get("text", "")) for b in content if isinstance(b, dict))
                                human_txt = extract_human_prompt(str(content))
                                if human_txt:
                                    ag = self._ensure_agent(agent_id, display)
                                    ag["user_messages"] += 1
                                    if not sess_title and is_meaningful_user_prompt(human_txt):
                                        sess_title = scrub_text(human_txt, 70)
                                    self.record_activity_ts(agent_id, display, ts, kind="user_msg", context_title=sess_title)
                                    if not sess_is_bg:
                                        self.analyze_user_prompt(agent_id, display, ts, human_txt)
                            elif role == "assistant":
                                ag = self._ensure_agent(agent_id, display)
                                ag["assistant_turns"] += 1
                                sess_turns += 1
                                self.record_activity_ts(agent_id, display, ts, kind="turn", context_title=sess_title)
                        elif typ == "function_call":
                            self.record_tool(agent_id, display, obj.get("name", "tool"), ts=ts)
                            sess_tools += 1

                        pd_usage = pd.get("usage")
                        if isinstance(pd_usage, dict):
                            ukey = f"wb_pd:{pd.get('conversationRequestId') or pd.get('messageId') or f'{file_sid}:{line_idx}'}"
                            in_t = int(pd_usage.get("inputTokens") or pd_usage.get("input_tokens") or 0)
                            out_t = int(pd_usage.get("outputTokens") or pd_usage.get("output_tokens") or 0)
                            cr_t = 0
                            in_det = pd_usage.get("inputTokensDetails")
                            if isinstance(in_det, list):
                                for item in in_det:
                                    if isinstance(item, dict):
                                        cr_t += int(item.get("cached_tokens") or 0)
                            elif isinstance(in_det, dict):
                                cr_t = int(in_det.get("cached_tokens") or 0)
                            non_cached = max(0, in_t - cr_t) if in_t >= cr_t else in_t
                            prev = seen_usage_keys.get(ukey)
                            if prev is None or (non_cached + cr_t + out_t) >= (prev[1] + prev[2] + prev[4]):
                                seen_usage_keys[ukey] = (cur_model, non_cached, cr_t, 0, out_t)

                        msg = obj.get("message")
                        if isinstance(msg, dict):
                            m_role = msg.get("role")
                            if typ == "user" or m_role == "user":
                                content = msg.get("content", "")
                                if isinstance(content, list):
                                    content = " ".join(str(b.get("text", "")) for b in content if isinstance(b, dict) and b.get("type") == "text")
                                if isinstance(content, str) and content.strip():
                                    ag = self._ensure_agent(agent_id, display)
                                    ag["user_messages"] += 1
                                    self.record_activity_ts(agent_id, display, ts, kind="user_msg", context_title=sess_title)
                                    if not sess_is_bg:
                                        self.analyze_user_prompt(agent_id, display, ts, content)
                            elif typ == "assistant" or m_role == "assistant":
                                ag = self._ensure_agent(agent_id, display)
                                ag["assistant_turns"] += 1
                                sess_turns += 1
                                content = msg.get("content")
                                if isinstance(content, list):
                                    for b in content:
                                        if isinstance(b, dict) and b.get("type") == "tool_use":
                                            self.record_tool(agent_id, display, b.get("name", "tool"), ts=ts)
                                            sess_tools += 1
                            m_usage = msg.get("usage")
                            if isinstance(m_usage, dict):
                                ukey = f"wb_msg:{msg.get('id') or obj.get('uuid') or f'{file_sid}:{line_idx}'}"
                                m_mod = normalize_model_name(msg.get("model") or cur_model)
                                in_t = int(m_usage.get("input_tokens") or 0)
                                out_t = int(m_usage.get("output_tokens") or 0)
                                cr_t = int(m_usage.get("cache_read_input_tokens") or 0)
                                cw_t = int(m_usage.get("cache_creation_input_tokens") or 0)
                                non_cached = max(0, in_t - cr_t) if in_t >= cr_t else in_t
                                prev = seen_usage_keys.get(ukey)
                                if prev is None or (non_cached + cr_t + cw_t + out_t) >= (prev[1] + prev[2] + prev[3] + prev[4]):
                                    seen_usage_keys[ukey] = (m_mod, non_cached, cr_t, cw_t, out_t)
            except Exception:
                continue

            if has_year_event and sess_first_ts is not None:
                seen_sessions.add(file_sid)
                ag = self._ensure_agent(agent_id, display)
                ag["sessions"] += 1
                if sess_is_bg:
                    ag["background_sessions"] += 1
                else:
                    ag["interactive_sessions"] += 1
                self.record_activity_ts(agent_id, display, sess_first_ts, kind="session", context_title=sess_title)
                self.add_session_record(
                    agent_id, display, file_sid, sess_first_ts, sess_title,
                    turns=sess_turns, tool_calls=sess_tools, is_bg=sess_is_bg
                )

        for sid, meta in session_meta.items():
            if sid not in seen_sessions and self.in_year(meta.get("ts")):
                ag = self._ensure_agent(agent_id, display)
                ag["sessions"] += 1
                if meta["is_bg"]:
                    ag["background_sessions"] += 1
                else:
                    ag["interactive_sessions"] += 1
                self.record_activity_ts(agent_id, display, meta["ts"], kind="session", context_title=meta["title"])
                self.add_session_record(agent_id, display, sid, meta["ts"], meta["title"], is_bg=meta["is_bg"])

        for mname, non_c, cr_t, cw_t, out_t in seen_usage_keys.values():
            self.record_tokens(agent_id, display, mname, non_cached_in=non_c, cache_read=cr_t, cache_write=cw_t, out=out_t)

    # -----------------------------------------------------------------------
    # Adapter 6: Gemini CLI
    # -----------------------------------------------------------------------
    def collect_gemini_cli(self, home: Path) -> None:
        if not self.allow_agent("gemini_cli"):
            return
        g_tmp = home / ".gemini" / "tmp"
        if not g_tmp.exists():
            return
        agent_id, display = "gemini_cli", "Gemini CLI"
        for cf in glob.glob(str(g_tmp / "*" / "chats" / "*.json")):
            try:
                data = json.loads(Path(cf).read_text(encoding="utf-8", errors="ignore"))
            except Exception:
                continue
            msgs = data.get("messages") if isinstance(data, dict) else None
            if not isinstance(msgs, list):
                continue
            sess_ts = parse_timestamp(data.get("startTime"))
            sess_title = ""
            sess_tools = 0
            sess_turns = 0
            for m in msgs:
                if not isinstance(m, dict):
                    continue
                ts = parse_timestamp(m.get("timestamp")) or sess_ts
                if not self.in_year(ts):
                    continue
                if sess_ts is None:
                    sess_ts = ts
                t = m.get("type")
                if t == "user":
                    ag = self._ensure_agent(agent_id, display)
                    ag["user_messages"] += 1
                    txt = str(m.get("content") or "")
                    if not sess_title:
                        sess_title = scrub_text(txt, 70)
                    self.record_activity_ts(agent_id, display, ts, kind="user_msg", context_title=sess_title)
                    self.analyze_user_prompt(agent_id, display, ts, txt)
                elif t == "gemini":
                    ag = self._ensure_agent(agent_id, display)
                    ag["assistant_turns"] += 1
                    sess_turns += 1
                    toks = m.get("tokens") or {}
                    if isinstance(toks, dict):
                        self.record_tokens(
                            agent_id, display, m.get("model") or "gemini",
                            non_cached_in=int(toks.get("input") or 0),
                            cache_read=int(toks.get("cached") or 0),
                            out=int(toks.get("output") or 0),
                        )
                    for tc in (m.get("toolCalls") or []):
                        if isinstance(tc, dict):
                            self.record_tool(agent_id, display, tc.get("name", "tool"), ts=ts)
                            sess_tools += 1
            if sess_ts and self.in_year(sess_ts):
                ag = self._ensure_agent(agent_id, display)
                ag["sessions"] += 1
                ag["interactive_sessions"] += 1
                self.record_activity_ts(agent_id, display, sess_ts, kind="session", context_title=sess_title)
                self.add_session_record(agent_id, display, Path(cf).stem, sess_ts, sess_title, turns=sess_turns, tool_calls=sess_tools)

    # -----------------------------------------------------------------------
    # Adapter 7: Cursor
    # -----------------------------------------------------------------------
    def collect_cursor(self, home: Path) -> None:
        if not self.allow_agent("cursor"):
            return
        candidates = [
            home / "AppData" / "Roaming" / "Cursor" / "User" / "globalStorage" / "state.vscdb",
            home / "Library" / "Application Support" / "Cursor" / "User" / "globalStorage" / "state.vscdb",
            home / ".config" / "Cursor" / "User" / "globalStorage" / "state.vscdb",
        ]
        dbp = next((p for p in candidates if p.exists()), None)
        if not dbp:
            return
        agent_id, display = "cursor", "Cursor"
        try:
            conn = open_sqlite_ro(dbp)
            for k, v in conn.execute("SELECT key, value FROM cursorDiskKV WHERE key LIKE 'composerData:%' LIMIT 500"):
                try:
                    obj = json.loads(v)
                except Exception:
                    continue
                ts = parse_timestamp(obj.get("createdAt") or obj.get("lastUpdatedAt"))
                if not self.in_year(ts):
                    continue
                title = obj.get("name") or ""
                ag = self._ensure_agent(agent_id, display)
                ag["sessions"] += 1
                ag["interactive_sessions"] += 1
                self.record_activity_ts(agent_id, display, ts, kind="session", context_title=title)
                conv = obj.get("conversation") or []
                u_cnt = sum(1 for c in conv if isinstance(c, dict) and c.get("type") == 1)
                a_cnt = sum(1 for c in conv if isinstance(c, dict) and c.get("type") == 2)
                ag["user_messages"] += u_cnt
                ag["assistant_turns"] += a_cnt
                self.add_session_record(agent_id, display, k.split(":")[-1], ts, title, turns=a_cnt)
            conn.close()
        except Exception:
            pass

    # -----------------------------------------------------------------------
    # Shared Resilient Helpers for Additional Local Agents & Web Exports
    # -----------------------------------------------------------------------
    @staticmethod
    def _extract_text_from_content(content: Any) -> str:
        if content is None:
            return ""
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts: List[str] = []
            for item in content:
                if isinstance(item, str):
                    parts.append(item)
                elif isinstance(item, dict):
                    itype = str(item.get("type") or "").lower()
                    if itype in ("", "text", "input_text", "output_text", "markdown", "prompt"):
                        txt = item.get("text") or item.get("content") or item.get("value") or ""
                        if isinstance(txt, str) and txt:
                            parts.append(txt)
            return "\n".join(parts)
        if isinstance(content, dict):
            return str(content.get("text") or content.get("content") or "")
        return str(content)

    @staticmethod
    def _read_lines_maybe_zstd(path: Path) -> Optional[List[str]]:
        suf = path.suffix.lower()
        if suf in (".zst", ".zstd"):
            try:
                from compression import zstd as std_zstd  # type: ignore
                return std_zstd.decompress(path.read_bytes()).decode("utf-8", errors="ignore").splitlines()
            except Exception:
                pass
            try:
                import zstandard  # type: ignore
                dctx = zstandard.ZstdDecompressor()
                with open(path, "rb") as fh:
                    with dctx.stream_reader(fh) as reader:
                        return reader.read().decode("utf-8", errors="ignore").splitlines()
            except Exception:
                pass
            zbin = shutil.which("zstd")
            if zbin:
                try:
                    res = subprocess.run([zbin, "-dc", "--no-progress", str(path)], capture_output=True, timeout=20)
                    if res.returncode == 0:
                        return res.stdout.decode("utf-8", errors="ignore").splitlines()
                except Exception:
                    pass
            return None
        try:
            return path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            return None

    def _ingest_generic_jsonl(
        self,
        agent_id: str,
        display: str,
        sess_id: str,
        lines: Iterable[str],
        fallback_ts: Optional[dt.datetime],
        default_title: str = "",
    ) -> bool:
        sess_first_ts: Optional[dt.datetime] = None
        sess_title = default_title
        sess_turns = 0
        sess_tools = 0
        sess_user = 0
        has_event = False
        cur_model = "unknown"
        est_chars = 0
        saw_tokens = False

        for line in lines:
            if not line or not line.strip():
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            if not isinstance(obj, dict):
                continue

            payload = obj.get("payload") if isinstance(obj.get("payload"), dict) else (
                obj.get("data") if isinstance(obj.get("data"), dict) else obj
            )
            msg = obj.get("message") if isinstance(obj.get("message"), dict) else (
                payload.get("message") if isinstance(payload.get("message"), dict) else None
            )
            ts = (
                parse_timestamp(obj.get("timestamp") or obj.get("created_at") or obj.get("createdAt") or obj.get("time") or obj.get("ts"))
                or parse_timestamp(payload.get("timestamp") or payload.get("created_at") or payload.get("createdAt"))
                or (parse_timestamp(msg.get("timestamp") or msg.get("created_at")) if msg else None)
                or fallback_ts
            )
            if not self.in_year(ts):
                continue

            m_cand = normalize_model_name(
                obj.get("model") or payload.get("model") or (msg.get("model") if msg else None)
            )
            if m_cand != "unknown":
                cur_model = m_cand

            if not sess_title:
                t_cand = obj.get("title") or payload.get("title") or obj.get("summary")
                if isinstance(t_cand, str) and t_cand.strip():
                    sess_title = scrub_text(t_cand, 70)

            typ = str(obj.get("type") or obj.get("event") or payload.get("type") or "").lower()
            role = str(
                obj.get("role")
                or (msg.get("role") if msg else "")
                or payload.get("role")
                or ""
            ).lower()

            is_user = role in ("user", "human") or typ in ("user", "user_message", "user_input", "prompt", "turn.user")
            is_asst = role in ("assistant", "model", "ai") or typ in ("assistant", "assistant_message", "model_response", "turn.assistant")

            if is_user:
                raw_c = (msg.get("content") if msg else None)
                if raw_c is None:
                    raw_c = payload.get("content") or payload.get("text") or payload.get("message") or obj.get("content") or obj.get("text")
                if isinstance(raw_c, list) and raw_c and all(isinstance(b, dict) and b.get("type") == "tool_result" for b in raw_c):
                    is_user = False
                if is_user:
                    txt = self._extract_text_from_content(raw_c).strip()
                    has_event = True
                    if sess_first_ts is None or ts < sess_first_ts:
                        sess_first_ts = ts
                    ag = self._ensure_agent(agent_id, display)
                    ag["user_messages"] += 1
                    sess_user += 1
                    est_chars += len(txt)
                    if not sess_title and is_meaningful_user_prompt(txt):
                        sess_title = scrub_text(txt, 70)
                    self.record_activity_ts(agent_id, display, ts, kind="user_msg", context_title=sess_title)
                    if txt:
                        self.analyze_user_prompt(agent_id, display, ts, txt)

            if is_asst:
                has_event = True
                if sess_first_ts is None or ts < sess_first_ts:
                    sess_first_ts = ts
                ag = self._ensure_agent(agent_id, display)
                ag["assistant_turns"] += 1
                sess_turns += 1
                raw_c = (msg.get("content") if msg else None) or payload.get("content") or obj.get("content") or ""
                est_chars += len(self._extract_text_from_content(raw_c))
                self.record_activity_ts(agent_id, display, ts, kind="turn", context_title=sess_title)
                if isinstance(raw_c, list):
                    for b in raw_c:
                        if isinstance(b, dict) and b.get("type") in ("tool_use", "tool_call", "function_call"):
                            self.record_tool(agent_id, display, b.get("name", "tool"), ts=ts)
                            sess_tools += 1

            tcs = (msg.get("tool_calls") if msg else None) or payload.get("tool_calls") or obj.get("tool_calls")
            if isinstance(tcs, list):
                for tc in tcs:
                    has_event = True
                    if sess_first_ts is None or ts < sess_first_ts:
                        sess_first_ts = ts
                    if isinstance(tc, dict):
                        fn = tc.get("function") if isinstance(tc.get("function"), dict) else {}
                        tname = fn.get("name") or tc.get("name") or tc.get("tool") or "tool"
                    else:
                        tname = str(tc)
                    self.record_tool(agent_id, display, tname, ts=ts)
                    sess_tools += 1
            elif typ in ("tool_call", "tool_use", "function_call", "tool.start", "tool_execution"):
                has_event = True
                if sess_first_ts is None or ts < sess_first_ts:
                    sess_first_ts = ts
                tname = payload.get("name") or payload.get("tool") or obj.get("name") or obj.get("tool") or "tool"
                self.record_tool(agent_id, display, str(tname), ts=ts)
                sess_tools += 1

            usage = (msg.get("usage") if msg else None) or payload.get("usage") or obj.get("usage")
            if isinstance(usage, dict):
                in_t = int(usage.get("input_tokens") or usage.get("prompt_tokens") or usage.get("inputTokens") or 0)
                out_t = int(usage.get("output_tokens") or usage.get("completion_tokens") or usage.get("outputTokens") or 0)
                cr_t = int(usage.get("cache_read_input_tokens") or usage.get("cached_tokens") or usage.get("cache_read_tokens") or 0)
                cw_t = int(usage.get("cache_creation_input_tokens") or usage.get("cache_write_tokens") or 0)
                if in_t + out_t + cr_t + cw_t > 0:
                    saw_tokens = True
                    non_c = max(0, in_t - cr_t) if in_t >= cr_t else in_t
                    self.record_tokens(agent_id, display, cur_model, non_cached_in=non_c, cache_read=cr_t, cache_write=cw_t, out=out_t)

        if has_event and sess_first_ts is not None:
            if not saw_tokens and est_chars > 0:
                est_tok = max(1, int(est_chars / 0.7))
                self.record_tokens(agent_id, display, cur_model, non_cached_in=int(est_tok * 0.4), out=int(est_tok * 0.6), exact_cost_usd=0.0, count_call=False)
            ag = self._ensure_agent(agent_id, display)
            ag["sessions"] += 1
            ag["interactive_sessions"] += 1
            self.record_activity_ts(agent_id, display, sess_first_ts, kind="session", context_title=sess_title)
            self.add_session_record(agent_id, display, sess_id, sess_first_ts, sess_title, turns=max(sess_turns, sess_user), tool_calls=sess_tools)
            return True
        return False

    def _collect_jsonl_glob(self, agent_id: str, display: str, patterns: List[str]) -> None:
        if not self.allow_agent(agent_id):
            return
        seen_paths: Set[str] = set()
        for pat in patterns:
            for fp in glob.glob(pat, recursive=True):
                p = Path(fp)
                if not p.is_file():
                    continue
                rkey = str(p.resolve())
                if rkey in seen_paths:
                    continue
                seen_paths.add(rkey)
                low_name = p.name.lower()
                if any(bad in low_name for bad in ("auth", "token", "secret", "credential", "config", "settings", "session_index")):
                    continue
                try:
                    mtime = dt.datetime.fromtimestamp(p.stat().st_mtime)
                except Exception:
                    mtime = None
                lines = self._read_lines_maybe_zstd(p)
                if lines is None:
                    if self.in_year(mtime):
                        ag = self._ensure_agent(agent_id, display)
                        ag["sessions"] += 1
                        ag["interactive_sessions"] += 1
                        self.record_activity_ts(agent_id, display, mtime, kind="session", context_title=f"{display} 会话")
                    continue
                if p.suffix.lower() == ".json":
                    try:
                        data = json.loads("\n".join(lines))
                        if isinstance(data, list):
                            lines = [json.dumps(x, ensure_ascii=False) for x in data if isinstance(x, dict)]
                        elif isinstance(data, dict):
                            arr = data.get("messages") or data.get("history") or data.get("events") or data.get("items")
                            if isinstance(arr, list):
                                lines = [json.dumps(x, ensure_ascii=False) for x in arr if isinstance(x, dict)]
                    except Exception:
                        continue
                self._ingest_generic_jsonl(agent_id, display, p.stem, lines, fallback_ts=mtime)

    # -----------------------------------------------------------------------
    # Adapter 8: Hermes Agent (~/.hermes/state.db & sessions/)
    # -----------------------------------------------------------------------
    def collect_hermes(self, home: Path) -> None:
        if not self.allow_agent("hermes"):
            return
        h_dir = Path(os.environ.get("HERMES_HOME", "")).expanduser() if os.environ.get("HERMES_HOME") else (home / ".hermes")
        if not h_dir.exists():
            return
        agent_id, display = "hermes", "Hermes Agent"
        seen_sids: Set[str] = set()

        db_path = h_dir / "state.db"
        if db_path.exists():
            try:
                conn = open_sqlite_ro(db_path)
                tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                sess_meta: Dict[str, Tuple[Optional[dt.datetime], str, str]] = {}
                if "sessions" in tables:
                    cols = [r[1] for r in conn.execute("PRAGMA table_info(sessions)").fetchall()]
                    id_col = "id" if "id" in cols else ("session_id" if "session_id" in cols else cols[0])
                    ts_col = next((c for c in ("created_at", "started_at", "updated_at", "timestamp") if c in cols), None)
                    title_col = next((c for c in ("title", "name", "summary") if c in cols), None)
                    model_col = next((c for c in ("model", "model_name") if c in cols), None)
                    q_cols = [id_col] + [c for c in (ts_col, title_col, model_col) if c]
                    for row in conn.execute(f"SELECT {', '.join(q_cols)} FROM sessions"):
                        sid = str(row[0])
                        idx = 1
                        ts = parse_timestamp(row[idx]) if ts_col else None
                        if ts_col:
                            idx += 1
                        title = str(row[idx] or "") if title_col else ""
                        if title_col:
                            idx += 1
                        model = str(row[idx] or "unknown") if model_col else "unknown"
                        sess_meta[sid] = (ts, title, model)

                if "messages" in tables:
                    cols = [r[1] for r in conn.execute("PRAGMA table_info(messages)").fetchall()]
                    sid_col = next((c for c in ("session_id", "conversation_id", "thread_id") if c in cols), None)
                    role_col = next((c for c in ("role", "sender", "type") if c in cols), None)
                    content_col = next((c for c in ("content", "text", "body", "message") if c in cols), None)
                    ts_col = next((c for c in ("created_at", "timestamp", "ts") if c in cols), None)
                    if sid_col and role_col and content_col:
                        by_sid: Dict[str, List[str]] = collections.defaultdict(list)
                        q_cols = [sid_col, role_col, content_col] + ([ts_col] if ts_col else [])
                        for row in conn.execute(f"SELECT {', '.join(q_cols)} FROM messages"):
                            sid = str(row[0])
                            rec: Dict[str, Any] = {"role": row[1], "content": row[2]}
                            if ts_col:
                                rec["timestamp"] = row[3]
                            meta = sess_meta.get(sid)
                            if meta and meta[2] != "unknown":
                                rec["model"] = meta[2]
                            by_sid[sid].append(json.dumps(rec, ensure_ascii=False))
                        for sid, lines in by_sid.items():
                            meta = sess_meta.get(sid, (None, "", "unknown"))
                            if self._ingest_generic_jsonl(agent_id, display, sid, lines, fallback_ts=meta[0], default_title=meta[1]):
                                seen_sids.add(sid)
                conn.close()
            except Exception:
                pass

        if (h_dir / "sessions").exists():
            for fp in glob.glob(str(h_dir / "sessions" / "**" / "*.json*"), recursive=True):
                p = Path(fp)
                if p.stem in seen_sids or not p.is_file():
                    continue
                self._collect_jsonl_glob(agent_id, display, [str(p)])

    # -----------------------------------------------------------------------
    # Adapter 9: OpenCode (~/.local/share/opencode/)
    # -----------------------------------------------------------------------
    def collect_opencode(self, home: Path) -> None:
        if not self.allow_agent("opencode"):
            return
        roots = [
            home / ".local" / "share" / "opencode",
            home / "Library" / "Application Support" / "opencode",
            home / "AppData" / "Local" / "opencode",
            home / "AppData" / "Roaming" / "opencode",
            home / ".opencode",
        ]
        agent_id, display = "opencode", "OpenCode"
        seen_sids: Set[str] = set()
        for root in roots:
            if not root.exists():
                continue
            db_path = root / "opencode.db"
            if db_path.exists():
                try:
                    conn = open_sqlite_ro(db_path)
                    tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
                    if "session" in tables:
                        scols = [r[1] for r in conn.execute("PRAGMA table_info(session)").fetchall()]
                        id_c = "id" if "id" in scols else scols[0]
                        ti_c = "title" if "title" in scols else None
                        ts_c = next((c for c in ("time_created", "created_at", "time_updated") if c in scols), None)
                        sess_rows = conn.execute(f"SELECT {id_c}" + (f", {ti_c}" if ti_c else ", ''") + (f", {ts_c}" if ts_c else ", NULL") + " FROM session").fetchall()
                        msg_by_sess: Dict[str, List[str]] = collections.defaultdict(list)
                        if "message" in tables:
                            mcols = [r[1] for r in conn.execute("PRAGMA table_info(message)").fetchall()]
                            if "session_id" in mcols and "data" in mcols:
                                mts_c = "time_created" if "time_created" in mcols else None
                                for mrow in conn.execute("SELECT session_id, data" + (f", {mts_c}" if mts_c else ", NULL") + " FROM message"):
                                    try:
                                        d = json.loads(mrow[1]) if isinstance(mrow[1], str) else {}
                                    except Exception:
                                        continue
                                    if isinstance(d, dict):
                                        if mrow[2] and not d.get("timestamp"):
                                            d["timestamp"] = mrow[2]
                                        msg_by_sess[str(mrow[0])].append(json.dumps(d, ensure_ascii=False))
                        for sid, title, raw_ts in sess_rows:
                            sid = str(sid)
                            ts = parse_timestamp(raw_ts)
                            if sid in msg_by_sess:
                                if self._ingest_generic_jsonl(agent_id, display, sid, msg_by_sess[sid], fallback_ts=ts, default_title=str(title or "")):
                                    seen_sids.add(sid)
                            elif self.in_year(ts):
                                seen_sids.add(sid)
                                ag = self._ensure_agent(agent_id, display)
                                ag["sessions"] += 1
                                ag["interactive_sessions"] += 1
                                self.record_activity_ts(agent_id, display, ts, kind="session", context_title=str(title or ""))
                                self.add_session_record(agent_id, display, sid, ts, str(title or ""))
                    conn.close()
                except Exception:
                    pass
            if (root / "storage").exists() and not seen_sids:
                self._collect_jsonl_glob(agent_id, display, [str(root / "storage" / "message" / "**" / "*.json")])

    # -----------------------------------------------------------------------
    # Adapters 10-16: OpenClaw, DeepSeek Harness (dsh), Kimi Code,
    #                 Qwen Code, Grok Build, Qoder CLI, Pi / Oh My Pi
    # -----------------------------------------------------------------------
    def collect_cli_agents_extended(self, home: Path) -> None:
        oc_root = Path(os.environ.get("OPENCLAW_HOME", "")).expanduser() if os.environ.get("OPENCLAW_HOME") else (home / ".openclaw")
        if oc_root.exists():
            self._collect_jsonl_glob("openclaw", "OpenClaw", [
                str(oc_root / "agents" / "*" / "sessions" / "*.jsonl"),
                str(oc_root / "sessions" / "**" / "*.jsonl"),
            ])

        dsh_root = Path(os.environ.get("DSH_HOME", "")).expanduser() if os.environ.get("DSH_HOME") else (home / ".dsh")
        if dsh_root.exists():
            self._collect_jsonl_glob("deepseek_harness", "DeepSeek Harness", [
                str(dsh_root / "sessions" / "**" / "*.jsonl"),
                str(dsh_root / "sessions" / "**" / "*.jsonl.zstd"),
                str(dsh_root / "sessions" / "**" / "*.jsonl.zst"),
            ])

        kimi_roots = []
        if os.environ.get("KIMI_CODE_HOME"):
            kimi_roots.append(Path(os.environ["KIMI_CODE_HOME"]).expanduser())
        kimi_roots.extend([home / ".kimi-code", home / ".kimi"])
        kimi_pats = []
        for kr in kimi_roots:
            if kr.exists():
                kimi_pats.extend([
                    str(kr / "sessions" / "**" / "wire.jsonl"),
                    str(kr / "sessions" / "**" / "*.jsonl"),
                ])
        if kimi_pats:
            self._collect_jsonl_glob("kimi_code", "Kimi Code", kimi_pats)

        qwen_root = Path(os.environ.get("QWEN_HOME", "")).expanduser() if os.environ.get("QWEN_HOME") else (home / ".qwen")
        if qwen_root.exists():
            self._collect_jsonl_glob("qwen_code", "Qwen Code", [
                str(qwen_root / "tmp" / "*" / "chats" / "*.json"),
                str(qwen_root / "tmp" / "*" / "logs.json"),
                str(qwen_root / "projects" / "**" / "*.jsonl"),
            ])

        grok_root = Path(os.environ.get("GROK_HOME", "")).expanduser() if os.environ.get("GROK_HOME") else (home / ".grok")
        if grok_root.exists():
            self._collect_jsonl_glob("grok_build", "Grok Build", [
                str(grok_root / "sessions" / "**" / "*.jsonl"),
                str(grok_root / "sessions" / "**" / "*.json"),
            ])

        qoder_root = home / ".qoder"
        if qoder_root.exists():
            self._collect_jsonl_glob("qoder", "Qoder CLI", [
                str(qoder_root / "projects" / "**" / "*.jsonl"),
                str(qoder_root / "sessions" / "**" / "*.jsonl"),
            ])

        pi_pats = []
        if os.environ.get("PI_CODING_AGENT_SESSION_DIR"):
            pi_pats.append(str(Path(os.environ["PI_CODING_AGENT_SESSION_DIR"]).expanduser() / "**" / "*.jsonl"))
        for pr in (home / ".pi" / "agent" / "sessions", home / ".omp" / "sessions"):
            if pr.exists():
                pi_pats.append(str(pr / "**" / "*.jsonl"))
        if pi_pats:
            self._collect_jsonl_glob("pi_agent", "Pi Agent", pi_pats)

    # -----------------------------------------------------------------------
    # Adapter 17: Cline / Roo Code / Kilo Code (VS Code Family + Cline CLI)
    # -----------------------------------------------------------------------
    def collect_vscode_extensions(self, home: Path) -> None:
        editor_bases = []
        for editor in ("Code", "Code - Insiders", "Cursor", "Windsurf", "Trae"):
            editor_bases.extend([
                home / "AppData" / "Roaming" / editor / "User" / "globalStorage",
                home / "Library" / "Application Support" / editor / "User" / "globalStorage",
                home / ".config" / editor / "User" / "globalStorage",
            ])
        ext_map = [
            ("saoudrizwan.claude-dev", "cline", "Cline"),
            ("rooveterinaryinc.roo-cline", "roo_code", "Roo Code"),
            ("kilocode.kilo-code", "kilo_code", "Kilo Code"),
        ]
        seen_tasks: Set[str] = set()
        for base in editor_bases:
            if not base.exists():
                continue
            for ext_id, agent_id, display in ext_map:
                if not self.allow_agent(agent_id):
                    continue
                tdir = base / ext_id / "tasks"
                if not tdir.exists():
                    continue
                for hist_file in glob.glob(str(tdir / "*" / "api_conversation_history.json")):
                    p = Path(hist_file)
                    rkey = str(p.resolve())
                    if rkey in seen_tasks:
                        continue
                    seen_tasks.add(rkey)
                    task_id = p.parent.name
                    ts = parse_timestamp(task_id) if task_id.isdigit() else None
                    if ts is None:
                        try:
                            ts = dt.datetime.fromtimestamp(p.stat().st_mtime)
                        except Exception:
                            ts = None
                    try:
                        arr = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
                    except Exception:
                        continue
                    if isinstance(arr, list) and arr:
                        lines = [json.dumps(x, ensure_ascii=False) for x in arr if isinstance(x, dict)]
                        self._ingest_generic_jsonl(agent_id, display, task_id, lines, fallback_ts=ts)

        cline_cli = home / ".cline" / "data" / "tasks"
        if cline_cli.exists() and self.allow_agent("cline"):
            self._collect_jsonl_glob("cline", "Cline", [str(cline_cli / "*" / "api_conversation_history.json")])

    # -----------------------------------------------------------------------
    # Adapter 18: Windsurf & Trae (Strictly Read-Only Chat History)
    # -----------------------------------------------------------------------
    def collect_windsurf_trae(self, home: Path) -> None:
        if self.allow_agent("windsurf"):
            ws_cascade = home / ".codeium" / "windsurf" / "cascade"
            if ws_cascade.exists():
                self._collect_jsonl_glob("windsurf", "Windsurf", [
                    str(ws_cascade / "**" / "*.jsonl"),
                    str(ws_cascade / "**" / "*.json"),
                ])
                if "windsurf" not in self.agents:
                    for pb in glob.glob(str(ws_cascade / "*.pb")):
                        try:
                            ts = dt.datetime.fromtimestamp(Path(pb).stat().st_mtime)
                        except Exception:
                            continue
                        if self.in_year(ts):
                            ag = self._ensure_agent("windsurf", "Windsurf")
                            ag["sessions"] += 1
                            ag["interactive_sessions"] += 1
                            self.record_activity_ts("windsurf", "Windsurf", ts, kind="session", context_title="Windsurf Cascade 会话")

        if self.allow_agent("trae"):
            trae_bases = [
                home / "AppData" / "Roaming" / "Trae" / "User" / "workspaceStorage",
                home / "Library" / "Application Support" / "Trae" / "User" / "workspaceStorage",
                home / ".config" / "Trae" / "User" / "workspaceStorage",
            ]
            for tb in trae_bases:
                if not tb.exists():
                    continue
                for dbp in glob.glob(str(tb / "*" / "state.vscdb")):
                    try:
                        conn = open_sqlite_ro(dbp)
                        for k, v in conn.execute(
                            "SELECT key, value FROM ItemTable WHERE (key LIKE '%chat%session%' OR key LIKE '%icube%chat%' OR key LIKE '%trae%chat%') AND key NOT LIKE '%token%' AND key NOT LIKE '%auth%' LIMIT 50"
                        ):
                            if not v or not isinstance(v, str) or not v.lstrip().startswith(("{", "[")):
                                continue
                            try:
                                obj = json.loads(v)
                            except Exception:
                                continue
                            convs = obj if isinstance(obj, list) else [obj]
                            for idx, c in enumerate(convs):
                                if not isinstance(c, dict):
                                    continue
                                msgs = c.get("messages") or c.get("requests") or c.get("turns") or []
                                if isinstance(msgs, list) and msgs:
                                    ts = parse_timestamp(c.get("createdAt") or c.get("creationDate") or c.get("timestamp"))
                                    if ts is None:
                                        ts = dt.datetime.fromtimestamp(Path(dbp).stat().st_mtime)
                                    lines = [json.dumps(m, ensure_ascii=False) for m in msgs if isinstance(m, dict)]
                                    self._ingest_generic_jsonl("trae", "Trae", f"trae_{idx}", lines, fallback_ts=ts, default_title=str(c.get("title") or ""))
                        conn.close()
                    except Exception:
                        pass

    # -----------------------------------------------------------------------
    # Adapter 19: Aider (.aider.chat.history.md)
    # -----------------------------------------------------------------------
    def collect_aider(self, home: Path, extra_paths: Optional[List[str]] = None) -> None:
        if not self.allow_agent("aider"):
            return
        cands = [home / ".aider.chat.history.md"]
        for ep in (extra_paths or []):
            cands.append(Path(ep).expanduser())
        agent_id, display = "aider", "Aider"
        sess_re = re.compile(r"^#\s+aider chat started at\s+(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})", re.I)
        for p in cands:
            if not p.exists() or not p.is_file():
                continue
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            cur_ts: Optional[dt.datetime] = None
            cur_title = ""
            for line in text.splitlines():
                m = sess_re.match(line.strip())
                if m:
                    cur_ts = parse_timestamp(m.group(1))
                    cur_title = ""
                    if self.in_year(cur_ts):
                        ag = self._ensure_agent(agent_id, display)
                        ag["sessions"] += 1
                        ag["interactive_sessions"] += 1
                        self.record_activity_ts(agent_id, display, cur_ts, kind="session", context_title="Aider 对话")
                    continue
                if line.startswith("#### ") and self.in_year(cur_ts):
                    prompt = line[5:].strip()
                    if prompt and not prompt.startswith("/"):
                        ag = self._ensure_agent(agent_id, display)
                        ag["user_messages"] += 1
                        ag["assistant_turns"] += 1
                        if not cur_title:
                            cur_title = scrub_text(prompt, 70)
                        self.record_activity_ts(agent_id, display, cur_ts, kind="user_msg", context_title=cur_title)
                        self.analyze_user_prompt(agent_id, display, cur_ts, prompt)
                        self.record_tokens(agent_id, display, "aider", non_cached_in=max(20, int(len(prompt) / 0.7)), out=max(80, int(len(prompt) * 2.5)), exact_cost_usd=0.0, count_call=False)

    # -----------------------------------------------------------------------
    # Universal Web / App Chat Export Importer (Doubao / Kimi / Qwen / DeepSeek / ChatGPT / Claude)
    # -----------------------------------------------------------------------
    @staticmethod
    def _detect_web_platform(hint: str, override: str = "") -> Tuple[str, str]:
        probe = (override or hint or "").lower()
        for kws, aid, disp in WEB_PLATFORM_HINTS:
            if any(k in probe for k in kws):
                return aid, disp
        if override:
            slug = re.sub(r"[^a-z0-9_]+", "_", override.strip().lower()).strip("_") or "ai_chat"
            return slug, override.strip()
        return "ai_chat", "AI 搭子"

    def _ingest_chat_turn_list(
        self,
        agent_id: str,
        display: str,
        sess_id: str,
        title: str,
        turns: List[Tuple[str, str, Optional[dt.datetime], str]],
        fallback_ts: Optional[dt.datetime],
    ) -> None:
        if not self.allow_agent(agent_id) or not turns:
            return
        sess_first_ts: Optional[dt.datetime] = None
        sess_title = scrub_text(title, 70) if title else ""
        u_cnt = 0
        a_cnt = 0
        est_in_chars = 0
        est_out_chars = 0
        last_model = "unknown"

        for role, text, ts, model in turns:
            t_use = ts or fallback_ts
            if not self.in_year(t_use):
                continue
            if sess_first_ts is None or t_use < sess_first_ts:
                sess_first_ts = t_use
            mn = normalize_model_name(model)
            if mn != "unknown":
                last_model = mn
            if role == "user":
                ag = self._ensure_agent(agent_id, display)
                ag["user_messages"] += 1
                u_cnt += 1
                est_in_chars += len(text)
                if not sess_title and is_meaningful_user_prompt(text):
                    sess_title = scrub_text(text, 70)
                self.record_activity_ts(agent_id, display, t_use, kind="user_msg", context_title=sess_title)
                self.analyze_user_prompt(agent_id, display, t_use, text)
            elif role == "assistant":
                ag = self._ensure_agent(agent_id, display)
                ag["assistant_turns"] += 1
                a_cnt += 1
                est_out_chars += len(text)
                self.record_activity_ts(agent_id, display, t_use, kind="turn", context_title=sess_title)

        if sess_first_ts is not None and (u_cnt > 0 or a_cnt > 0):
            ag = self._ensure_agent(agent_id, display)
            ag["sessions"] += 1
            ag["interactive_sessions"] += 1
            self.record_activity_ts(agent_id, display, sess_first_ts, kind="session", context_title=sess_title)
            self.add_session_record(agent_id, display, sess_id, sess_first_ts, sess_title, turns=max(a_cnt, u_cnt), tool_calls=0)
            in_tok = max(1, int(est_in_chars / 0.7)) if est_in_chars else 0
            out_tok = max(1, int(est_out_chars / 0.7)) if est_out_chars else 0
            if in_tok + out_tok > 0:
                model_label = last_model if last_model != "unknown" else display
                self.record_tokens(agent_id, display, model_label, non_cached_in=in_tok, out=out_tok, exact_cost_usd=0.0, count_call=True)

    def _import_json_export_obj(self, data: Any, source_name: str, fallback_ts: Optional[dt.datetime], platform_override: str = "") -> None:
        if isinstance(data, dict):
            for wrap_k in ("conversations", "chats", "sessions", "data", "items", "records"):
                if isinstance(data.get(wrap_k), list) and data[wrap_k] and isinstance(data[wrap_k][0], dict):
                    first_el = data[wrap_k][0]
                    if any(k in first_el for k in ("mapping", "chat_messages", "messages", "history", "turns", "title")):
                        data = data[wrap_k]
                        break
        convs = data if isinstance(data, list) else ([data] if isinstance(data, dict) else [])

        probe_hint = source_name
        if convs and isinstance(convs[0], dict):
            c0 = convs[0]
            if "mapping" in c0 and any(k in c0 for k in ("current_node", "gizmo_id", "conversation_id")):
                probe_hint = f"{source_name} chatgpt"
            elif "chat_messages" in c0 and "uuid" in c0:
                probe_hint = f"{source_name} claude"
            elif "mapping" in c0 and "inserted_at" in c0:
                probe_hint = f"{source_name} deepseek"
            elif c0.get("platform") or c0.get("source") or c0.get("app"):
                probe_hint = f"{source_name} {c0.get('platform') or c0.get('source') or c0.get('app')}"

        default_aid, default_disp = self._detect_web_platform(probe_hint, platform_override)

        for idx, conv in enumerate(convs):
            if not isinstance(conv, dict):
                continue
            conv_hint = f"{probe_hint} {conv.get('platform') or ''} {conv.get('source') or ''} {conv.get('model') or ''}"
            aid, disp = self._detect_web_platform(conv_hint, platform_override) if not platform_override else (default_aid, default_disp)
            title = str(conv.get("title") or conv.get("name") or conv.get("topic") or "")
            sid = str(conv.get("id") or conv.get("uuid") or conv.get("conversation_id") or f"{Path(source_name).stem}_{idx}")
            conv_ts = (
                parse_timestamp(conv.get("create_time") or conv.get("created_at") or conv.get("createdAt") or conv.get("inserted_at") or conv.get("update_time") or conv.get("updated_at") or conv.get("date"))
                or fallback_ts
            )
            turns: List[Tuple[str, str, Optional[dt.datetime], str]] = []

            if isinstance(conv.get("mapping"), dict):
                for node in conv["mapping"].values():
                    if not isinstance(node, dict):
                        continue
                    msg = node.get("message")
                    if not isinstance(msg, dict):
                        continue
                    author = msg.get("author") if isinstance(msg.get("author"), dict) else {}
                    role_raw = str(author.get("role") or msg.get("role") or "").lower()
                    role = "user" if role_raw in ("user", "human") else ("assistant" if role_raw in ("assistant", "model", "ai") else "")
                    if not role:
                        continue
                    ts = parse_timestamp(msg.get("create_time") or msg.get("inserted_at") or msg.get("created_at")) or conv_ts
                    content_obj = msg.get("content")
                    if isinstance(content_obj, dict) and isinstance(content_obj.get("parts"), list):
                        txt = "\n".join(str(x) for x in content_obj["parts"] if isinstance(x, str))
                    elif isinstance(msg.get("fragments"), list):
                        txt = "\n".join(str(f.get("content", "")) for f in msg["fragments"] if isinstance(f, dict) and f.get("type") != "THINK")
                    else:
                        txt = self._extract_text_from_content(content_obj)
                    meta = msg.get("metadata") if isinstance(msg.get("metadata"), dict) else {}
                    model = str(meta.get("model_slug") or msg.get("model") or conv.get("default_model_slug") or "unknown")
                    if txt.strip():
                        turns.append((role, txt.strip(), ts, model))
            else:
                arr = conv.get("chat_messages") or conv.get("messages") or conv.get("history") or conv.get("turns") or conv.get("items")
                if isinstance(arr, list):
                    for m in arr:
                        if not isinstance(m, dict):
                            continue
                        role_raw = str(m.get("role") or m.get("sender") or m.get("author") or m.get("type") or "").strip().lower()
                        if role_raw in ("user", "human", "me", "question", "我", "用户", "提问"):
                            role = "user"
                        elif role_raw in ("assistant", "ai", "bot", "model", "answer", "doubao", "kimi", "qwen", "deepseek", "claude", "chatgpt", "豆包", "千问", "通义千问", "回复"):
                            role = "assistant"
                        else:
                            continue
                        ts = parse_timestamp(m.get("created_at") or m.get("create_time") or m.get("timestamp") or m.get("time") or m.get("createdAt")) or conv_ts
                        raw_c = m.get("text") if m.get("text") is not None else (m.get("content") if m.get("content") is not None else m.get("message"))
                        txt = self._extract_text_from_content(raw_c).strip()
                        model = str(m.get("model") or conv.get("model") or "unknown")
                        if txt:
                            turns.append((role, txt, ts, model))

            self._ingest_chat_turn_list(aid, disp, sid, title, turns, fallback_ts=conv_ts)

    def _import_markdown_or_text_export(self, text: str, source_name: str, fallback_ts: Optional[dt.datetime], platform_override: str = "") -> None:
        aid, disp = self._detect_web_platform(f"{source_name} {text[:300]}", platform_override)
        date_m = re.search(r"(20\d{2}[-/]\d{1,2}[-/]\d{1,2}(?:[ T]\d{1,2}:\d{2}(?::\d{2})?)?)", text[:500]) or re.search(
            r"(20\d{2}[-_]\d{2}[-_]\d{2})", source_name
        )
        base_ts = fallback_ts
        if date_m:
            norm = date_m.group(1).replace("/", "-").replace("_", "-")
            parsed = parse_timestamp(norm)
            if parsed:
                base_ts = parsed

        title = Path(source_name).stem
        title_m = re.search(r"^#\s+(.+)$", text[:400], re.M)
        if title_m:
            title = title_m.group(1).strip()

        user_hdr = re.compile(
            r"^(?:#{1,4}\s*|\*\*|>\s*)?(?:User|Human|Me|Prompt|Question|我|用户|提问)(?:\*\*|\s*[:：]|(?:\s*\(.*?\))?\s*[:：]?)\s*(.*)$",
            re.I,
        )
        asst_hdr = re.compile(
            r"^(?:#{1,4}\s*|\*\*|>\s*)?(?:Assistant|AI|Model|Bot|Answer|Doubao|Kimi|Qwen|DeepSeek|ChatGPT|Claude|豆包|通义千问|千问|元宝|回答|回复)(?:\*\*|\s*[:：]|(?:\s*\(.*?\))?\s*[:：]?)\s*(.*)$",
            re.I,
        )
        inline_ts_re = re.compile(r"(20\d{2}[-/]\d{1,2}[-/]\d{1,2}\s+\d{1,2}:\d{2}(?::\d{2})?)")

        turns: List[Tuple[str, str, Optional[dt.datetime], str]] = []
        cur_role = ""
        cur_buf: List[str] = []
        cur_ts = base_ts

        def flush() -> None:
            if cur_role and cur_buf:
                body = "\n".join(cur_buf).strip()
                if body:
                    turns.append((cur_role, body, cur_ts, disp))

        for line in text.splitlines():
            s = line.strip()
            um = user_hdr.match(s)
            am = asst_hdr.match(s) if not um else None
            if um and len(s) < 120:
                flush()
                cur_role = "user"
                cur_buf = [um.group(1).strip()] if um.group(1).strip() else []
                tm = inline_ts_re.search(s)
                if tm:
                    cur_ts = parse_timestamp(tm.group(1).replace("/", "-")) or cur_ts
            elif am and len(s) < 120:
                flush()
                cur_role = "assistant"
                cur_buf = [am.group(1).strip()] if am.group(1).strip() else []
                tm = inline_ts_re.search(s)
                if tm:
                    cur_ts = parse_timestamp(tm.group(1).replace("/", "-")) or cur_ts
            elif cur_role:
                cur_buf.append(line)
        flush()
        self._ingest_chat_turn_list(aid, disp, Path(source_name).stem, title, turns, fallback_ts=base_ts)

    def import_export_path(self, raw_path: str, platform_override: str = "") -> None:
        p = Path(raw_path).expanduser()
        if not p.exists():
            print(f"[WARN] Export path not found: {p}", file=sys.stderr)
            return
        files: List[Path] = []
        if p.is_dir():
            for ext in ("*.json", "*.jsonl", "*.zip", "*.md", "*.txt"):
                files.extend(p.rglob(ext))
        else:
            files.append(p)

        for fp in files:
            try:
                mtime = dt.datetime.fromtimestamp(fp.stat().st_mtime)
            except Exception:
                mtime = None
            suf = fp.suffix.lower()
            if suf == ".zip":
                try:
                    with zipfile.ZipFile(fp, "r") as zf:
                        for info in zf.infolist():
                            if info.is_dir():
                                continue
                            inner_suf = Path(info.filename).suffix.lower()
                            if inner_suf not in (".json", ".jsonl", ".md", ".txt"):
                                continue
                            raw_txt = zf.read(info.filename).decode("utf-8", errors="ignore")
                            inner_name = f"{fp.stem}/{info.filename}"
                            if inner_suf == ".json":
                                try:
                                    self._import_json_export_obj(json.loads(raw_txt), inner_name, mtime, platform_override)
                                except Exception:
                                    pass
                            elif inner_suf == ".jsonl":
                                aid, disp = self._detect_web_platform(inner_name, platform_override)
                                self._ingest_generic_jsonl(aid, disp, Path(info.filename).stem, raw_txt.splitlines(), fallback_ts=mtime)
                            else:
                                self._import_markdown_or_text_export(raw_txt, inner_name, mtime, platform_override)
                except Exception:
                    continue
            elif suf == ".json":
                try:
                    obj = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
                    self._import_json_export_obj(obj, str(fp.name), mtime, platform_override)
                except Exception:
                    continue
            elif suf == ".jsonl":
                aid, disp = self._detect_web_platform(str(fp.name), platform_override)
                self._ingest_generic_jsonl(aid, disp, fp.stem, fp.read_text(encoding="utf-8", errors="ignore").splitlines(), fallback_ts=mtime)
            elif suf in (".md", ".txt"):
                try:
                    self._import_markdown_or_text_export(fp.read_text(encoding="utf-8", errors="ignore"), str(fp.name), mtime, platform_override)
                except Exception:
                    continue

    # -----------------------------------------------------------------------
    # Serialization (Bundle Export & Multi-Device Merge)
    # -----------------------------------------------------------------------
    def to_raw_bundle(self) -> Dict[str, Any]:
        agents_clean = {}
        for aid, ad in self.agents.items():
            copy = {k: v for k, v in ad.items() if not k.startswith("_")}
            copy["active_days"] = sorted(ad["_active_day_set"])
            agents_clean[aid] = copy

        sampled_prompts = _balanced_sample(self.prompt_samples, key_fn=lambda x: (x["agent"], x["month"]), max_total=320)
        sampled_sessions = _balanced_sample(
            [s for s in self.session_records if s.get("title") and not s.get("is_bg")],
            key_fn=lambda x: (x["agent"], x["month"]),
            max_total=160,
        )
        top_sessions = sorted(self.session_records, key=lambda x: (x.get("tool_calls", 0), x.get("turns", 0)), reverse=True)[:15]
        top_late = sorted(self.late_night_candidates, key=lambda x: x["night_score"], reverse=True)[:25]

        ts_out = {
            "analyzed_prompts": self.text_stats["analyzed_prompts"],
            "total_user_chars": self.text_stats["total_user_chars"],
            "longest_prompt_chars": self.text_stats["longest_prompt_chars"],
            "temperament": dict(self.text_stats["temperament"]),
            "word_counts": dict(self._word_counter.most_common(120)),
            "bigram_counts": dict(self._bigram_counter.most_common(80)),
            "short_phrases": dict(self._phrase_counter.most_common(40)),
            "first_encounter": self.text_stats["first_encounter"],
        }

        return {
            "schema_version": "2.0",
            "year": self.year,
            "generated_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "devices": self.devices,
            "agents": agents_clean,
            "daily": self.daily,
            "monthly": self.monthly,
            "hourly": self.hourly,
            "weekdays": self.weekdays,
            "tool_categories": dict(self.tool_categories),
            "tool_names": dict(self.tool_names.most_common(40)),
            "models": self.models,
            "text_stats": ts_out,
            "proxy_stats": self.proxy_stats,
            "automation_stats": self.automation_stats,
            "skills_count": self.skills_count,
            "late_night_candidates": top_late,
            "top_sessions": top_sessions,
            "sampled_sessions": sampled_sessions,
            "sampled_prompts": sampled_prompts,
        }

    def merge_bundle(self, bundle: Dict[str, Any]) -> None:
        for dev in bundle.get("devices", []):
            if dev not in self.devices:
                self.devices.append(dev)

        for aid, ad in bundle.get("agents", {}).items():
            if not self.allow_agent(aid):
                continue
            cur = self._ensure_agent(aid, ad.get("name", aid), default_devices=ad.get("devices", []))
            for dev in ad.get("devices", []):
                if dev not in cur["devices"]:
                    cur["devices"].append(dev)
            for k in (
                "sessions", "interactive_sessions", "background_sessions",
                "user_messages", "assistant_turns", "tool_calls",
                "input_tokens_non_cached", "cache_read_tokens", "cache_write_tokens",
                "output_tokens", "estimated_cost_usd", "credits_used",
            ):
                cur[k] += ad.get(k, 0)
            for d in ad.get("active_days", []):
                cur["_active_day_set"].add(d)
            if ad.get("first_date") and (cur["first_date"] is None or ad["first_date"] < cur["first_date"]):
                cur["first_date"] = ad["first_date"]
            if ad.get("last_date") and (cur["last_date"] is None or ad["last_date"] > cur["last_date"]):
                cur["last_date"] = ad["last_date"]

        for day_str, de in bundle.get("daily", {}).items():
            by_ag = {k: v for k, v in de.get("by_agent", {}).items() if self.allow_agent(k)}
            if not by_ag:
                continue
            cur = self.daily.setdefault(day_str, {"events": 0, "user_messages": 0, "tool_calls": 0, "by_agent": {}})
            cur["events"] += sum(by_ag.values())
            cur["user_messages"] += de.get("user_messages", 0)
            cur["tool_calls"] += de.get("tool_calls", 0)
            for aid, cnt in by_ag.items():
                cur["by_agent"][aid] = cur["by_agent"].get(aid, 0) + cnt

        for mon_str, me in bundle.get("monthly", {}).items():
            by_ag = {k: v for k, v in me.get("by_agent", {}).items() if self.allow_agent(k)}
            if not by_ag:
                continue
            cur = self.monthly.setdefault(mon_str, {"sessions": 0, "user_messages": 0, "tool_calls": 0, "events": 0, "by_agent": {}})
            for k in ("sessions", "user_messages", "tool_calls"):
                cur[k] += me.get(k, 0)
            cur["events"] += sum(by_ag.values())
            for aid, cnt in by_ag.items():
                cur["by_agent"][aid] = cur["by_agent"].get(aid, 0) + cnt

        for i in range(24):
            self.hourly[i] += bundle.get("hourly", [0] * 24)[i]
        for i in range(7):
            self.weekdays[i] += bundle.get("weekdays", [0] * 7)[i]

        for cat, cnt in bundle.get("tool_categories", {}).items():
            self.tool_categories[cat] += cnt
        for tn, cnt in bundle.get("tool_names", {}).items():
            self.tool_names[tn] += cnt

        for mn, mrec in bundle.get("models", {}).items():
            allowed_ags = [a for a in mrec.get("agents", []) if self.allow_agent(a)]
            if not allowed_ags and self.only_agent:
                continue
            cur = self.models.setdefault(mn, {"model": mn, "calls": 0, "total_tokens": 0, "output_tokens": 0, "agents": []})
            cur["calls"] += mrec.get("calls", 0)
            cur["total_tokens"] += mrec.get("total_tokens", 0)
            cur["output_tokens"] += mrec.get("output_tokens", 0)
            for aid in allowed_ags:
                if aid not in cur["agents"]:
                    cur["agents"].append(aid)

        bts = bundle.get("text_stats", {})
        if bts:
            self.text_stats["analyzed_prompts"] += bts.get("analyzed_prompts", 0)
            self.text_stats["total_user_chars"] += bts.get("total_user_chars", 0)
            self.text_stats["longest_prompt_chars"] = max(
                self.text_stats["longest_prompt_chars"], bts.get("longest_prompt_chars", 0)
            )
            for k, v in bts.get("temperament", {}).items():
                self.text_stats["temperament"][k] = self.text_stats["temperament"].get(k, 0) + v
            for w, c in bts.get("word_counts", {}).items():
                self._word_counter[w] += c
            for w, c in bts.get("bigram_counts", {}).items():
                self._bigram_counter[w] += c
            for p, c in bts.get("short_phrases", {}).items():
                self._phrase_counter[p] += c
            bfe = bts.get("first_encounter")
            if bfe and (not self.only_agent or bfe.get("agent") == self.only_agent):
                cur_fe = self.text_stats["first_encounter"]
                if cur_fe is None or bfe["datetime"] < cur_fe["datetime"]:
                    self.text_stats["first_encounter"] = bfe

        ps = bundle.get("proxy_stats", {})
        for k in ("requests", "error_count", "latency_sum_ms", "latency_count", "total_cost_usd", "cache_saved_usd", "input_tokens", "output_tokens", "cache_read_tokens"):
            self.proxy_stats[k] += ps.get(k, 0)
        for sc, cnt in ps.get("status_codes", {}).items():
            self.proxy_stats["status_codes"][sc] = self.proxy_stats["status_codes"].get(sc, 0) + cnt

        aus = bundle.get("automation_stats", {})
        self.automation_stats["defined_automations"] += aus.get("defined_automations", 0)
        self.automation_stats["automation_runs"] += aus.get("automation_runs", 0)
        self.automation_stats["automation_names"].extend(aus.get("automation_names", []))

        self.skills_count += bundle.get("skills_count", 0)
        self.late_night_candidates.extend(c for c in bundle.get("late_night_candidates", []) if self.allow_agent(c.get("agent", "")))
        self.session_records.extend(s for s in bundle.get("top_sessions", []) if self.allow_agent(s.get("agent", "")))
        self.session_records.extend(s for s in bundle.get("sampled_sessions", []) if self.allow_agent(s.get("agent", "")))
        self.prompt_samples.extend(p for p in bundle.get("sampled_prompts", []) if self.allow_agent(p.get("agent", "")))


def _balanced_sample(items: List[Dict[str, Any]], key_fn, max_total: int) -> List[Dict[str, Any]]:
    if len(items) <= max_total:
        return items
    buckets: Dict[Any, List[Dict[str, Any]]] = collections.defaultdict(list)
    for it in items:
        buckets[key_fn(it)].append(it)
    out: List[Dict[str, Any]] = []
    per_bucket = max(2, max_total // max(1, len(buckets)))
    for b_items in buckets.values():
        if len(b_items) <= per_bucket:
            out.extend(b_items)
        else:
            step = len(b_items) / per_bucket
            out.extend(b_items[int(i * step)] for i in range(per_bucket))
    return out[:max_total]


def compute_longest_streak(days_sorted: List[str]) -> Tuple[int, Optional[str], Optional[str]]:
    if not days_sorted:
        return 0, None, None
    dates = [dt.date.fromisoformat(d) for d in days_sorted]
    best_len = cur_len = 1
    best_start = cur_start = dates[0]
    best_end = dates[0]
    for i in range(1, len(dates)):
        if (dates[i] - dates[i - 1]).days == 1:
            cur_len += 1
        else:
            cur_len = 1
            cur_start = dates[i]
        if cur_len > best_len:
            best_len = cur_len
            best_start = cur_start
            best_end = dates[i]
    return best_len, best_start.isoformat(), best_end.isoformat()


def build_final_summary(collector: AgentCollector) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    raw = collector.to_raw_bundle()
    agents_list = sorted(
        raw["agents"].values(),
        key=lambda a: (a["tool_calls"] + a["user_messages"] * 3 + a["sessions"] * 5),
        reverse=True,
    )

    total_sessions = sum(a["sessions"] for a in agents_list)
    total_interactive = sum(a["interactive_sessions"] for a in agents_list)
    total_bg = sum(a["background_sessions"] for a in agents_list)
    total_user_msgs = sum(a["user_messages"] for a in agents_list)
    total_turns = sum(a["assistant_turns"] for a in agents_list)
    total_tools = sum(a["tool_calls"] for a in agents_list)
    total_in_nc = sum(a["input_tokens_non_cached"] for a in agents_list)
    total_cr = sum(a["cache_read_tokens"] for a in agents_list)
    total_cw = sum(a["cache_write_tokens"] for a in agents_list)
    total_out = sum(a["output_tokens"] for a in agents_list)
    total_tokens = total_in_nc + total_cr + total_cw + total_out
    total_cost_usd = round(sum(a["estimated_cost_usd"] for a in agents_list), 2)
    total_credits = round(sum(a.get("credits_used", 0.0) for a in agents_list), 2)

    all_input = total_in_nc + total_cr + total_cw
    cache_hit_rate = round((total_cr / all_input) * 100, 1) if all_input > 0 else 0.0
    assist_per_msg = round(total_tools / total_user_msgs, 1) if total_user_msgs > 0 else 0.0
    book_meta = compute_book_metaphor(total_tokens)

    days_sorted = sorted(raw["daily"].keys())
    months_sorted = sorted(raw["monthly"].keys())
    streak_len, streak_start, streak_end = compute_longest_streak(days_sorted)

    busiest_day = None
    if raw["daily"]:
        bd_key, bd_val = max(raw["daily"].items(), key=lambda kv: kv[1]["events"])
        busiest_day = {"date": bd_key, **bd_val}

    busiest_month = None
    if raw["monthly"]:
        bm_key, bm_val = max(raw["monthly"].items(), key=lambda kv: kv[1]["events"])
        busiest_month = {"month": bm_key, **bm_val}

    late_candidates = sorted(raw["late_night_candidates"], key=lambda x: x["night_score"], reverse=True)
    latest_night = next((c for c in late_candidates if c["hour"] < 5 and c.get("title")), late_candidates[0] if late_candidates else None)

    late_night_events = sum(raw["hourly"][h] for h in (23, 0, 1, 2, 3, 4))
    total_hourly = sum(raw["hourly"])
    peak_hour = max(range(24), key=lambda h: raw["hourly"][h]) if total_hourly > 0 else 14

    top_models = sorted(
        raw["models"].values(),
        key=lambda m: (m["total_tokens"] if m["total_tokens"] > 0 else m["calls"] * 10000),
        reverse=True,
    )[:8]

    top_tool_cats = [{"category": k, "count": v} for k, v in collections.Counter(raw["tool_categories"]).most_common(6)]
    top_tools = [{"name": k, "count": v} for k, v in collections.Counter(raw["tool_names"]).most_common(10)]

    top_sessions = sorted(raw["top_sessions"], key=lambda x: (x.get("tool_calls", 0), x.get("turns", 0)), reverse=True)
    hardcore_session = next((s for s in top_sessions if not s.get("is_bg")), top_sessions[0] if top_sessions else None)

    # Full-corpus word cloud & temperament
    ts_raw = raw["text_stats"]
    word_cloud = [{"word": w, "count": c} for w, c in sorted(ts_raw["word_counts"].items(), key=lambda kv: -kv[1])[:36]]
    discovered_bigrams = [{"word": w, "count": c} for w, c in sorted(ts_raw["bigram_counts"].items(), key=lambda kv: -kv[1])[:24] if c >= 4]
    top_short_phrases = [{"phrase": p, "count": c} for p, c in sorted(ts_raw["short_phrases"].items(), key=lambda kv: -kv[1])[:16] if c >= 2]

    ps = raw["proxy_stats"]
    avg_lat = round(ps["latency_sum_ms"] / ps["latency_count"], 0) if ps["latency_count"] > 0 else 0

    active_agents_count = len(agents_list)
    active_months_count = len(months_sorted)
    # Keep only devices that actually contributed to active agents
    used_devices = []
    for a in agents_list:
        for d in a["devices"]:
            if d not in used_devices:
                used_devices.append(d)

    layout_hints = {
        "edition": "multi_agent" if active_agents_count >= 2 else "single_agent",
        "interaction_mode": "agent" if total_tools > 0 else "chat",
        "primary_agent_name": agents_list[0]["name"] if agents_list else "AI 搭子",
        "heatmap_mode": "full_year" if active_months_count >= 5 else "focused_season",
        "active_months": months_sorted,
        "has_proxy_stats": ps["requests"] > 0,
        "has_automations": raw["automation_stats"]["automation_runs"] > 0,
        "has_credits": total_credits > 0,
        "multi_device": len(used_devices) >= 2,
    }

    avg_turns_per_session = round((total_user_msgs + total_turns) / total_sessions, 1) if total_sessions > 0 else 0.0

    stats = {
        "schema_version": "2.2",
        "year": raw["year"],
        "generated_at": raw["generated_at"],
        "devices": used_devices,
        "layout_hints": layout_hints,
        "overview": {
            "agents_count": active_agents_count,
            "devices_count": len(used_devices),
            "active_days": len(days_sorted),
            "active_months": active_months_count,
            "first_date": days_sorted[0] if days_sorted else None,
            "last_date": days_sorted[-1] if days_sorted else None,
            "longest_streak_days": streak_len,
            "longest_streak_range": [streak_start, streak_end],
            "total_sessions": total_sessions,
            "interactive_sessions": total_interactive,
            "background_sessions": total_bg,
            "total_user_messages": total_user_msgs,
            "total_assistant_turns": total_turns,
            "total_messages": total_user_msgs + total_turns,
            "avg_turns_per_session": avg_turns_per_session,
            "total_tool_calls": total_tools,
            "assist_per_msg": assist_per_msg,
            "total_tokens": total_tokens,
            "input_tokens_non_cached": total_in_nc,
            "cache_read_tokens": total_cr,
            "cache_write_tokens": total_cw,
            "output_tokens": total_out,
            "cache_hit_rate_pct": cache_hit_rate,
            "books_equiv": book_meta["count"],
            "book_title": book_meta["book_name"],
            "est_reading_chars": book_meta["est_chars"],
            "estimated_cost_usd": total_cost_usd,
            "estimated_cost_cny": round(total_cost_usd * 7.2, 0),
            "luckin_cups_equiv": max(1, int(round((total_cost_usd * 7.2) / 15.0))),
            "workbuddy_credits": total_credits,
            "installed_skills_count": raw["skills_count"],
        },
        "agents": [
            {
                "id": a["id"],
                "name": a["name"],
                "devices": a["devices"],
                "sessions": a["sessions"],
                "interactive_sessions": a["interactive_sessions"],
                "background_sessions": a["background_sessions"],
                "user_messages": a["user_messages"],
                "assistant_turns": a["assistant_turns"],
                "tool_calls": a["tool_calls"],
                "assist_per_msg": round(a["tool_calls"] / a["user_messages"], 1) if a["user_messages"] > 0 else 0.0,
                "total_tokens": a["input_tokens_non_cached"] + a["cache_read_tokens"] + a["cache_write_tokens"] + a["output_tokens"],
                "cache_read_tokens": a["cache_read_tokens"],
                "output_tokens": a["output_tokens"],
                "estimated_cost_usd": round(a["estimated_cost_usd"], 2),
                "credits_used": round(a.get("credits_used", 0.0), 2),
                "active_days_count": len(a["active_days"]),
                "first_date": a["first_date"],
                "last_date": a["last_date"],
            }
            for a in agents_list
        ],
        "monthly": {m: raw["monthly"][m] for m in months_sorted},
        "daily": {d: raw["daily"][d] for d in days_sorted},
        "time_patterns": {
            "hourly": raw["hourly"],
            "weekdays": raw["weekdays"],
            "peak_hour": peak_hour,
            "late_night_events": late_night_events,
            "late_night_pct": round((late_night_events / total_hourly) * 100, 1) if total_hourly > 0 else 0.0,
            "latest_night_moment": latest_night,
            "busiest_day": busiest_day,
            "busiest_month": busiest_month,
            "hardcore_session": hardcore_session,
        },
        "language": {
            "analyzed_prompts": ts_raw["analyzed_prompts"],
            "total_user_chars": ts_raw["total_user_chars"],
            "user_essays_equiv": max(1, round(ts_raw["total_user_chars"] / 1000)),
            "longest_prompt_chars": ts_raw["longest_prompt_chars"],
            "first_encounter": ts_raw["first_encounter"],
            "temperament": ts_raw["temperament"],
            "word_cloud": word_cloud,
            "discovered_bigrams": discovered_bigrams,
            "top_short_phrases": top_short_phrases,
        },
        "tools": {
            "by_category": top_tool_cats,
            "top_names": top_tools,
        },
        "models": top_models,
        "proxy_stats": {
            "requests": ps["requests"],
            "error_count": ps["error_count"],
            "status_codes": ps["status_codes"],
            "avg_latency_ms": avg_lat,
            "total_cost_usd": round(ps["total_cost_usd"], 2),
            "cache_saved_usd": round(ps["cache_saved_usd"], 2),
        },
        "automation_stats": {
            "defined_automations": raw["automation_stats"]["defined_automations"],
            "automation_runs": raw["automation_stats"]["automation_runs"],
            "automation_names": list(dict.fromkeys(raw["automation_stats"]["automation_names"]))[:12],
        },
    }

    samples = {
        "year": raw["year"],
        "edition": layout_hints["edition"],
        "devices": used_devices,
        "first_encounter": ts_raw["first_encounter"],
        "word_cloud_top36": word_cloud,
        "discovered_bigrams": discovered_bigrams,
        "top_short_phrases": top_short_phrases,
        "temperament": ts_raw["temperament"],
        "late_night_top15": late_candidates[:15],
        "hardcore_top10": top_sessions[:10],
        "sampled_sessions": raw["sampled_sessions"],
        "sampled_prompts": raw["sampled_prompts"],
    }
    return stats, samples


def main() -> None:
    parser = argparse.ArgumentParser(description="My AI Year v2.2 — universal local AI/Agent stats & web-export collector")
    parser.add_argument("--year", type=int, default=dt.datetime.now().year, help="Target year")
    parser.add_argument("--device-label", type=str, default="主力机", help="Label for this machine")
    parser.add_argument("--only-agent", type=str, default="", help="Optional: filter to a single agent/platform ID (e.g. workbuddy, claude_code, codex, doubao, kimi)")
    parser.add_argument("--import-export", type=str, action="append", default=[], help="Import exported web/app chat logs (.json, .jsonl, .zip, .md, .txt, or folder) from Doubao/Kimi/Qwen/DeepSeek/ChatGPT/Claude")
    parser.add_argument("--import-platform", type=str, default="", help="Optional platform override for --import-export (e.g. doubao, kimi, qwen, deepseek, chatgpt)")
    parser.add_argument("--aider-history", type=str, action="append", default=[], help="Optional extra .aider.chat.history.md path(s)")
    parser.add_argument("--export-bundle", type=str, default="", help="Export sanitized bundle JSON (use '-' for stdout)")
    parser.add_argument("--merge-bundle", type=str, action="append", default=[], help="Merge exported device bundles")
    parser.add_argument("--out-dir", type=str, default="./output", help="Output directory")
    parser.add_argument("--skip-local", action="store_true", help="Skip scanning local machine (useful for pure --import-export or --merge-bundle)")
    args = parser.parse_args()

    collector = AgentCollector(year=args.year, device_label=args.device_label, only_agent=args.only_agent)
    home = Path.home()

    if not args.skip_local:
        ccs_min, ccs_max, ccs_apps = collector.collect_cc_switch(home)
        collector.collect_antigravity(home)
        collector.collect_codex(home, ccs_min, ccs_max, ccs_apps)
        collector.collect_claude_code(home)
        collector.collect_workbuddy(home)
        collector.collect_gemini_cli(home)
        collector.collect_cursor(home)
        collector.collect_hermes(home)
        collector.collect_opencode(home)
        collector.collect_cli_agents_extended(home)
        collector.collect_vscode_extensions(home)
        collector.collect_windsurf_trae(home)
        collector.collect_aider(home, extra_paths=args.aider_history)
        collector.apply_cc_switch_fallback()

    for exp_path in args.import_export:
        collector.import_export_path(exp_path, platform_override=args.import_platform)

    for bpath in args.merge_bundle:
        with open(bpath, "r", encoding="utf-8") as fh:
            collector.merge_bundle(json.load(fh))

    if args.export_bundle:
        bundle = collector.to_raw_bundle()
        payload = json.dumps(bundle, ensure_ascii=False, indent=2)
        if args.export_bundle == "-":
            sys.stdout.write(payload)
        else:
            Path(args.export_bundle).parent.mkdir(parents=True, exist_ok=True)
            Path(args.export_bundle).write_text(payload, encoding="utf-8")
            print(f"[OK] Exported sanitized bundle -> {args.export_bundle}", file=sys.stderr)
        return

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stats, samples = build_final_summary(collector)

    stats_path = out_dir / "wrapped_stats.json"
    samples_path = out_dir / "semantic_samples.json"
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    samples_path.write_text(json.dumps(samples, ensure_ascii=False, indent=2), encoding="utf-8")

    ov = stats["overview"]
    lg = stats["language"]
    print(f"[OK] Collected {args.year} My AI Year [{stats['layout_hints']['edition']} / {stats['layout_hints']['interaction_mode']}] -> {stats_path}")
    print(f"     Platforms: {[a['name'] for a in stats['agents']]} | Active days: {ov['active_days']} | Messages: {ov['total_user_messages']} | Tool calls: {ov['total_tool_calls']}")
    print(f"     Prompts analyzed: {lg['analyzed_prompts']} ({lg['total_user_chars']:,} chars) | Top words: {[w['word'] for w in lg['word_cloud'][:10]]}")
    print(f"     Temperament: {lg['temperament']}")


if __name__ == "__main__":
    main()
