#!/usr/bin/env python3
"""Claude Code hook -> Agent Arcade event log.

Wired to PreToolUse / PostToolUse / SubagentStop. Reads the hook JSON on
stdin, distills it to one small event, and appends a line to events.jsonl.
Must never block or crash a tool call: it swallows every error and exits 0.
"""
import json
import os
import sys
import time

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "events.jsonl")
MAX_LINES = 400  # keep the log small; the dashboard only shows recent activity


def short(text, n=80):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1] + "…"


def describe(tool, ti):
    """Human 'what is being worked on' string for a tool call."""
    if not isinstance(ti, dict):
        return ""
    if tool in ("Edit", "Write", "Read", "NotebookEdit"):
        return os.path.basename(ti.get("file_path", "")) or ti.get("notebook_path", "")
    if tool == "Bash":
        return short(ti.get("command", ""))
    if tool in ("Agent", "Task"):
        who = ti.get("subagent_type", "agent")
        return short(f"{who}: {ti.get('description', '')}", 90)
    if tool in ("Grep", "Glob"):
        return short(ti.get("pattern", ti.get("query", "")))
    if tool in ("WebFetch", "WebSearch"):
        return short(ti.get("url", ti.get("query", "")))
    if tool == "Skill":
        return short(ti.get("skill", ""))
    # fall back to first useful-looking value
    for k in ("path", "url", "query", "description", "prompt"):
        if ti.get(k):
            return short(ti[k])
    return ""


def classify(tool, ti):
    """Which department/lead handles this kind of work? Returns a lead key or ''.
    Used to wake the matching lead when the main session works directly."""
    path = cmd = url = ""
    if isinstance(ti, dict):
        path = (ti.get("file_path") or ti.get("notebook_path") or ti.get("path") or "").lower()
        cmd = (ti.get("command") or "").lower()
        url = (ti.get("url") or "").lower()
    name = os.path.basename(path)
    ext = os.path.splitext(path)[1]

    # legal — terms, licenses, contracts
    if any(k in name for k in ("license", "terms", "privacy", "contract", "tos", "eula")):
        return "legal-lead"
    # design — styling, markup, assets, components
    if ext in (".css", ".scss", ".sass", ".less", ".html", ".svg", ".vue", ".svelte") or \
       any(k in path for k in ("style", "design", "/ui", "component", "theme", "figma", "assets")):
        return "design-lead"
    # marketing — docs, copy, landing, SEO
    if ext in (".md", ".mdx", ".txt") or any(k in name for k in ("readme", "landing", "copy", "blog", "seo")):
        return "marketing-lead"
    # ops / small-biz — config, infra, money
    if name in ("package.json", "dockerfile", "makefile") or \
       ext in (".yml", ".yaml", ".toml", ".ini", ".env", ".lock") or \
       any(k in path for k in ("deploy", "infra", "docker", "/ci", "config", "invoice", "billing", "pricing")):
        return "smallbiz-lead"
    # social / research — web browsing & search
    if tool in ("WebSearch", "WebFetch") or "browser" in tool.lower() or url:
        return "social-lead"
    # dev — code, build, test, vcs (the default for hands-on work)
    if ext in (".ts", ".tsx", ".js", ".jsx", ".py", ".go", ".rs", ".java", ".rb",
               ".php", ".c", ".cpp", ".sql", ".sh", ".json"):
        return "dev-lead"
    if tool in ("Bash", "Grep", "Glob", "Edit", "Write", "Read", "MultiEdit", "NotebookEdit"):
        return "dev-lead"
    return ""


def main():
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        data = {}

    hook = data.get("hook_event_name", "")
    raw_tool = data.get("tool_name", "")
    ti = data.get("tool_input", {})

    # Friendly display name: strip the mcp__server__ prefix down to the action.
    tool = raw_tool
    if tool.startswith("mcp__"):
        tool = tool.split("__")[-1]

    if hook == "UserPromptSubmit":
        event, agent, detail = "think_start", "", ""   # Opus starts reasoning
    elif hook == "Stop":
        event, agent, detail = "think_end", "", ""      # Opus finished the reply
    elif hook == "SubagentStop":
        event, agent, detail = "subagent_stop", "", ""
    elif hook == "PostToolUse":
        event, agent, detail = "tool_end", "", ""
        detail = describe(raw_tool, ti)
    else:  # PreToolUse (default)
        event = "tool_start"
        detail = describe(raw_tool, ti)
        agent = ""
        if raw_tool in ("Agent", "Task") and isinstance(ti, dict):
            agent = ti.get("subagent_type", "agent")

    # For direct (non-delegated) work, tag which lead's department it belongs to
    # so the studio can wake that lead alongside Opus.
    dept = ""
    if event == "tool_start" and not agent:
        dept = classify(raw_tool, ti)

    entry = {
        "ts": round(time.time(), 3),
        "event": event,
        "tool": tool,
        "agent": agent,
        "detail": detail,
        "dept": dept,
    }

    try:
        with open(LOG, "a") as f:
            f.write(json.dumps(entry) + "\n")
        # trim if it grew too big
        with open(LOG) as f:
            lines = f.readlines()
        if len(lines) > MAX_LINES:
            with open(LOG, "w") as f:
                f.writelines(lines[-MAX_LINES:])
    except Exception:
        pass

    sys.exit(0)


if __name__ == "__main__":
    main()
