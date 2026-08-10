#!/usr/bin/env python3
"""Split the unified Prompt-Library.md into per-persona .md files.

Each output file gets YAML frontmatter (matching agency-agents style) + the
existing XML-schema body. Files are placed into per-section directories:
  A-thinking/, B-business/, C-agents/, D-video/, E-builders/, F-security/,
  G-testing/, H-infra/

Usage: python split_library.py [--src PATH] [--dst PATH]
"""
import argparse
import re
from pathlib import Path

SECTION_DIRS = {
    "A": "A-thinking",
    "B": "B-business",
    "C": "C-agents",
    "D": "D-video",
    "E": "E-builders",
    "F": "F-security",
    "G": "G-testing",
    "H": "H-infra",
}

SECTION_NAMES = {
    "A": "Thinkers & Mental Models",
    "B": "Business Strategy",
    "C": "AI Agent Business",
    "D": "YouTube / Kling AI",
    "E": "AI / No-Code Tools",
    "F": "Security & Incident Response",
    "G": "Testing & Evidence",
    "H": "Infrastructure & Tooling",
}


def parse_personas(text):
    """Yield (id, title, body) tuples from the library text."""
    # Match lines like: ## F2. 🚨 Incident Responder
    pattern = re.compile(r"^## ([A-H]\d+)\.\s+([^\n]+)$", re.MULTILINE)
    matches = list(pattern.finditer(text))
    for i, m in enumerate(matches):
        pid = m.group(1)
        title = m.group(2).strip()
        # Strip emoji + dash for cleaner title
        # Title may contain: "EMOJI Name — Subtitle" or "EMOJI Name"
        # Strip leading emoji + space + leading dash
        body_start = m.end()
        body_end = matches[i + 1].start() if i + 1 < len(matches) else text.find("# 📝 Usage Notes")
        if body_end == -1:
            body_end = len(text)
        body = text[body_start:body_end].strip()
        yield pid, title, body


def slugify(s):
    """Convert title to a filesystem-friendly slug."""
    # Strip leading emoji (any non-ASCII-prefix cluster)
    s = re.sub(r"^[\U0001F000-\U0001FFFF\u2600-\u27BF]+\s*", "", s).strip()
    # Lowercase, replace non-alphanumeric with hyphens
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s


def extract_meta(body):
    """Pull out the Use-when line and attribution if present."""
    use_when = None
    attribution = None
    # Use when is the first **Use when:** line
    m = re.search(r"\*\*Use when:\*\*\s+(.+?)(?=\n\n|\n```|$)", body, re.DOTALL)
    if m:
        use_when = m.group(1).strip()
    # Attribution
    m = re.search(r"\*Source attribution:[^\n]+\*", body)
    if m:
        attribution = m.group(0)
    return use_when, attribution


def split(src: Path, dst: Path):
    text = src.read_text(encoding="utf-8")
    dst.mkdir(parents=True, exist_ok=True)
    for sec_dir in SECTION_DIRS.values():
        (dst / sec_dir).mkdir(exist_ok=True)

    persona_count = 0
    for pid, title, body in parse_personas(text):
        section = pid[0]
        sec_dir = SECTION_DIRS[section]
        slug = slugify(title)
        # Use id in filename for sortability, plus slug for readability
        outfile = dst / sec_dir / f"{pid}-{slug}.md"

        use_when, attribution = extract_meta(body)

        # Build YAML frontmatter (agency-agents-style)
        emoji_match = re.match(r"^([\U0001F000-\U0001FFFF\u2600-\u27BF]+)\s*", title)
        emoji = emoji_match.group(1).strip() if emoji_match else "📚"
        # Strip emoji from title for the frontmatter name field
        clean_title = re.sub(r"^[\U0001F000-\U0001FFFF\u2600-\u27BF]+\s*", "", title).strip()
        # Remove " — Subtitle" if present (keep just name)
        if "—" in clean_title:
            clean_title = clean_title.split("—")[0].strip()

        frontmatter = (
            f"---\n"
            f"name: {clean_title}\n"
            f"id: {pid}\n"
            f"section: {SECTION_NAMES[section]}\n"
            f"emoji: {emoji}\n"
        )
        if use_when:
            # Escape colons in YAML value
            use_when_safe = use_when.replace('"', "'").replace("\n", " ")
            frontmatter += f"description: {use_when_safe}\n"
        frontmatter += "vibe: Specialist persona injected before subagent spawn — see Use when below.\n"
        frontmatter += "---\n\n"

        # File body: H1 title, then use_when blockquote, then the original body (minus the duplicated Use when line)
        body_md = f"# {emoji} {clean_title}\n\n"
        if use_when:
            body_md += f"> **Use when:** {use_when}\n\n"
        # Strip the leading "**Use when:** ..." block from the body to avoid duplication
        body_no_usewhen = re.sub(r"^\*\*Use when:\*\*[^\n]+\n\n?", "", body, count=1)
        body_md += body_no_usewhen + "\n"

        outfile.write_text(frontmatter + body_md, encoding="utf-8")
        persona_count += 1

    return persona_count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=r"C:\Users\MnM26\agent-loop-skills\prompt-library-deploy\references\Prompt-Library.md")
    ap.add_argument("--dst", default=r"C:\Users\MnM26\prompt-library\personas")
    args = ap.parse_args()
    n = split(Path(args.src), Path(args.dst))
    print(f"Split {n} personas into {args.dst}")


if __name__ == "__main__":
    main()