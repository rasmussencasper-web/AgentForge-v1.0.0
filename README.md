# AgentForge — Universal Developer Skill

An open-source Agent Skill for disciplined, resumable software engineering. AgentForge combines task planning, implementation, review, security, verification, UI quality and checkpointing in one workflow. No external API or paid service is required by the included scripts.

## Install
Use the skill installation mechanism of your Agent Skills-compatible host. Copy the `agentforge` folder containing `SKILL.md`, `references/` and `scripts/` into its skill directory. For Claude Code, a typical project-local location is `.claude/skills/agentforge/`. Host capabilities and activation mechanisms vary. Python 3.10+ is needed only for scripts.

Example request: “Use AgentForge to inspect this project, fix the regression, run relevant tests and checkpoint the remaining work.”

## Local queue example
From the skill folder, using a queue path in your target project:

```sh
python scripts/task_queue.py --file /path/to/project/.agentforge/queue.json add 'Add regression test'
python scripts/task_queue.py --file /path/to/project/.agentforge/queue.json claim
python scripts/task_queue.py --file /path/to/project/.agentforge/queue.json list
```

Use the returned task ID with `done`, `fail`, `retry` or `recover` and `--note`. `retry` and `recover` consume the attempt budget when reclaimed. Failed dependencies block downstream work. Queue access is single-writer only. It is not a background worker or an execution engine. Store state outside version control.

## Verify
```sh
python scripts/validate.py
python -m unittest discover -s tests -v
```

## Status
Initial implementation. Host-specific compatibility and real-world adoption have not been independently established. The skill does not override permissions, run indefinitely, or guarantee autonomous background work.

## Contributing and license
See CONTRIBUTING.md and SECURITY.md. MIT licensed; no third-party skill text is bundled.
