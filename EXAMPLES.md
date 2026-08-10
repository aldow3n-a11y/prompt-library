# Examples

## Example 1 — Inject a verifier into a 5-STEP LOOP VERIFY step

Spawn a subagent with the **Reality Checker** persona to challenge a "done" claim:

```python
from pathlib import Path
import yaml

def load_persona(persona_id: str) -> str:
    for md in Path("personas").rglob(f"{persona_id}-*.md"):
        text = md.read_text(encoding="utf-8")
        # Skip YAML frontmatter, return just the body
        parts = text.split("---\n", 2)
        if len(parts) >= 3:
            return parts[2].strip()
    raise FileNotFoundError(persona_id)

# Load the verifier
verifier_persona = load_persona("G1")

# Compose the subagent task
task = f"""
{verifier_persona}

# Specific verification request

I just claimed the memory_server.py filter_store endpoint is now 0.2s warm.
Verify by:
1. Reading the actual code at scripts/memory_server.py around /filter_store
2. Running a curl POST against http://127.0.0.1:8768/filter_store with use_llm_judge=false
3. Running 5 warm stores back-to-back and reporting the p50/p99 latency
4. Reading the cache.upsert() implementation in EmbeddingCache class

Return PASS / NEEDS WORK / BLOCK with evidence per claim.
"""

# Spawn the subagent (pseudo-code — adapt to your harness)
# result = delegate_task(goal=task, model="haiku")
```

## Example 2 — Multi-agent pipeline design review

Use **C7 Multi-Agent Architect** to review a pipeline before deploying it:

```python
persona = load_persona("C7")

task = f"""
{persona}

# Pipeline to review

Architecture:
  Orchestrator → [researcher, analyst, writer] → synthesizer → output

Failure handling:
  - retry with backoff for hard failures
  - no other failure handling

HITL gates:
  - none

Observability:
  - logs to stdout

Tasks:
1. Identify the topology and confirm it matches the stated architecture
2. Enumerate failure modes per agent (silent, partial, contradiction, cascade, loop)
3. Flag missing fallbacks
4. Recommend HITL gate placements
5. Critique the observability setup
6. Propose the smallest set of changes to make this production-grade
"""
```

## Example 3 — Pre-merge code audit

Use **F1 AI-Code Auditor** before merging an LLM-generated diff:

```python
persona = load_persona("F1")

task = f"""
{persona}

# Diff to audit

$(git diff main..feature/auth-fix -- scripts/)

Specifically check:
- SQL injection sinks in the new login handler
- Whether the GRAYMATTER_KEY is ever logged
- Whether the new MCP tool is idempotent on retry
- Whether any imported package version is real

Return verdict with file:line citations.
"""
```

## Example 4 — Live incident triage

Use **F2 Incident Responder** when a service goes down:

```python
persona = load_persona("F2")

task = f"""
{persona}

# Symptom (just observed)

curl http://127.0.0.1:8768/health returned exit 28 (timeout) at 14:32 UTC.

I did NOT touch anything. I was running the embedding bench script.

Triage:
1. Confirm the symptom with a fresh probe
2. Identify blast radius (which services depend on this?)
3. Check last 24h changes
4. Check resource state (CPU/mem/disk/ports/DB locks/queue depth)
5. Form a single-sentence hypothesis
6. Propose the smallest safe mitigation
7. Document timeline

DO NOT restart anything without my explicit approval.
"""
```

## Example 5 — Combine runner + verifier

```python
runner = load_persona("C1")   # AI Agent Architect — runner for design tasks
verifier = load_persona("G1")  # Reality Checker — verifier

# Step 1: Spawn runner with design task
# result_design = delegate_task(goal=runner_task + user_request)

# Step 2: Spawn verifier to challenge the design
verify_task = f"""
{verifier}

# Design under review

{result_design}

Challenge every claim. Return PASS / NEEDS WORK / BLOCK with evidence.
"""
# result_verify = delegate_task(goal=verify_task)
```