# 🕹️ Agent Studio

A live, retro-pixel dashboard that turns your **Claude Code** activity into a cozy little office you can watch while you work.

**Opus** presides as the CEO. Seven department leads — **dev, design, marketing, social, finance, ops, legal** — sit at their desks. As you code, the studio reacts in real time:

- 💤 **Sleeping** when idle
- 🧠 **Opus thinks** the moment you send a message (and delegates)
- ⌨️ **A lead wakes** for the *kind* of work happening — editing a `.css` wakes **Design**, running a build wakes **Dev**, browsing wakes **Social**, and so on
- 🏃 **Hand-offs**: when a real sub-agent is spawned, that lead walks over to Opus, gets briefed, and walks back
- 😤 **Slammed & red-faced** when the work piles up

> **Live demo:** _(self-playing showcase — hosted builds auto-run a demo since they can't see your machine)_

![Agent Studio](https://img.shields.io/badge/deps-0-brightgreen) ![Python stdlib only](https://img.shields.io/badge/python-stdlib%20only-blue) ![Vanilla JS](https://img.shields.io/badge/js-vanilla%20canvas-yellow)

---

## How it works

```
Claude Code ──(hooks)──▶ log_event.py ──▶ events.jsonl ──▶ server.py ──▶ index.html (canvas)
```

1. **Claude Code hooks** fire on every tool call (and on prompt-submit / stop for "thinking").
2. `log_event.py` classifies each action by department and appends one line to `events.jsonl`.
3. `server.py` (Python stdlib, ~70 lines) serves the page and exposes the log at `/events`.
4. `index.html` polls every 400 ms and animates the office on an HTML canvas.

If there's **no local server** (e.g. deployed to a static host), the page detects it and **auto-plays a demo** instead — same office, synthetic activity.

**Zero dependencies.** Python standard library + one vanilla-JS canvas file. No build step, no framework, no npm.

---

## Run it locally

```bash
python3 server.py          # opens http://localhost:4173 in your browser
```

Or double-click **`Agent Studio.command`** (macOS).

To see the whole crew light up on demand, double-click **`Demo - Watch Everyone Work.command`** (or `python3 demo.py`).

## Wire it to your Claude Code

Add these hooks to `~/.claude/settings.json`, pointing at your copy of `log_event.py`
(and `studio_up.sh` for auto-open). Replace `/PATH/TO` with wherever you cloned this:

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

Optionally, add to `~/.zshrc` so the studio opens on every new terminal:

```bash
if [[ -o interactive ]]; then
  ( bash "/PATH/TO/agent-studio/studio_up.sh" & ) >/dev/null 2>&1
fi
```

Now every Claude Code session, in any folder, drives the studio.

---

## Files

| File | Role |
|------|------|
| `index.html` | The pixel office (canvas rendering, moods, hand-offs) — live *and* demo modes |
| `server.py` | Tiny stdlib HTTP server: serves the page, exposes `/events` |
| `log_event.py` | Claude Code hook: classifies each action, appends to `events.jsonl` |
| `studio_up.sh` | Starts the server in the background if it isn't already up |
| `demo.py` | Scripts a staggered "everyone works" wave into the log |
| `*.command` | Double-click launchers (macOS) |

## License

MIT — see [LICENSE](LICENSE).
