# Agent Instructions

## Knowledge Base (OKF)

1. Read [knowledge/index.md](knowledge/index.md) before modifying core logic, schemas, or APIs.
2. Traverse relative Markdown links and filter concept files by YAML frontmatter (`type`, `tags`) instead of guessing file locations or behavior.
3. Whenever documented behavior changes, update the affected concept files and append a dated entry to [knowledge/log.md](knowledge/log.md).

Keep the knowledge base in OKF v0.2 format: one concept per file, required concept metadata including `generated.at` in UTC, and standard relative Markdown links. Section indexes and the change log have no frontmatter; the root index declares `okf_version: "0.2"`.
