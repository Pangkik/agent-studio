![Agent Studio: Watch your AI agents at work. Pixel office.](assets/cover.png)

Agent Studio is a zero-dependency pixel office canvas that visualizes live Claude Code tool calls and subagents as they run.

## The problem

Scrolling terminal logs make it hard to tell at a glance which task or subagent is active during a long coding session.

## What I designed

I drew a cozy wood-paneled office on an HTML canvas (`index.html`) where Opus sits at the boss desk and seven department leads (dev, design, marketing, social, finance, ops, legal) react to incoming events. Characters sleep when idle, show task speech bubbles when active, and walk to Opus when subagents spawn. An activity feed sits beside the office canvas.

## What I built

Everything runs with zero external dependencies and no build step. `log_event.py` reads Claude Code hooks and appends JSON lines to `events.jsonl`. `server.py` (Python stdlib, ~76 lines) serves `index.html` and exposes the latest 200 events at `/events`. When no local server responds, `index.html` switches to a self-playing demo. `demo.py` appends a staggered wave of sample events so you can test the whole crew on demand.

## One decision and why

I skipped npm, frameworks, and WebSockets in favor of Python's standard library HTTP server and 400 ms polling against a local JSONL file. Any terminal or hook can append a line to `events.jsonl` without keeping a persistent socket open.

[ASK RAIN: Did you intend for `agent-studio.vercel.app` to host this repo? Currently that URL serves a different page ("AI Framework Builder").]

## How to run it

```sh
python3 server.py          # serves http://localhost:4173
python3 demo.py            # optional: append sample activity while open
```

On macOS you can also double-click `Agent Studio.command` or `Demo - Watch Everyone Work.command`.

To wire Agent Studio to Claude Code, add these hooks to `~/.claude/settings.json` with your cloned path replacing `/PATH/TO`:

```jsonc
{
  "hooks": {
    "SessionStart":     [{ "hooks": [{ "type": "command", "command": "bash /PATH/TO/agent-studio/studio_up.sh" }] }],
    "PreToolUse":       [{ "matcher": "*", "hooks": [{ "type": "command", "command": "python3 /PATH/TO/agent-studio/log_event.py" }] }],
    "PostToolUse":      [{ "matcher": "*", "hooks": [{ "type": "command", "command": "python3 /PATH/TO/agent-studio/log_event.py" }] }],
    "SubagentStop":     [{ "matcher": "*", "hooks": [{ "type": "command", "command": "python3 /PATH/TO/agent-studio/log_event.py" }] }],
    "UserPromptSubmit": [{ "hooks": [{ "type": "command", "command": "python3 /PATH/TO/agent-studio/log_event.py" }] }],
    "Stop":             [{ "hooks": [{ "type": "command", "command": "python3 /PATH/TO/agent-studio/log_event.py" }] }]
  }
}
```
