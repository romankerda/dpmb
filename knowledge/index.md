---
okf_version: "0.2"
---

# DPMB Knowledge Base

Repository-backed documentation of the Selenium automation for Brno iD ticket transfers.

| Section | Key concepts |
| --- | --- |
| [Architecture](architecture/index.md) | [Runtime and module responsibilities](architecture/runtime.md) |
| [Configuration](configuration/index.md) | [Environment variables and runtime switches](configuration/settings.md) |
| [Integrations](integrations/index.md) | [Brno iD portal](integrations/brnoid-portal.md), [email notifications](integrations/email-notifications.md) |
| [Workflows](workflows/index.md) | [Browser session reuse](workflows/browser-session.md), [ticket transfer](workflows/ticket-transfer.md), [element waiting](workflows/element-waiting.md), [retries and logging](workflows/retry-and-logging.md) |
| [Runbooks](runbooks/index.md) | [Running and diagnosing the automation](runbooks/operation.md) |

- Start with [runtime](architecture/runtime.md) for code ownership or [operation](runbooks/operation.md) for execution.
- Follow relative links and use concept frontmatter `type` and `tags` to locate relevant knowledge.
- Sources are linked from each concept; descriptions reflect checked-in behavior, not a live portal verification.
- The repository has no application data models, database schema, exposed HTTP API, or recorded architecture decision documents.
- Record documentation changes in the [knowledge log](log.md).
