---
type: runbook
title: Running and Diagnosing the Automation
description: Run the automation with its declared Python dependencies and inspect logs and integration settings to diagnose failures.
tags: [runbook, operations, troubleshooting]
generated:
  at: "2026-12-02T21:50:21Z"
---

# Running and Diagnosing the Automation

Sources: [start.sh](../../start.sh), [pyproject.toml](../../pyproject.toml), [.python-version](../../.python-version), [dpmb.py](../../dpmb.py), [mail.py](../../mail.py).

## Prepare and launch

1. Use Python `>=3.12` (the repository's version file selects `3.12`) and `uv` for the supplied launch command.
2. Supply `NAME`, `PASSW`, and, for the default remote mode, `HOST` through the environment or dotenv; supply `PASSW_MAIL` for failure notifications. See [settings](../configuration/settings.md).
3. Provide a Selenium endpoint supporting Chrome for default execution. `DEBUG=True` instead invokes local Chrome and bypasses retries.
4. Run from the repository root:

   ```sh
   uv run python dpmb.py
   ```

   The provided deployment launcher assumes a checkout at `/app/dpmb`:

   ```sh
   bash start.sh
   ```

- Launching performs real portal clicks and can send failure email; the code has no dry-run mode.
- Inspect the dated file under `logs/` and captured stdout; the logger does not capture every print.
- Normal non-debug completion logs `finished normally`; confirm portal state separately because the script has no outcome assertion.

## Diagnose

| Symptom | Checks based on implementation |
| --- | --- |
| Driver creation fails | Check `HOST`, remote Selenium availability and Chrome support; check local Chrome setup if debugging |
| Login fails or ticket controls time out | Check credential variable presence and compare current portal DOM with the [documented selectors](../integrations/brnoid-portal.md) |
| Unexpected alert or visibility timeout | Inspect stdout and traceback against the [element-waiting behavior](../workflows/element-waiting.md) |
| Long delay after errors | Expect a 180-second sleep after each caught failure, including the third |
| No failure email | Check whether all three attempts failed, `DEBUG` is false, `NAME` and `PASSW_MAIL` are available, and SMTP connection/authentication succeeded |
| Browser remains open after failure | `quit()` only runs after the transfer loop; inspect sessions left by failed attempts |
| Process exits without a successful transfer | Exhausted attempts followed by successful email do not explicitly set a failure exit status; inspect logs |

- Before rerunning after partial progress, inspect portal state: the [transfer workflow](../workflows/ticket-transfer.md) has no rollback or checkpoint.
- No automated test suite or scheduler definition is supplied; this runbook documents source behavior rather than a verified deployment schedule.

Related: [runtime architecture](../architecture/runtime.md), [retry and logging](../workflows/retry-and-logging.md), [email notifications](../integrations/email-notifications.md).
