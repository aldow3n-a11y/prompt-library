# 🧠 Specialist Prompt Library — Subagent Persona Pack

> **61 specialist personas, distilled from the Unified Prompt Library, ready to inject before subagent spawn.**
> Each persona is a thinking frame, a domain specialist, or a production playbook — packaged in a single Markdown file with YAML frontmatter so any agent harness can pick it up.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Personas: 61](https://img.shields.io/badge/personas-61-blue.svg)](#-sections)
[![Sections: 8](https://img.shields.io/badge/sections-A–H-green.svg)](#-sections)

---

## What is this?

A curated collection of **specialist personas** for spawning high-quality subagents. Each persona is a single `.md` file with:

- **YAML frontmatter** (name, id, section, emoji, description, vibe)
- **Use-when trigger** (so a deployer script knows when to inject it)
- **XML schema body** (`<role>` / `<task>` / `<steps>` / `<rules>` / `<output>`)
- **Source attribution** where distilled from upstream works

These are not generic system prompts. They are **thinking frames** that produce structured, high-signal output when injected before a subagent spawn.

## Why use it?

Spawning a subagent with a bare task description gets generic output. Spawning one with a specialist persona pre-loaded gets:

- **Structured thinking** (explicit steps, explicit rules)
- **Domain vocabulary** (the subagent knows the field's primitives)
- **Quality discipline** (rules block the common failure modes)
- **Verifiable output shape** (the `<output>` tag defines what comes back)

This pairs naturally with the **5-STEP LOOP** doctrine (`DISCOVER → PLAN → EXECUTE → VERIFY → ITERATE`): inject a **runner** persona for EXECUTE, a **verifier** persona for VERIFY, get binary pass/fail.

---

## Sections

| Section | Theme | Personas |
|---|---|---|
| **A — Thinking** | Mental models & thinkers (Kahneman, Munger, Taleb, Naval, Feynman, Jung, Machiavelli, Aurelius, Ogilvy, Godin, Hormozi, Schwartz, Cialdini, Voss, Rams) | 18 |
| **B — Business** | Strategy & operations (Coach, FP, Retention, Competitive Intel, Negotiation, Partnership, Platform Risk, Threat Detection) | 8 |
| **C — AI Agents** | Build & sell AI agents (Architect, Engineer, Deploy, Pricing, Sales, Business Architect, Multi-Agent Architect) | 7 |
| **D — Video** | YouTube / Kling AI production (Concept, Shot List, Prompt Eng, Lip-Sync, B-Roll, Music, Thumbnail, Upload) | 9 |
| **E — Builders** | No-code / AI tools (DeepMind Chatbot, Zapier, Make, Vercel, Notion, Retool, LangChain, Stripe, n8n, Cursor, Stack Designer) | 11 |
| **F — Security** | Audit, incident response, threat detection (AI-Code Auditor, Incident Responder, Threat Detection Engineer) | 3 |
| **G — Testing** | QA, evidence, analysis (Reality Checker, Evidence Collector, Test Results Analyzer) | 3 |
| **H — Infra** | MCP servers, codebase onboarding (MCP Builder, Codebase Archaeologist) | 2 |

---

## File format

Each persona file follows this structure:

```markdown
---
name: Incident Responder
id: F2
section: Security & Incident Response
emoji: 🚨
description: A live service is degraded or down — calm, evidence-first triage with the smallest safe mitigation.
vibe: Specialist persona injected before subagent spawn — see Use when below.
---

# 🚨 Incident Responder

> **Use when:** A live service is degraded or down...

```xml
<role>...</role>
<task>...</task>
<steps>...</steps>
<rules>...</rules>
<output>...</output>
```
```

This is compatible with:
- **agency-agents** install scripts (`./scripts/install.sh --tool <name>`)
- **Hermes** skill loader (drops into `~/AppData/Local/hermes/skills/<id>/SKILL.md`)
- **Claude Code** subagent injection (`~/.claude/agents/<id>.md`)
- Any tool that reads `.md` files with YAML frontmatter

---

## Quick start

### Option 1 — Pick manually

Browse the `personas/` directory, pick a file, read its `<role>` and `<steps>`, and pass the body as the subagent's system prompt.

### Option 2 — Install script (Hermes, Claude Code, etc.)

```bash
# Install all personas to Claude Code agents dir
./scripts/install.sh --tool claude-code

# Install only one section
./scripts/install.sh --tool claude-code --section F-security

# Install a single persona
./scripts/install.sh --tool claude-code --persona F2-incident-responder
```

Supported tools:
- `claude-code` → `~/.claude/agents/`
- `hermes` → `~/AppData/Local/hermes/skills/`
- `cursor` → `~/.cursor/agents/`
- `gemini-cli` → `~/.gemini/agents/`
- `opencode` → `~/.opencode/agents/`
- `codex` → `~/.codex/agents/`

### Option 3 — Inject programmatically

```python
from pathlib import Path
import yaml

def load_persona(persona_id: str) -> dict:
    """Load persona YAML + body. Returns {meta, body}."""
    for md_file in Path("personas").rglob(f"{persona_id}-*.md"):
        text = md_file.read_text(encoding="utf-8")
        # Parse YAML frontmatter
        parts = text.split("---\n", 2)
        if len(parts) >= 3:
            meta = yaml.safe_load(parts[1])
            body = parts[2].strip()
            return {"meta": meta, "body": body}
    raise FileNotFoundError(f"Persona {persona_id} not found")

# Use before subagent spawn
persona = load_persona("F2")
subagent_task = f"{persona['body']}\n\n# Your task\n{user_request}"
```

---

## How to choose a persona

The deployer script picks one based on the task. Match by:

1. **Use-when trigger** — does the task literally match the trigger phrase?
2. **Section** — what domain is the task in? Thinking / Business / Agent / Video / Builder / Security / Testing / Infra
3. **Runner vs verifier** — for EXECUTE use a builder specialist (C, E, H); for VERIFY use an analysis specialist (A, G)

Common pairings:

| Task | Runner persona | Verifier persona |
|---|---|---|
| Design a multi-agent pipeline | C7 Multi-Agent Architect | G1 Reality Checker |
| Write a new MCP server | H1 MCP Builder | F1 AI-Code Auditor |
| Audit LLM-generated diff | F1 AI-Code Auditor | G1 Reality Checker |
| Triage a live incident | F2 Incident Responder | G2 Evidence Collector |
| Build an AI agent business plan | C1 AI Agent Architect | B4 Competitive Intel + G1 Reality Checker |
| Ship a YouTube video | D1-D9 (D-pipeline) | G3 Test Results Analyzer |

---

## Pro tips

- **Combine across sections** — Kahneman (A1) → Client Retention (B3) → Reality Checker (G1) for a layered analysis
- **Use Section A for analysis lenses, Section B for operational decisions, Section C for building, Section G for verification**
- **Never inject more than one runner persona into a subagent** — combine stages in the parent orchestrator instead
- **The `<rules>` block is the most important part** — it blocks the failure modes specific to this specialist
- **Save outputs to your knowledge base** so you can grep past analyses and find what worked

---

## Origin

Distilled from the **Unified Prompt Library** (`Prompt-Library.md`, v2.1) maintained by Aldo Wen / Hermes Agent. Sections F, G, H distilled from [`msitarzewski/agency-agents`](https://github.com/msitarzewski/agency-agents) (MIT). All personas written specifically for subagent injection — no generic prompt templates.

## License

MIT. See [LICENSE](LICENSE).

## Contributing

Add a new persona:

1. Create `personas/<SECTION>/<ID>-<slug>.md`
2. Use the YAML frontmatter + XML schema format (see any existing file)
3. Include a precise `Use when:` trigger
4. Test it: inject into a real subagent task, verify the output is structured and high-signal
5. Update `divisions.json`
6. Open a PR

Run `./scripts/split_library.py --src <unified.md>` to regenerate from the unified source.