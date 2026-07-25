#!/usr/bin/env python3
"""A scripted 'everyone works' demo for Agent Studio.

Appends real events to events.jsonl over ~40s so the studio plays out a
staggered wave: leads pick up jobs a couple seconds apart (several busy at
once, but not all starting together), heat up, then wind down to sleep.

Run it while the studio is open:  python3 demo.py
"""
import json
import os
import random
import time

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "events.jsonl")


def emit(event, tool="", agent="", detail=""):
    with open(LOG, "a") as f:
        f.write(json.dumps({
            "ts": round(time.time(), 3),
            "event": event, "tool": tool, "agent": agent, "detail": detail,
        }) + "\n")


LEADS = [
    ("dev-lead",      "harden rate limiting on report endpoint"),
    ("design-lead",   "polish the block / report modal"),
    ("finance-lead",  "model runway to launch"),
    ("marketing-lead","draft the beta launch page"),
    ("social-lead",   "write the launch announcement thread"),
    ("smallbiz-lead", "reconcile this week's cash"),
    ("legal-lead",    "review the beta terms of service"),
]
BOSS_ACTIONS = [
    ("Read", "routes/report.ts"), ("Edit", "server/index.ts"),
    ("Bash", "npm run test"), ("Grep", "rateLimit"),
]


def main():
    print("▶ Agent Studio demo — watch the desks light up…")
    # staggered starts: each lead begins ~2s after the last, so work overlaps
    for name, task in LEADS:
        emit("tool_start", "Agent", name, f"{name}: {task}")
        t, d = random.choice(BOSS_ACTIONS)        # keep the boss busy too
        emit("tool_start", t, "", d)
        time.sleep(2.2)

    time.sleep(6)                                  # everyone working together

    for _ in LEADS:                                # wind down, back to sleep
        emit("subagent_stop")
        time.sleep(2.6)

    print("✔ Demo finished — the studio settles back to sleep.")


if __name__ == "__main__":
    main()
